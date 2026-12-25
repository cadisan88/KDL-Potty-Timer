# KDL Potty Timer

A potty-time timer for Windows that phones and tablets on the same WiFi can control.

## Use it

1. Open `dist\KDL Potty Timer\KDL Potty Timer.exe`. Keep the whole `KDL Potty Timer` folder together if you move it.
   To put it on the desktop, right-click the exe and choose Send to > Desktop.
2. The first time, Windows may ask about network access. Allow **private networks**, or phones can't connect.
3. To record your child, open **Settings > Record your child's voice**.
4. To connect a phone, scan the code in **Settings > Phones and tablets**, then tap **Turn on sound** on the phone.

**Minimize to tray** and the window's X keep the timer running beside the Windows clock; click the fox icon there to come back.
**Close app** stops everything, including the background process.
To leave the kid screen, click ✕ in its corner, press Esc, or click **Close kid screen** in the main window.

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
