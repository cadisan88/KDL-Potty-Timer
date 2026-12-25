"""The countdown. The desktop app owns the only Timer; every screen just displays it."""
import threading
import time

SNOOZE_SECONDS = 5 * 60
MIN_MINUTES, MAX_MINUTES = 1, 180

STOPPED, RUNNING, RINGING = "stopped", "running", "ringing"


class Timer:
    def __init__(self, minutes=30, clock=time.monotonic):
        self._clock = clock
        self._lock = threading.RLock()
        self.minutes = minutes
        self.status = STOPPED
        self.snoozed = False
        self.done_count = 0
        self._total = minutes * 60
        self._left = self._total  # only meaningful while stopped
        self._deadline = 0.0

    def _run(self, seconds, total):
        self._deadline = self._clock() + seconds
        self._total = total
        self.status = RUNNING

    def start(self):
        """Start, or continue after stop."""
        with self._lock:
            if self.status == STOPPED:
                self._run(self._left, self._total)
            elif self.status == RINGING:
                self.restart()

    def stop(self):
        """Pause. Stopping the alarm leaves a full countdown ready."""
        with self._lock:
            if self.status == RUNNING:
                self._left = max(0.0, self._deadline - self._clock())
                self.status = STOPPED
            elif self.status == RINGING:
                self._reset()

    def _reset(self):
        self.snoozed = False
        self._total = self._left = self.minutes * 60
        self.status = STOPPED

    def restart(self):
        """Full countdown with the last time set."""
        with self._lock:
            self.snoozed = False
            self._run(self.minutes * 60, self.minutes * 60)

    def set_minutes(self, minutes):
        if isinstance(minutes, bool) or not isinstance(minutes, int) or not MIN_MINUTES <= minutes <= MAX_MINUTES:
            raise ValueError(f"minutes must be a whole number from {MIN_MINUTES} to {MAX_MINUTES}")
        with self._lock:
            self.minutes = minutes
            if self.status == RUNNING:
                self.restart()
            elif self.status == STOPPED:
                self._reset()
            # While ringing the alarm keeps going; the new time is used next.

    def snooze(self):
        with self._lock:
            if self.status == RINGING:  # ignored if another device already answered
                self.snoozed = True
                self._run(SNOOZE_SECONDS, SNOOZE_SECONDS)

    def done(self):
        """'We went!': celebrate and start the next countdown."""
        with self._lock:
            self.done_count += 1
            self.restart()

    def tick(self):
        """Returns True at the moment the time runs out."""
        with self._lock:
            if self.status == RUNNING and self._clock() >= self._deadline:
                self.status = RINGING
                return True
            return False

    def state(self):
        with self._lock:
            left = {STOPPED: self._left, RINGING: 0.0}.get(self.status)
            if left is None:
                left = max(0.0, self._deadline - self._clock())
            return {
                "status": self.status,
                "minutes": self.minutes,
                "remaining": round(left, 2),
                "total": self._total,
                "snoozed": self.snoozed,
                "doneCount": self.done_count,
            }
