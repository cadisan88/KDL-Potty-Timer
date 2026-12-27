"""Shows the Kid Screen on a Google Nest Hub and rings the alarm there.

The Hub opens a small public page called DashCast, which then loads /nest from this computer.
A page may only make sound after someone has touched it, so if the page reports that it was
silenced, the alarm is cast like music instead and the page comes back once it is answered."""
import threading
import time
from uuid import UUID

from .timer import RINGING
from .trace import log

PAGE_APP, SOUND_APP = "84912283", "CC1AD845"  # DashCast, and Google's own media player
OPENING = 25       # seconds the page gets to load, or to reconnect
QUIET_BEFORE = 30  # the Hub must be idle this long before we bring the page back uninvited
TRY_AGAIN = 60
RING_GRACE = 3     # time for the page to ring by itself


class Missing(Exception):
    """The Hub is not on this WiFi right now."""


class Stuck(Exception):
    """The Hub is there but takes no commands; restarting it helps."""


def hang_up(cast):
    """The library raises an error if its thread has not ended in time; it ends by itself a little later."""
    try:
        cast.disconnect(1)
    except TimeoutError:
        pass


class Hub:
    """The few things we ask of the casting library."""

    def __init__(self, cast):
        from pychromecast.controllers.dashcast import DashCastController
        self._cast = cast
        self._page = DashCastController()
        cast.register_handler(self._page)
        self._ours = set()  # sessions that we started

    @staticmethod
    def find(seconds=5):
        """Google smart displays on this WiFi."""
        import pychromecast
        from pychromecast.discovery import discover_chromecasts
        found, browser = discover_chromecasts(timeout=seconds)
        browser.stop_discovery()
        return [device for device in found
                if any(word in (device.model_name or "").lower() for word in ("hub", "display"))]

    @classmethod
    def connect(cls, wanted):
        import pychromecast
        device = next((d for d in cls.find() if str(d.uuid) == wanted), None)
        if not device:
            raise Missing
        cast = pychromecast.get_chromecast_from_host(
            (device.host, device.port, UUID(wanted), device.model_name, device.friendly_name), timeout=10)
        try:
            cast.wait(12)
        except pychromecast.error.PyChromecastError as error:
            hang_up(cast)
            raise Stuck from error
        return cls(cast)

    @property
    def connected(self):
        return self._cast.socket_client.is_connected

    def showing(self):
        """'page' or 'alarm' (ours), 'idle' (clock or photos) or 'other' (music, video, a call...)."""
        status = self._cast.status
        if self._cast.is_idle:
            return "idle"
        if status.session_id in self._ours:
            return "page" if status.app_id == PAGE_APP else "alarm"
        return "other"

    def adopt(self):
        """Our page reconnected after this app was restarted, so its session is ours again."""
        if self._cast.app_id == PAGE_APP:
            self._ours.add(self._cast.status.session_id)

    def _wait(self, ready, seconds=10):
        end = time.monotonic() + seconds
        while not ready():
            if time.monotonic() > end:
                raise TimeoutError("the Hub did not react")
            time.sleep(0.1)

    def _clear(self):
        if not self._cast.is_idle:
            self._cast.quit_app()
            self._wait(lambda: self._cast.is_idle)

    def show(self, url):
        self._clear()  # DashCast cannot load a second page over a first one
        self._page.load_url(url, force=True)
        self._wait(lambda: self._cast.app_id == PAGE_APP)
        self._ours = {self._cast.status.session_id}

    def play(self, sound, picture):
        self._clear()
        media = {"contentId": sound, "contentType": "audio/wav", "streamType": "BUFFERED",
                 "metadata": {"metadataType": 0, "title": "Potty time! / ¡Hora de ir al baño!",
                              "images": [{"url": picture}]}}
        self._cast.media_controller.send_message(
            {"type": "LOAD", "media": media, "autoplay": True,
             "queueData": {"repeatMode": "REPEAT_SINGLE", "items": [{"media": media, "autoplay": True}]}},
            inc_session_id=True)
        self._wait(lambda: self._cast.app_id == SOUND_APP)
        self._ours = {self._cast.status.session_id}

    def clear_ours(self):
        if self._cast.socket_client.is_connected and self.showing() in ("page", "alarm"):
            self._cast.quit_app()

    def disconnect(self):
        hang_up(self._cast)


class Nest:
    """Decides what the Hub should show. Everything happens on one thread, in step()."""

    def __init__(self, core, url, hub=Hub, clock=time.monotonic):
        self._core, self._url, self._Hub, self._clock = core, url, hub, clock
        self._hub = self._wanted = None
        self._force = False       # the grown-up just asked for it, so whatever is on the Hub may be replaced
        self._asked = False       # someone pressed the button: try now, but leave music, videos and calls alone
        self._retry_at = self._shown_at = 0
        self._loaded = False      # has the page connected since we last showed it?
        self._idle_since = self._ringing_since = self._lost_since = None
        self._thread = None

    # -- used by the settings screen ------------------------------------------
    def find(self):
        return [{"id": str(d.uuid), "name": d.friendly_name or d.model_name} for d in self._Hub.find()]

    def show_now(self):
        self._force = True
        self._core.notify()

    def ask(self, replace):
        """The "Show on Nest Hub" button, on any device. Only `replace` may end what is playing there."""
        state = self._core.nest_state
        if state in ("off", "remoteOff"):
            raise ValueError("the Nest Hub is not turned on in the settings")
        # Reloading an open page would silence it until the next tap, and nothing may cut off the alarm.
        if self._core.timer.status == RINGING or state in ("showing", "opening", "connecting", "alarm"):
            return
        if replace:
            self._force = True
        else:
            self._asked = True
        self._core.notify()

    # -- background loop --------------------------------------------------------
    def start(self):
        self._thread = threading.Thread(target=self._run, name="nest", daemon=True)
        self._thread.start()

    def stop(self, seconds=4):
        """Take our page off the Hub when the app closes. The core must be closing already."""
        if self._thread:
            self._thread.join(seconds)

    def _run(self):
        core = self._core
        while not core.closing:
            seen = core.version
            try:
                self.step()
            except Exception:
                log.exception("Problem with the Nest Hub")
                self._drop("error")
            with core.changed:
                core.changed.wait_for(lambda: core.version != seen or core.closing, timeout=2)
        self._leave()

    def _state(self, name):
        if self._core.nest_state != name:
            log.info("Nest Hub: %s", name)
            self._core.nest_state = name
            self._core.notify()

    def _drop(self, state):
        hub, self._hub = self._hub, None
        self._retry_at = self._clock() + TRY_AGAIN
        self._force = False
        if hub:
            try:
                hub.disconnect()
            except Exception:
                log.exception("Could not disconnect from the Nest Hub")
        self._state(state)

    def _leave(self):
        hub, self._hub = self._hub, None
        if hub:
            try:
                hub.clear_ours()
                hub.disconnect()
            except Exception:
                log.exception("Could not clear the Nest Hub")

    def step(self):
        settings, now = self._core.settings, self._clock()
        wanted = settings["nestId"] if settings["nestOn"] and settings["remote"] else ""
        if wanted != self._wanted:
            self._leave()
            self._wanted, self._retry_at = wanted, 0
        if not wanted:
            self._force = False
            return self._state("remoteOff" if settings["nestOn"] and settings["nestId"] else "off")
        asked, self._asked = self._asked, False
        if self._force or asked:
            self._retry_at = 0
        if now < self._retry_at:
            return
        if not self._hub:
            self._state("connecting")
            try:
                self._hub = self._Hub.connect(wanted)
            except Missing:
                return self._drop("missing")
            except Stuck:
                return self._drop("stuck")
            self._idle_since, self._lost_since = now - QUIET_BEFORE, None
            now = self._clock()
        if not self._hub.connected:
            self._lost_since = self._lost_since or now
            if now - self._lost_since > 45:
                self._drop("missing")
            return
        self._lost_since = None

        connected = self._core.nest_pages > 0
        showing = self._hub.showing()
        if showing == "other" and connected:
            self._hub.adopt()
            showing = self._hub.showing()
        if showing != "idle":
            self._idle_since = None
        elif asked:
            self._idle_since = now - QUIET_BEFORE
        elif self._idle_since is None:
            self._idle_since = now
        self._loaded = self._loaded or (connected and showing == "page")

        if self._core.timer.status == RINGING:
            self._ring(now, showing, connected)
        else:
            self._ringing_since = None
            self._keep_page(now, showing, connected)

    def _ring(self, now, showing, connected):
        self._ringing_since = self._ringing_since or now
        if showing in ("alarm", "other"):
            return
        page_rings = showing == "page" and connected and not self._core.nest_silent
        waited = now - self._ringing_since > RING_GRACE
        if (showing == "page" and self._core.nest_silent) or (waited and not page_rings):
            self._hub.play(self._url() + f"/api/sound?{self._core.sounds.version}", self._url() + "/icon.png")
            self._state("alarm")

    def _keep_page(self, now, showing, connected):
        if showing == "page" and not self._force:
            if connected:
                return self._state("showing")
            # A page that never connected cannot reach this computer; one that did is only reconnecting.
            if now - self._shown_at < OPENING:
                return
            if not self._loaded:
                self._hub.clear_ours()
                self._drop("unreachable")
                self._retry_at = now + 600  # do not keep flashing a broken page on the Hub
                return
        elif showing == "other" and not self._force:
            return self._state("busy")
        elif showing == "idle" and not self._force and now - self._idle_since < QUIET_BEFORE:
            return self._state("waiting")
        self._state("opening")
        self._force = self._loaded = False
        self._hub.show(self._url() + "/nest")
        self._shown_at = self._clock()
