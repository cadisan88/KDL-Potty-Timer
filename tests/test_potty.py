import array
import http.client
import json
import logging
import math
import re
import sys
import tempfile
import threading
import time
import types
import unittest
import winsound
from pathlib import Path
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).parent.parent))
from potty import character
from potty.app import Desktop
from potty.core import Core
from potty.nest import Missing, Nest, Stuck
from potty.server import Server, host_allowed
from potty.sound import RATE, clean_recording, read_wav, write_wav
from potty.store import Settings
from potty.timer import Timer


class Clock:
    now = 1000.0

    def __call__(self):
        return self.now


def tone(seconds, loud, rate=RATE):
    return array.array("h", (int(loud * math.sin(i / 10)) for i in range(int(seconds * rate))))


class TimerTest(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.timer = Timer(30, self.clock)

    def left(self):
        return self.timer.state()["remaining"]

    def test_stop_pauses_and_start_continues(self):
        self.timer.start()
        self.clock.now += 600
        self.timer.stop()
        self.clock.now += 9999
        self.assertEqual(self.left(), 1200)
        self.timer.start()
        self.clock.now += 100
        self.assertEqual(self.left(), 1100)

    def test_restart_uses_last_time_set(self):
        self.timer.set_minutes(45)
        self.timer.start()
        self.clock.now += 600
        self.timer.restart()
        self.assertEqual((self.left(), self.timer.status), (2700, "running"))

    def test_new_time_while_running_restarts(self):
        self.timer.start()
        self.clock.now += 60
        self.timer.set_minutes(15)
        self.assertEqual((self.left(), self.timer.status), (900, "running"))

    def test_rings_once_and_keeps_ringing(self):
        self.timer.start()
        self.assertFalse(self.timer.tick())
        self.clock.now += 1800
        self.assertTrue(self.timer.tick())
        self.clock.now += 86400
        self.assertFalse(self.timer.tick())
        self.assertEqual(self.timer.status, "ringing")

    def ring(self):
        self.timer.start()
        self.clock.now += 1800
        self.timer.tick()

    def test_snooze_keeps_last_time_set(self):
        self.ring()
        self.timer.snooze()
        self.assertEqual(self.left(), 300)
        self.clock.now += 300
        self.assertTrue(self.timer.tick())
        self.timer.done()
        self.assertEqual((self.left(), self.timer.done_count, self.timer.snoozed), (1800, 1, False))

    def test_late_snooze_from_second_phone_is_ignored(self):
        self.ring()
        self.timer.done()
        self.timer.snooze()
        self.assertEqual(self.left(), 1800)

    def test_stop_while_ringing_resets(self):
        self.ring()
        self.timer.stop()
        self.assertEqual((self.left(), self.timer.status), (1800, "stopped"))

    def test_changing_time_does_not_silence_alarm(self):
        self.ring()
        self.timer.set_minutes(20)
        self.assertEqual(self.timer.status, "ringing")
        self.timer.done()
        self.assertEqual(self.left(), 1200)

    def test_bad_minutes(self):
        for bad in (0, 181, 2.5, "30", None, True):
            with self.assertRaises(ValueError):
                self.timer.set_minutes(bad)


class RecordingTest(unittest.TestCase):
    def test_trims_silence_and_boosts_quiet_voice(self):
        silence = array.array("h", bytes(2 * RATE))
        result = clean_recording(silence + tone(1, 5000) + silence)
        self.assertLess(len(result) / RATE, 1.4)
        self.assertGreater(max(result), 28000)

    def test_silence_is_reported(self):
        self.assertIsNone(clean_recording(tone(1, 100)))
        self.assertIsNone(clean_recording(array.array("h")))

    def test_clicks_are_not_a_voice(self):
        click, quiet = tone(.02, 20000), array.array("h", bytes(RATE))
        self.assertIsNone(clean_recording(click + quiet + click))
        # ...and a click does not keep a soft voice from being made louder.
        voice = clean_recording(click + quiet + tone(1, 2000) + quiet)
        self.assertGreater(max(voice[-RATE:]), 15000)


class FakeHub:
    """A pretend Nest Hub that remembers what it was told to do."""
    failure = None
    screen, connected = "idle", True

    @classmethod
    def connect(cls, wanted):
        if cls.failure:
            raise cls.failure
        return cls.current

    def __init__(self):
        self.did = []

    def showing(self):
        return self.screen

    def adopt(self):
        self.did.append("adopt")
        self.screen = "page"

    def show(self, url):
        self.did.append("show")
        self.screen = "page"

    def play(self, sound, picture):
        self.did.append("play")
        self.screen = "alarm"

    def clear_ours(self):
        if self.screen in ("page", "alarm"):
            self.did.append("clear")
            self.screen = "idle"

    def disconnect(self):
        self.did.append("disconnect")


class NestTest(unittest.TestCase):
    ID = "fca68df5-0b55-4f32-b83b-e32304f6d90f"

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.clock = Clock()
        self.core = Core(self.temp.name, Timer(1, self.clock), lambda what, flags: None)
        self.Hub = type("Hub", (FakeHub,), {})
        self.hub = self.Hub.current = self.Hub()
        self.nest = Nest(self.core, lambda: "http://192.168.1.2:8765", self.Hub, self.clock)
        self.core.settings.set("nestId", self.ID)
        self.core.settings.set("nestOn", True)

    def tearDown(self):
        self.core.close()
        self.temp.cleanup()

    def after(self, seconds):
        self.clock.now += seconds
        self.nest.step()
        return self.core.nest_state

    def open_page(self):
        self.after(0)
        self.core.nest_page(1)
        self.assertEqual(self.after(1), "showing")
        self.hub.did.clear()

    def ring(self):
        self.core.command("start")
        self.clock.now += 61
        self.assertTrue(self.core.timer.tick())
        self.core.sync()

    def test_shows_page_on_an_idle_hub(self):
        self.assertEqual(self.after(0), "opening")
        self.assertEqual(self.hub.did, ["show"])
        self.core.nest_page(1)
        self.assertEqual(self.after(1), "showing")

    def test_never_interrupts_music_unless_asked(self):
        self.hub.screen = "other"
        self.assertEqual(self.after(0), "busy")
        self.ring()
        self.after(10)
        self.core.command("stop")
        self.after(1)
        self.assertEqual(self.hub.did, [])
        self.nest.show_now()
        self.after(1)
        self.assertEqual(self.hub.did, ["show"])

    def test_comes_back_after_music_once_the_hub_is_quiet(self):
        self.open_page()
        self.core.nest_page(-1)
        self.hub.screen = "other"
        self.assertEqual(self.after(5), "busy")
        self.hub.screen = "idle"
        self.after(5)
        self.after(20)
        self.assertEqual(self.hub.did, [])
        self.after(11)
        self.assertEqual(self.hub.did, ["show"])

    def test_button_brings_the_page_back_without_waiting(self):
        self.open_page()
        self.core.nest_page(-1)
        self.hub.screen = "idle"
        self.assertEqual(self.after(5), "waiting")
        self.nest.ask(False)
        self.after(0)
        self.assertEqual(self.hub.did, ["show"])

    def test_button_replaces_music_only_when_confirmed(self):
        self.Hub.failure = Missing()
        self.assertEqual(self.after(0), "missing")
        self.Hub.failure, self.hub.screen = None, "other"  # the Hub turns out to be playing something
        self.nest.ask(False)
        self.assertEqual(self.after(1), "busy")
        self.after(5)
        self.assertEqual(self.hub.did, [])
        self.nest.ask(True)
        self.after(0)
        self.assertEqual(self.hub.did, ["show"])

    def test_button_never_reloads_the_page_or_cuts_off_the_alarm(self):
        self.open_page()
        self.nest.ask(True)
        self.after(1)
        self.assertEqual(self.hub.did, [])
        self.core.nest_page(-1)
        self.hub.screen = "other"
        self.assertEqual(self.after(1), "busy")
        self.ring()
        self.nest.ask(True)
        self.after(1)
        self.core.command("stop")
        self.assertEqual(self.after(1), "busy")
        self.assertEqual(self.hub.did, [])

    def test_button_retries_at_once_after_a_problem(self):
        self.after(0)
        self.assertEqual(self.after(30), "unreachable")
        self.nest.ask(False)
        self.assertEqual(self.after(1), "opening")

    def test_button_needs_the_setting(self):
        self.core.settings.set("nestOn", False)
        self.after(0)
        with self.assertRaises(ValueError):
            self.nest.ask(True)
        self.assertEqual(self.hub.did, [])

    def test_page_that_can_play_rings_by_itself(self):
        self.open_page()
        self.ring()
        self.after(0)
        self.after(30)
        self.assertEqual(self.hub.did, [])

    def test_silenced_page_is_replaced_by_cast_sound_then_returns(self):
        self.open_page()
        self.ring()
        self.core.nest_sound(False)
        self.assertEqual(self.after(0), "alarm")
        self.core.nest_page(-1)
        self.after(20)
        self.assertEqual(self.hub.did, ["play"])
        self.core.command("done")
        self.after(1)
        self.assertEqual(self.hub.did, ["play", "show"])
        # The next alarm gets a fresh chance to ring from the page.
        self.core.nest_page(1)
        self.after(1)
        self.ring()
        self.after(10)
        self.assertEqual(self.hub.did, ["play", "show"])

    def test_alarm_reaches_an_idle_hub_without_the_page(self):
        self.open_page()
        self.core.nest_page(-1)
        self.hub.screen = "idle"
        self.ring()
        self.after(0)
        self.assertEqual(self.hub.did, [])
        self.after(4)
        self.assertEqual(self.hub.did, ["play"])

    def test_page_that_cannot_load_is_not_repeated(self):
        self.after(0)
        self.assertEqual(self.after(30), "unreachable")
        self.after(300)
        self.assertEqual(self.hub.did, ["show", "clear", "disconnect"])

    def test_hub_problems_are_reported_and_retried(self):
        for failure, state in ((Missing(), "missing"), (Stuck(), "stuck")):
            self.Hub.failure = failure
            self.assertEqual(self.after(61), state)
        self.Hub.failure = None
        self.assertEqual(self.after(10), "stuck")
        self.assertEqual(self.after(61), "opening")

    def test_slow_goodbye_is_not_an_error(self):
        from unittest.mock import Mock
        from potty.nest import hang_up
        hang_up(Mock(disconnect=Mock(side_effect=TimeoutError("join", 1))))

    def test_turning_off_clears_the_hub(self):
        self.open_page()
        self.core.settings.set("remote", False)
        self.assertEqual(self.after(1), "remoteOff")
        self.core.settings.set("nestOn", False)
        self.assertEqual(self.after(1), "off")
        self.assertEqual(self.hub.did, ["clear", "disconnect"])

    def test_page_left_by_an_earlier_run_is_adopted(self):
        self.hub.screen = "other"
        self.core.nest_page(1)
        self.assertEqual(self.after(0), "showing")
        self.assertEqual(self.hub.did, ["adopt"])

    def test_settings_reject_bad_ids(self):
        for bad in ("x", 5, None, "../../a", self.ID.upper()):
            with self.assertRaises(ValueError):
                self.core.settings.set("nestId", bad)


class AppButtonsTest(unittest.TestCase):
    def test_only_the_computer_can_hide_or_close_the_app(self):
        from unittest.mock import Mock
        with tempfile.TemporaryDirectory() as folder:
            core, desktop = Core(folder, Timer(30, Clock()), lambda what, flags: None), Mock()
            where = {}

            class TestServer(Server):
                def finish_request(self, request, client):
                    super().finish_request(request, (where["address"], client[1]))

            server = TestServer(core, desktop, 0, "127.0.0.1")
            threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True).start()
            for address, status, calls in (("192.168.1.50", 403, 0), ("127.0.0.1", 200, 1)):
                where["address"] = address
                for path, action in (("/api/hide", desktop.hide), ("/api/quit", desktop.quit_soon)):
                    c = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
                    c.request("POST", path, "{}", {"Content-Type": "application/json"})
                    self.assertEqual(c.getresponse().status, status)
                    c.close()
                    self.assertEqual(action.call_count, calls)
            core.close()
            server.shutdown()
            server.server_close()


class RobustTest(unittest.TestCase):
    def test_alarm_shows_even_if_windows_cannot_play_sound(self):
        def broken(what, flags):
            raise RuntimeError("Failed to play sound")
        with tempfile.TemporaryDirectory() as folder, self.assertLogs("potty", "ERROR"):
            clock, shown = Clock(), []
            core = Core(folder, Timer(1, clock), broken)
            core.on_ring = lambda: shown.append(1)
            core.command("start")
            clock.now += 61
            self.assertTrue(core.timer.tick())
            core.sync()
            self.assertEqual((core.state()["status"], shown), ("ringing", [1]))
            core.close()

    def test_ticker_survives_errors(self):
        with tempfile.TemporaryDirectory() as folder, self.assertLogs("potty", "ERROR"):
            clock = Clock()
            core = Core(folder, Timer(1, clock), lambda what, flags: None)
            core.on_ring = lambda: 1 / 0
            thread = threading.Thread(target=core.run_ticker, daemon=True)
            thread.start()
            core.command("start")
            clock.now += 61
            time.sleep(0.6)
            self.assertTrue(thread.is_alive())
            core.close()
            thread.join(2)

    def test_freeze_report_is_kept_in_the_log(self):
        from potty import trace
        with tempfile.TemporaryDirectory() as folder:
            hooks = sys.excepthook, threading.excepthook
            (Path(folder) / "freeze.log").write_text("Thread 0x1: stuck here")
            report = trace.start_log(Path(folder))
            try:
                self.assertIn("stuck here", (Path(folder) / "potty.log").read_text("utf-8"))
            finally:
                report.close()
                sys.excepthook, threading.excepthook = hooks
                for name in ("potty", "pywebview", "pystray"):
                    for handler in logging.getLogger(name).handlers[:]:
                        handler.close()
                        logging.getLogger(name).removeHandler(handler)


class AppTest(unittest.TestCase):
    """Real HTTP requests; `address` pretends to be another device."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.played = []
        self.clock = Clock()
        self.core = Core(self.temp.name, Timer(30, self.clock), lambda what, flags: self.played.append((what, flags)))
        self.address = "192.168.1.50"
        test = self

        class TestServer(Server):
            def finish_request(self, request, client):
                super().finish_request(request, (test.address, client[1]))

        self.server = TestServer(self.core, None, 0, "127.0.0.1")
        self.port = self.server.server_port
        threading.Thread(target=self.server.serve_forever, args=(0.05,), daemon=True).start()

    def tearDown(self):
        self.core.close()
        self.server.shutdown()
        self.server.server_close()
        self.temp.cleanup()

    def test_only_a_hub_reports_a_silenced_page(self):
        self.core.command("start")
        self.core.timer.status = "ringing"
        self.call("POST", "/api/nest/sound", {"playing": False}, {"User-Agent": "Laptop"})
        self.assertFalse(self.core.nest_silent)
        self.call("POST", "/api/nest/sound", {"playing": False}, {"User-Agent": "Chrome CrKey/1.56"})
        self.assertTrue(self.core.nest_silent)

    def test_hub_page_is_counted_while_it_is_open(self):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        c.request("GET", "/api/events?nest", headers={"User-Agent": "Chrome CrKey/1.56"})
        c.getresponse().readline()
        self.assertEqual(self.core.nest_pages, 1)
        c.close()

    def call(self, method, path, body=None, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        if body is not None and not isinstance(body, bytes):
            body = json.dumps(body)
        c.request(method, path, body, {"Content-Type": "application/json", **(headers or {})})
        r = c.getresponse()
        data = r.read()
        c.close()
        return r.status, json.loads(data) if r.getheader("Content-Type") == "application/json" else data

    def post(self, path, body=None, **headers):
        return self.call("POST", path, body or {}, headers)

    def ring(self):
        self.post("/api/restart")
        self.clock.now += 36000
        self.assertTrue(self.core.timer.tick())
        self.core.sync()

    def test_remote_controls_timer(self):
        self.assertEqual(self.post("/api/start")[1]["status"], "running")
        self.assertEqual(self.post("/api/stop")[1]["status"], "stopped")
        self.assertEqual(self.post("/api/time", {"minutes": 45})[1]["remaining"], 2700)
        self.assertEqual(self.post("/api/restart")[1]["status"], "running")
        self.assertEqual(self.post("/api/time", {"minutes": 0})[0], 400)
        self.assertEqual(Settings(self.temp.name)["minutes"], 45)

    def test_alarm_loops_until_answered(self):
        for answer in ("done", "snooze", "stop", "restart"):
            self.ring()
            self.assertTrue(self.played[-1][1] & winsound.SND_LOOP)
            self.post("/api/" + answer)
            self.assertEqual(self.played[-1], (None, 0), answer)

    def test_live_updates_and_device_count(self):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        c.request("GET", "/api/events")
        r = c.getresponse()

        def until(check):
            while True:
                line = r.readline()
                if line.startswith(b"data: ") and check(json.loads(line[6:])):
                    return True
        self.assertTrue(until(lambda s: s["devices"] == 1))
        self.post("/api/start")
        self.assertTrue(until(lambda s: s["status"] == "running"))
        self.core.settings.set("remote", False)
        self.core.notify()
        while r.readline():
            pass
        c.close()

    def test_phone_gets_playable_sound(self):
        status, data = self.call("GET", "/api/sound")
        self.assertEqual(status, 200)
        self.assertGreater(len(read_wav(data)[1]), RATE)

    def test_remote_cannot_reach_private_things(self):
        for path in ("/api/settings", "/api/log.csv", "/api/record"):
            self.assertEqual(self.call("GET", path)[0], 403, path)
        for path in ("/api/settings", "/api/sound/test", "/api/record/start", "/api/record/save", "/api/log/clear",
                     "/api/kid", "/api/show"):
            self.assertEqual(self.post(path)[0], 403, path)
        self.assertEqual(self.call("POST", "/api/sound/file", b"x", {"Content-Type": "audio/wav"})[0], 403)
        self.assertEqual(self.call("GET", "/../store.py")[0], 404)

    def test_phone_can_show_the_kid_screen_but_not_set_up_the_hub(self):
        asked = []
        self.server.desktop = types.SimpleNamespace(nest=types.SimpleNamespace(ask=asked.append))
        self.assertEqual(self.post("/api/nest/show")[0], 200)
        self.assertEqual(self.post("/api/nest/show", {"replace": True})[0], 200)
        self.assertEqual(asked, [False, True])
        self.assertEqual(self.post("/api/nest/find")[0], 403)
        self.assertEqual(self.post("/api/settings", {"nestOn": False})[0], 403)

    def test_qr_code_opens_on_the_hub(self):
        self.server.desktop = types.SimpleNamespace(qr=lambda: b"<svg/>")
        self.assertEqual(self.call("GET", "/api/qr.svg"), (200, b"<svg/>"))

    def test_other_time_while_ringing_starts_it_at_once(self):
        """What the Hub's time buttons send."""
        self.ring()
        self.assertEqual(self.post("/api/time", {"minutes": 15})[1]["status"], "ringing")
        state = self.post("/api/restart")[1]
        self.assertEqual((state["status"], state["remaining"], state["doneCount"]), ("running", 900, 0))
        self.assertEqual(self.played[-1], (None, 0))

    def test_outsiders_and_other_websites_are_refused(self):
        self.assertEqual(self.post("/api/start", Origin="http://evil.example")[0], 403)
        self.assertEqual(self.post("/api/start", Host="evil.example")[0], 403)
        self.assertEqual(self.call("POST", "/api/start", b"{}", {"Content-Type": "text/plain"})[0], 415)
        self.assertEqual(self.post("/api/start", Origin=f"http://127.0.0.1:{self.port}")[0], 200)
        self.address = "8.8.8.8"
        self.assertEqual(self.call("GET", "/")[0], 403)

    def test_remote_switch(self):
        self.core.settings.set("remote", False)
        self.assertEqual(self.call("GET", "/")[0], 403)
        self.address = "127.0.0.1"
        self.assertEqual(self.call("GET", "/")[0], 200)

    def test_log(self):
        entry = self.post("/api/log", {"kind": "pee"})[1]["id"]
        self.post("/api/log", {"kind": "accident"})
        self.assertEqual(self.post("/api/log", {"kind": "=cmd"})[0], 400)
        self.assertEqual([e["kind"] for e in self.call("GET", "/api/log")[1]], ["accident", "pee"])
        self.assertEqual(self.call("DELETE", f"/api/log/{entry}")[0], 200)
        self.assertEqual(self.call("DELETE", "/api/log/x")[0], 404)
        self.address = "127.0.0.1"
        self.assertIn(b"accident", self.call("GET", "/api/log.csv")[1])
        self.post("/api/log/clear")
        self.assertEqual(self.call("GET", "/api/log")[1], [])

    def test_phone_sees_the_character_but_cannot_change_it(self):
        status, svg = self.call("GET", "/character/go.svg")
        self.assertEqual(status, 200)
        self.assertEqual(svg, character.draw("go", character.DEFAULT).encode())
        other = {**character.DEFAULT, "animal": "bear"}
        self.assertEqual(self.call("GET", "/character/yay.svg?" + urlencode(other)),
                         (200, character.draw("yay", other).encode()))
        self.assertEqual(self.post("/api/settings", {"character": other})[0], 403)
        self.assertEqual(self.core.state()["character"], character.DEFAULT)

    def test_character_address_is_checked(self):
        for path in ("/character/nap.svg", "/character/.svg", "/fox-go.svg"):
            self.assertEqual(self.call("GET", path)[0], 404, path)
        for query in ("animal=bear", "nonsense", urlencode({**character.DEFAULT, "animal": "cow"})):
            self.assertEqual(self.call("GET", "/character/go.svg?" + query)[0], 400, query)

    def test_computer_changes_the_character_on_every_screen(self):
        self.server.desktop = Desktop(self.core)
        self.address = "127.0.0.1"
        other = {**character.DEFAULT, "animal": "cat", "gender": "boy"}
        self.assertEqual(self.post("/api/settings", {"character": other})[0], 200)
        self.assertEqual(self.call("GET", "/api/state")[1]["character"], other)
        self.assertEqual(self.call("GET", "/character/wait.svg")[1], character.draw("wait", other).encode())
        self.assertEqual(self.post("/api/settings", {"character": {"animal": "cat"}})[0], 400)
        self.assertEqual(self.core.settings["character"], other)

    def test_sound_choice_survives_and_falls_back(self):
        self.address = "127.0.0.1"
        path = Path(self.temp.name) / "in.wav"
        write_wav(path, RATE, tone(.5, 20000))
        good = {"Content-Type": "audio/wav", "X-File-Name": "mi%20voz.mp3"}
        self.assertEqual(self.call("POST", "/api/sound/file", b"not a wav", good)[0], 400)
        self.assertEqual(self.core.settings["sound"], "default")
        self.assertEqual(self.call("POST", "/api/sound/file", path.read_bytes(), good)[0], 200)
        self.assertEqual((self.core.settings["sound"], self.core.settings["fileName"]), ("file", "mi voz.mp3"))
        self.core.sounds.path("file").write_bytes(b"damaged")
        self.core.sounds.set_volume(50)
        self.assertGreater(len(read_wav(self.call("GET", "/api/sound")[1])[1]), RATE * 2)

    def test_recording_is_saved_as_alarm(self):
        sounds = self.core.sounds
        with self.assertRaises(ValueError):
            sounds.save_recording()
        sounds.recorder._samples = tone(1, 6000)
        self.assertTrue(sounds.finish_recording())
        sounds.save_recording()
        self.assertEqual(self.core.settings["sound"], "voice")
        sounds.choose("default")
        self.assertTrue(sounds.has("voice"))

    def test_changing_sound_while_ringing_keeps_ringing(self):
        self.ring()
        self.core.sounds.set_volume(40)
        self.assertTrue(self.played[-1][1] & winsound.SND_LOOP)


class SmallTest(unittest.TestCase):
    def test_hosts(self):
        for good in ("192.168.1.4:8765", "localhost:1", "[::1]:80"):
            self.assertTrue(host_allowed(good), good)
        for bad in ("", "evil.com", "192.168.1.4.evil.com", "[bad"):
            self.assertFalse(host_allowed(bad), bad)

    def test_damaged_settings_use_defaults(self):
        with tempfile.TemporaryDirectory() as folder:
            for text in ("{broken", "[]", '{"minutes": "x", "volume": 20}'):
                Path(folder, "settings.json").write_text(text)
                self.assertEqual(Settings(folder)["minutes"], 30)
            self.assertEqual(Settings(folder)["volume"], 20)


class CharacterSettingTest(unittest.TestCase):
    def test_look_survives_a_restart(self):
        with tempfile.TemporaryDirectory() as folder:
            look = {**character.DEFAULT, "animal": "penguin", "topColor": "white"}
            saved = dict(look)
            settings = Settings(folder)
            settings.set("character", look)
            look["animal"] = "dog"  # the caller's own copy stays theirs
            self.assertEqual(settings["character"], saved)
            self.assertEqual(Settings(folder)["character"], saved)

    def test_damaged_look_falls_back_alone(self):
        with tempfile.TemporaryDirectory() as folder:
            for bad in (None, "fox", [], {}, {**character.DEFAULT, "animal": "cow"}, {**character.DEFAULT, "top": []}):
                Path(folder, "settings.json").write_text(json.dumps({"volume": 20, "character": bad}))
                settings = Settings(folder)
                self.assertEqual((settings["character"], settings["volume"]), (character.DEFAULT, 20), bad)
            with self.assertRaises(ValueError):
                settings.set("character", {"animal": "bear"})

    def test_settings_page_swatches_match_the_drawings(self):
        script = (Path(__file__).parent.parent / "potty" / "web" / "app.js").read_text("utf-8")
        table = re.search(r"const COLORS = \{(.*?)\}", script).group(1)
        self.assertEqual(dict(re.findall(r"(\w+): '(#\w+)'", table)), character.COLORS)


if __name__ == "__main__":
    unittest.main()
