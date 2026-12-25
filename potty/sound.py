"""Alarm sounds. Everything is stored as 16-bit mono WAV: the settings screen converts
MP3/M4A files in the browser engine, so no audio converter is needed here."""
import array
import io
import math
import threading
import wave
import winsound
from pathlib import Path

from .trace import log

RATE = 44100
MAX_SECONDS = 60
MAX_RECORD_SECONDS = 15
GAP_SECONDS = 1.2  # pause between repeats
WARM_UP = int(RATE * 0.25)  # microphones pop when they open; this much is thrown away


def read_wav(data):
    """Returns (rate, samples). Raises ValueError unless it is a usable 16-bit mono WAV."""
    try:
        with wave.open(io.BytesIO(data)) as w:
            rate, frames = w.getframerate(), w.getnframes()
            if w.getnchannels() != 1 or w.getsampwidth() != 2 or not 8000 <= rate <= 48000:
                raise ValueError("unsupported WAV format")
            samples = array.array("h", w.readframes(min(frames, rate * MAX_SECONDS)))
    except (wave.Error, EOFError) as error:
        raise ValueError("not a WAV file") from error
    if len(samples) < rate * 0.1:
        raise ValueError("the sound is too short")
    return rate, samples


def write_wav(path, rate, samples):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())


def clean_recording(samples, rate=RATE):
    """Trim silence at both ends and make quiet voices louder. None if nothing was heard."""
    block = max(1, rate // 50)
    peaks = sorted((max(map(abs, samples[i:i + block])) for i in range(0, len(samples), block)), reverse=True)
    # A voice stays loud for a while; a mouse click or a bump does not. So look at the fifth-loudest 20 ms.
    steady = peaks[4] if len(peaks) > 4 else 0
    if steady < 400:
        return None
    peak = min(peaks[0], steady * 1.5)
    limit = max(300, peak * 0.06)
    first = next(i for i, s in enumerate(samples) if abs(s) > limit)
    last = next(i for i in range(len(samples) - 1, -1, -1) if abs(samples[i]) > limit)
    pad = int(rate * 0.15)
    cut = samples[max(0, first - pad):last + pad]
    gain = min(12.0, 29500 / peak)
    return array.array("h", (max(-32768, min(32767, int(s * gain))) for s in cut))


def default_sound():
    """A cheerful little chime."""
    notes = [(0, 523.25), (.18, 659.25), (.36, 783.99), (.54, 1046.5), (.9, 783.99), (1.08, 1046.5)]
    out = [0.0] * int(RATE * 2.1)
    for start, freq in notes:
        begin = int(start * RATE)
        for i in range(min(RATE, len(out) - begin)):
            t = i / RATE
            wavev = math.sin(2 * math.pi * freq * t) + .35 * math.sin(4 * math.pi * freq * t)
            out[begin + i] += wavev * math.exp(-5 * t) * min(1, t * 200)
    peak = max(map(abs, out))
    return array.array("h", (int(v / peak * 28000) for v in out))


class Recorder:
    def __init__(self):
        self._stream = None
        self._samples = array.array("h")
        self._level = 0

    @property
    def active(self):
        return self._stream is not None

    def start(self):
        """Returns once the microphone is really listening, so the first word is not lost."""
        import sounddevice
        self.stop()
        self._samples = array.array("h")
        skip = WARM_UP
        listening = threading.Event()

        def on_audio(data, frames, time_info, status):
            nonlocal skip
            chunk = array.array("h", bytes(data))
            skip, chunk = max(0, skip - len(chunk)), chunk[skip:]
            if not skip:
                listening.set()
            self._level = max(map(abs, chunk), default=0)
            if len(self._samples) < RATE * MAX_RECORD_SECONDS:
                self._samples.extend(chunk)

        stream = sounddevice.RawInputStream(samplerate=RATE, channels=1, dtype="int16", callback=on_audio)
        stream.start()
        self._stream = stream
        listening.wait(3)

    def stop(self):
        stream, self._stream = self._stream, None
        if stream:
            stream.stop()
            stream.close()
        self._level = 0
        return self._samples

    def status(self):
        seconds = len(self._samples) / RATE
        return {"active": self.active, "level": min(1, self._level / 12000), "seconds": round(seconds, 1),
                "full": seconds >= MAX_RECORD_SECONDS}


class Sounds:
    """Files: default.wav, voice.wav, file.wav (sources), alarm.wav (sent to phones), desk.wav (volume applied)."""

    def __init__(self, folder, settings, player=winsound.PlaySound):
        self._folder = Path(folder)
        self._settings = settings
        self._player = player
        self._lock = threading.RLock()
        self._looping = False
        self.recorder = Recorder()
        self.version = 0
        write_wav(self.path("default"), RATE, default_sound())
        self._build()

    def _play(self, what, flags):
        try:
            self._player(what, flags)
        except RuntimeError:  # no speakers, or Windows is busy with them; the timer must carry on
            log.exception("Windows could not play the sound")

    def path(self, name):
        return self._folder / f"{name}.wav"

    def has(self, kind):
        return self.path(kind).exists()

    def _build(self):
        """Prepare the chosen sound, falling back to the default if its file is gone or damaged."""
        with self._lock:
            try:
                rate, samples = read_wav(self.path(self._settings["sound"]).read_bytes())
            except (OSError, ValueError):
                rate, samples = read_wav(self.path("default").read_bytes())
            gap = array.array("h", bytes(int(rate * GAP_SECONDS) * 2))
            volume = (self._settings["volume"] / 100) ** 2
            quiet = array.array("h", (int(s * volume) for s in samples))
            self._play(None, 0)  # release the file before replacing it
            write_wav(self.path("alarm"), rate, samples + gap)
            write_wav(self.path("desk"), rate, quiet + gap)
            self.version += 1
            if self._looping:
                self.start_alarm()

    def choose(self, kind):
        if kind != "default" and not self.has(kind):
            raise ValueError("that sound has not been added yet")
        self._settings.set("sound", kind)
        self._build()

    def set_volume(self, volume):
        self._settings.set("volume", volume)
        self._build()

    def import_file(self, data, name):
        rate, samples = read_wav(data)
        write_wav(self.path("file"), rate, samples)
        self._settings.set("fileName", name[:120])
        self.choose("file")

    def finish_recording(self):
        """Returns True if a voice was heard; the result waits in preview.wav until saved."""
        samples = clean_recording(self.recorder.stop())
        if samples is None:
            return False
        self._play(None, 0)
        write_wav(self.path("preview"), RATE, samples)
        return True

    def save_recording(self):
        if not self.has("preview"):
            raise ValueError("record something first")
        self._play(None, 0)
        self.path("preview").replace(self.path("voice"))
        self.choose("voice")

    def play_once(self, name="desk"):
        with self._lock:
            if not self._looping and self.has(name):
                self._play(str(self.path(name)), winsound.SND_FILENAME | winsound.SND_ASYNC)

    def start_alarm(self):
        with self._lock:
            self._looping = True
            self._play(str(self.path("desk")), winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)

    def stop_alarm(self):
        with self._lock:
            if self._looping:
                self._looping = False
                self._play(None, 0)
