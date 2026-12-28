# KDL Potty Timer

A potty-time timer for Windows that phones and tablets on the same WiFi can control.

## Use it

1. Open `dist\KDL Potty Timer\KDL Potty Timer.exe`. Keep the whole `KDL Potty Timer` folder together if you move it.
   To put it on the desktop, right-click the exe and choose Send to > Desktop.
2. The first time, Windows may ask about network access. Allow it, or phones and the Nest Hub can't connect.
   If your WiFi is marked "Public" in Windows, allow **public networks** too, or change the WiFi to Private.
3. To record your child, open **Settings > Record your child's voice**.
4. To connect a phone, scan the code in **Settings > Phones and tablets**, then tap **Turn on sound** on the phone.

**Minimize to tray** and the window's X keep the timer running beside the Windows clock; click the fox icon there to come back.
**Close app** stops everything, including the background process.
To leave the kid screen, click ✕ in its corner, press Esc, or click **Close kid screen** in the main window.

## Character

In **Settings > Character** choose a fox, bear, bunny, penguin, dog or cat, girl or boy, the clothes, what goes on the
head, glasses, a bow and their colours. Each tap is saved, and every open screen (the alarm, the kid screen, phones and
the Nest Hub) changes right away. Only the computer can change it. The app's own icon stays a fox.

## Nest Hub

1. Open **Settings > Google Nest Hub**, press **Find**, and tick **Show the Kid Screen on it**.
2. Tap the Hub's screen once, so the page may play the alarm. If nobody taps it, the alarm is cast like music
   instead: the character disappears while it rings and comes back afterwards.

- **15, 30, 45, 60 min** change the time, as in the app. While it rings, they also stop the alarm and start counting.
- The small button in the corner shows a QR code that opens the controls on a phone.
- The page never replaces music, videos or calls by itself. It returns about 30 seconds after they end.
- To bring it back sooner, press **Show on Nest Hub** on the Timer tab, on the computer or a phone. If something is
  playing there, press it again to replace it.
- The alarm plays at the Hub's own volume.
- If Settings says the Hub isn't taking commands, reboot it in the Google Home app
  (its settings > More > Reboot) or unplug it for 10 seconds.
- The Hub opens the page through DashCast, a free public page, so starting it needs internet. DashCast's page gets
  this computer's address on your WiFi, never your log or recordings.

## Good to know

- Phones must keep the page open with the screen on. A locked phone may not ring; the computer always does.
- Anyone on your WiFi can control the timer and see or change the potty log. Only the computer can change sounds and settings.
- Settings, recordings and the log are kept in `%LOCALAPPDATA%\PottyTimer`.

## If something goes wrong

Open **Settings > Open the problem log folder**. `potty.log` lists what the app did and any errors.
If the app freezes, close it from Task Manager and open it again: a report of where it was stuck is added to `potty.log`.

## Change it

- Run from source: `.venv\Scripts\pythonw run.pyw`
- Run the tests: `.venv\Scripts\python tests\test_potty.py`
- Build the program again: exit the app first, then run `build.bat`
