# KDL Potty Timer: features for version 1

A Windows desktop timer that reminds the family it's potty time. Any phone, tablet or computer on the home WiFi can control it from a browser.

The desktop app holds the only real timer. Phones display it and send commands, so every screen always shows the same time.

## 1. Timer

- Selectable time from 1 to 180 minutes. The first time the app runs, it is 30.
- Quick buttons: 15, 30, 45 and 60 minutes.
- The app remembers the last time set, even after it is closed.

| Button | What it does |
|---|---|
| Start | Starts the countdown, or continues it after Stop |
| Stop | Pauses the countdown and keeps the remaining time |
| Restart | Goes back to the last time set and starts counting |

- Choosing a new time while the timer is running restarts it with the new time.
- The countdown stays correct if the computer is slow or sleeps. If time ran out during sleep, the alarm rings on wake.

## 2. When time is up

- The sound repeats on the desktop and on every connected device until someone responds on any of them. It never stops by itself.
- **We went!** silences every device, opens the potty log and starts the next countdown with the last time set.
- **Snooze** silences every device and rings again in 5 minutes. It does not change the last time set.
- **Stop** silences every device and leaves the timer stopped. **Restart** silences them and starts a new countdown.
- The desktop window comes to the front when the alarm starts.

## 3. Sound

- A friendly default sound is included.
- **Record a voice**, such as your child's, in the desktop app: record up to 15 seconds, listen back, then save it as the alarm. Silence at both ends is trimmed and quiet recordings are made louder.
- Choose a custom MP3, WAV or M4A file from the desktop app. The first 60 seconds are used.
- Test button and volume control. Switch between the default sound, the recording and the file without losing any of them.
- The app keeps its own copy of the custom file, so moving the original does not break the alarm.
- Phones play the same sound as the desktop.

## 4. Remote control from the browser

- The desktop app shows the address and a QR code to scan. Nothing to install on the phone.
- Remote controls: Start, Stop, Restart, choose the time, Snooze, We went!, and the potty log.
- Changes appear on all devices within about a second.
- If the connection drops, the page says so clearly and reconnects by itself.
- Each phone shows an "Enable sound" button when the page opens (see Limits).
- The desktop app shows how many devices are connected.
- The port can be changed, and remote control can be turned off.

### Access

- No PIN: anyone on the home WiFi can control the timer.
- The app only answers devices on the local network.
- Commands sent by other websites are rejected.
- Remote devices cannot change the sound file, change app settings or read files on the computer.

### HTTP interface

| Method | Address | Purpose |
|---|---|---|
| GET | `/` | Remote control page |
| GET | `/kid` | Kid screen |
| GET | `/api/state` | Status, remaining time and last time set |
| GET | `/api/events` | Live updates |
| GET | `/api/qr.svg` | QR code of the remote control page |
| GET | `/api/sound` | Current alarm sound |
| GET | `/character/{pose}.svg` | The character (`wait`, `go` or `yay`) in the saved look, or in the complete look given in the query |
| POST | `/api/start`, `/api/stop`, `/api/restart` | Control the timer |
| POST | `/api/time` | Set the time in minutes |
| POST | `/api/snooze`, `/api/done` | Respond to the alarm |
| POST | `/api/nest/show` | Show the Kid Screen on the chosen Nest Hub |
| GET, POST | `/api/log` | Read or add potty log entries |
| DELETE | `/api/log/{id}` | Undo an entry |

## 5. Kid screen

- Full screen, on the desktop or on a tablet through the browser.
- The chosen character (Little Fox from the story until it is changed), with a circle that shrinks as time passes. No numbers to read.
- When time is up, the character does the "I need to go potty!" pose with "Potty time! / ¡Hora de ir al baño!"
- After We went!, the character celebrates with stars.
- No controls on this screen that a child could press by accident.

### On a Google Nest Hub

- The character and the countdown, with Stop and Restart. When it rings: "We went!", then pee, poop, both or nothing yet.
- Quick buttons: 15, 30, 45 and 60 minutes. While it rings, they answer the alarm and start the new time at once.
- A small corner button shows the QR code for the phone controls. It closes with a tap, after a minute, or when it rings.
- Rings from the page after one tap on the Hub; otherwise the alarm is cast like music and the page returns afterwards.
- Never interrupts music, videos or calls by itself. Comes back when the Hub has been idle for 30 seconds.
- **Show on Nest Hub** on the Timer tab, on the computer and phones, once a Hub is chosen and turned on. It brings the
  page back at once and asks for a second tap before replacing something else. Choosing the Hub stays on the computer.
- Settings say what is happening, including when the Hub needs a restart. Closing the app clears the Hub.

### Character personalization

In the computer's Settings, with a preview of the three poses:

- Fox, bear, bunny, penguin, dog or cat, as a girl or a boy.
- T-shirt, shirt, short dress or long dress. Pants, shorts or skirt when not wearing a dress.
- On the head: nothing, hair bow, baseball cap, hat or headband. Glasses and a bow can be added.
- 8 colours for each piece.
- Every tap is saved, remembered after the app is closed, and shown at once on every screen.
- All characters share the same drawing style. The app's own icon stays a fox.

## 6. Potty log and stars

- One tap to record: pee, poop, both, nothing or accident. Skipping is allowed.
- Pee, poop or both earns a star. Accidents are recorded without any negative message.
- Entries can be added at any time, and undone.
- Today view: stars, entries and time since the last success.
- Week view: successes and accidents by time of day, to help choose a better interval.
- The log is stored only on the computer. It can be exported to CSV or deleted.

## 7. Desktop behaviour

- Closing the window keeps the timer running in the system tray. Exit is in the tray menu.
- Option to start with Windows (off by default).
- Option to keep the computer awake while the timer runs (on by default).
- English and Spanish.

## Limits to know about

- **Phones need one tap to allow sound.** Browsers block sound until the page is touched.
- **A locked phone may not ring.** The page must stay open with the screen on. The desktop is the alarm to rely on.
- **Windows asks for firewall permission** on first run. Allow private networks only.
- **The address can change** if the router gives the computer a new one. Scan the QR code again.
- **The computer must be on** for the timer and the remote control to work.

## Later ideas

- Quiet hours for naps and nights
- PIN for remote devices
- Different times for different parts of the day
- Profiles for more than one child
- Phone app with alarms that ring when the phone is locked

## Decisions made

- One child.
- We went! always starts the next countdown.
- The alarm never stops by itself.
- Snooze is fixed at 5 minutes.
- Built with Python.
