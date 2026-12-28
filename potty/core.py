"""Joins the timer, sounds, settings and log, and tells every screen when something changes."""
import ctypes
import threading

from .sound import Sounds
from .store import Log, Settings
from .timer import RINGING, RUNNING, Timer
from .trace import log

ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001


class Core:
    def __init__(self, folder, timer=None, player=None):
        self.settings = Settings(folder)
        self.timer = timer or Timer(self.settings["minutes"])
        self.sounds = Sounds(folder, self.settings, **({"player": player} if player else {}))
        self.log = Log(folder)
        self.changed = threading.Condition()
        self.version = 0
        self.log_version = 0
        self.closing = self.kid_open = False
        self.nest_state = "off"
        self.nest_pages = 0        # Kid Screens open on a Nest Hub right now
        self.nest_silent = False   # the Hub's page could not play the alarm that is ringing
        self.devices = {}  # remote address -> open live connections
        self.on_ring = self.on_quiet = lambda: None
        self._rang = False

    # -- commands -----------------------------------------------------------
    def command(self, name, *args):
        getattr(self.timer, name)(*args)
        if name == "set_minutes":
            self.settings.set("minutes", self.timer.minutes)
        self.sync()

    def add_log(self, kind):
        entry = self.log.add(kind)
        self.log_changed()
        return entry

    def log_changed(self):
        self.log_version += 1
        self.notify()

    # -- keeping everything in step -----------------------------------------
    def sync(self):
        """Make the alarm match the timer, then update the screens."""
        with self.changed:
            ringing = self.timer.status == RINGING
            started, stopped = ringing and not self._rang, self._rang and not ringing
            self._rang = ringing
            if started:
                log.info("Alarm started")
                self.nest_silent = False
                self.sounds.start_alarm()
            elif stopped:
                self.sounds.stop_alarm()
            self.version += 1
            self.changed.notify_all()
        if started:
            self.on_ring()
        elif stopped:
            self.on_quiet()

    def notify(self):
        with self.changed:
            self.version += 1
            self.changed.notify_all()

    def device(self, address, change):
        with self.changed:
            count = self.devices.get(address, 0) + change
            self.devices[address] = count
            if count <= 0:
                del self.devices[address]
        self.notify()

    def nest_page(self, change):
        with self.changed:
            self.nest_pages += change
        self.notify()

    def nest_sound(self, playing):
        if not playing and self.timer.status == RINGING:
            self.nest_silent = True
            self.notify()

    def state(self):
        return {**self.timer.state(), "soundVersion": self.sounds.version, "logVersion": self.log_version,
                "devices": len(self.devices), "kidOpen": self.kid_open,
                "nest": self.nest_state, "character": self.settings["character"]}

    def run_ticker(self):
        """Background loop. Also keeps Windows awake, which must always be asked from the same thread."""
        awake = False
        while not self.closing:
            try:
                if self.timer.tick():
                    self.sync()
            except Exception:  # the countdown must survive any problem with the window or the sound
                log.exception("Could not show the alarm properly")
            want = self.settings["awake"] and self.timer.status in (RUNNING, RINGING)
            if want != awake:
                awake = want
                ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | (ES_SYSTEM_REQUIRED if want else 0))
            threading.Event().wait(0.2)

    def close(self):
        self.closing = True
        self.sounds.stop_alarm()
        self.sounds.recorder.stop()
        self.notify()
        self.log.close()
