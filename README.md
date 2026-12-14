# d-practice-cam

[日本語](README_jp.md)

A lap timer for FPV drones. It watches the video from USB video receivers (5.8 GHz, up to 4) for markers on the gate, times each lap, and announces the pilot name and lap time.

This app is made for practice sessions. It has no race features, and none are planned.

For Windows 10/11.

There are two downloads on the [Releases](https://github.com/chibaron/d-practice-cam/releases/latest) page:

- `d-practice-cam_en_<date>.zip` (English): Announcements use Windows speech synthesis.
- `d-practice-cam_ja_<date>.zip` (Japanese): The English version plus the VOICEVOX parts that make the Japanese announcement voice (VOICEVOX, Shikoku Metan). Announcements start in Japanese. **The voice is made at the first start, so the app takes some time to start the first time** (see below).

## What's in the folder

```
d-practice-cam\
  d-practice-cam.exe    Start the app
  debug.bat            Start the app and show the log (for troubleshooting)
  config.yaml          Settings (created at startup if missing)
  README_jp.md         This guide in Japanese
  docs\images\         Images for this guide
  sound\               Lap, error, and start sounds (sound\voice\ is the Japanese voice, made at the first start of the Japanese version)
  voicevox\            VOICEVOX parts that make the Japanese voice (Japanese version only)
  _internal\           The app itself (do not touch)
```

Put the whole folder anywhere you like. Keep `_internal\` and `sound\` in the same folder as the exe.

## Getting started

1. **Connect the receivers**: Connect up to 4 USB video receivers. Several receivers on one USB hub may not show video, so use one USB port per receiver if you can.
2. **Put up the markers**: The app uses **FpvGateMarker (FGM)** by default. For the marker images and how to make and mount them (left and right posts, or a ring for a round gate), see [FpvGateMarker](https://github.com/chibaron/fpv-gate-marker). Ready-to-print images (left and right posts, and a ring for a 600 mm round gate) are in its [print/](https://github.com/chibaron/fpv-gate-marker/tree/main/print) folder.
   - **ArUco markers (the same as TinyViewPlus) also work.** Select ArUco under `Marker type` in the settings (S key). Gates already marked for TinyViewPlus work as they are.
3. Start `d-practice-cam.exe`.

If your receiver's device name does not contain `USB2.0 PC CAMERA` or `USB Video`, enter it under `Receiver device names` in the settings (S key).

## How to use

### 1. Start the app (standby)

![Standby screen](docs/images/main-standby.jpg)

At startup the app finds the receivers, shows their video, and goes into **standby**. Laps are not timed in standby ("PRESS SPACE TO START" appears in the center of the screen). Receivers are detected automatically when you plug them in or remove them.

If there are lap records from before, the app **asks whether to delete them** before the video appears. OK deletes them and starts empty; Cancel keeps them and continues from before (see lap records in [step 2](#2-press-space-to-start-timing)).

- **Set the bands**: The top left of each video shows that channel's band (F1, F4, etc.). If it is wrong, press 1-4 or click the video and choose again (standby only). Bands are remembered for each USB port a receiver is connected to, so they do not get swapped when you unplug and reconnect receivers.
- **Check the gate**: A green frame appears when a marker is visible, which helps you check the gate position. A marker outlined in yellow was found but does not count as a gate yet (for FGM: for example, only one side is visible; for ArUco: fewer markers than required), so passing it is not timed.

### 2. Press Space to start timing

**Press Space to start timing.** Press it again to return to standby. Channels are shown side by side, and each channel's laps are listed below its video.

![Screen while timing](docs/images/main-running.jpg)

| No. | What it shows |
| --- | --- |
| 1 | The state (`STANDBY` or `RUNNING`) and the time since timing started |
| 2 | The band. If a pilot name was read from a QR code, it is added, like `F1:CHO!` (see [Pilot names](#pilot-names-qr-codes)) |
| 3 | The capture frame rate. Green is normal (see [Troubleshooting](#troubleshooting)) |
| 4 | While a marker is visible, a green frame is drawn around the video and the marker |
| 5 | A timer that counts up from the last pass and goes back to 0 at each pass (`--.--` before the start) |
| 6 | Laps, newest first: pilot name, lap time, and `[lap count] total time` since the start |
| 7 | A green lap is that pilot's best lap (the one shown as BEST LAP in the ranking window) |
| 8 | `----HH:MM:SS----` is the time of a start, so it separates sessions |
| 9 | The 3 laps with a light blue line are that pilot's best 3 consecutive laps (the FASTEST 3 CONSECUTIVE LAPS record in the ranking window) |
| 10 | A pink `[lap count] total time` is that pilot's most-laps-in-90-seconds record (the same numbers as MOST LAPS IN 90s in the ranking window) |

- The first pass on each channel is the start. Every pass after that times a lap. A pass at or below `minLap` (the minimum lap time) plays an error sound and is not counted (no sound if it is 3 seconds or less after the last counted pass, such as the same gate seen twice).
- 60 seconds after the last pass (the default; you can change it on the General tab in the settings), the channel's frequency is released and it is "cleared". The next pass is a new start.
- While there is no video (static, or the receiver's blue or black screen), the app does not look for markers. Video is checked every second while there is video and every 0.1 seconds while there is none. If the loss lasts 3 seconds after it is noticed (the default; 0 = never), the channel is cleared, up to about 4 seconds after the video is lost. A shorter loss of video does not end the session.
- **Seeing older laps**: The text size of the list stays the same; a larger window (or full screen) shows more rows. To see older laps that do not fit, turn the mouse wheel over that channel's list, or use the scroll bar at its right edge (drag the bar, or click above or below it to move one page). While you are looking at older laps, new laps do not move the list; scroll back up to go to the newest.
- **Lap records**: Every pass is added to `laps/laps.jsonl` next to the exe (one file, not split by date). When the app starts and this file exists, it asks whether to delete it. **OK** deletes it and starts empty; **Cancel** keeps it and goes on recording after it (the lap list and ranking continue too). A deleted file cannot be brought back.

### 3. See the ranking (K key)

![Ranking window](docs/images/ranking.png)

A separate window shows three tables, from top to bottom. Press K to open or close it. A channel with no pilot name is listed under its band (`F4` in the example above). The color of each table name (green, light blue, pink) is the color used to mark that record's laps in the lap list on the main screen.

| Table | What it shows |
| --- | --- |
| BEST LAP | Each pilot's best lap (fastest first) |
| FASTEST 3 CONSECUTIVE LAPS | The best 3 consecutive laps (fastest total first). The 3 laps must be in the same session, from a start until the channel is reset or timing stops; laps from different sessions do not count together |
| MOST LAPS IN 90s | Most laps in 90 seconds, shown as laps/time: `5/1:39.26` is 5 laps in 1 minute 39.26 seconds. Most laps first, and for equal laps, shortest time first. It counts laps and time up to the first pass after 90 seconds from the start (a lap in progress at 90 seconds counts if it is finished) |

The ranking is worked out from all laps in the lap records (`laps/laps.jsonl`). If you keep the records when the app starts, it continues from before.

### 4. Remove a wrong lap

![A lap marked as wrong](docs/images/lap-void.png)

If a lap was timed wrongly (a false pass or a missed pass), you can leave it out of the ranking.

1. Click that row in the lap list to select it (an orange frame)
2. Press Delete (or Backspace)

The lap stays in the list, grayed out and crossed through, and is left out of the ranking (the next best record moves up). For 3 consecutive laps, the run stops at the removed lap, so 3 laps across it do not count. For most laps in 90 seconds, removing a lap before 90 seconds is reached drops the record of that flight. Press Delete again to bring it back. This works while timing too. The lap count and total of the other rows are not changed. A false pass (a pass detected when the drone did not go through the gate) splits one lap into two, so **remove both of them** (if you remove only one, the short lap left over can become the best lap). If short false laps happen often, raise `minLap`.

### Keys

| Key | Action |
| --- | --- |
| Space | Start / stop timing (a sound plays at the start) |
| 1-4 / click a video | Change that channel's band (E1, F4, etc.; standby only) |
| S | Settings (standby only) |
| K | Open / close the ranking window |
| Click a lap, then Delete | Mark that lap as wrong / bring it back (works while timing too) |
| T | Switch the colors: dark (the default) / light (easy to read in sunlight) |
| F | Full screen (Esc to exit) |
| R | Search for receivers again (standby only; normally automatic) |
| Q | Quit (asks first; the window's close button asks too. Esc does not quit) |

## Pilot names (QR codes)

Show the pilot name as a QR code on the Betaflight startup screen to time laps for each pilot. To create the QR code, see [QR Boot Logo Maker](https://chibaron.github.io/qr-boot-logo-maker/).

The app reads the QR code that appears in the video when a drone starts up and uses it as that channel's pilot name. It appears on screen like `F1:CHO!`.

- When a QR code is read, the app announces the entry, and the next pass is the start. If you restart the drone, it enters again right away, even with the same name.
- A channel with no QR code read, or one that was cleared because no one passed, uses the band name (F1, etc.).

## Sounds and announcements

| When | What you hear |
| --- | --- |
| Timing starts | Start sound |
| QR code read | "CHO!, entry" |
| Start (first pass) | Lap sound, then "CHO!, start" |
| Lap | Lap sound, then "CHO!, 11.0, lap 3, total 35 seconds" (laps of 60 seconds or more play the sound only) |
| Lap that sets a new best lap | A different lap sound, and "new best lap" at the end of the lap announcement |
| Pass at or below `minLap` | Error sound (none at 3 seconds or less) |
| No pass until the release time (default 60 seconds), or video lost (default 3 seconds) | "F1, clear" |

- If someone passes during an announcement, the announcement stops and the lap sound plays first.
- The English version announces in English with Windows speech synthesis. An English voice must be installed.
- The Japanese version announces in Japanese with the voice in `sound\voice\`. You can switch the language under `Announcement language` on the QR & Announcements tab. Without `sound\voice\`, Japanese uses Windows speech synthesis (a Japanese voice must be installed in Windows).
- **The Japanese voice (Japanese version) is made at the first start**: The app makes the wav files for set phrases (lap times, lap counts, entry, and so on; about 1350 files) in the Shikoku Metan voice with the bundled VOICEVOX parts (`voicevox\`), and puts them in `sound\voice\`. A window shows the progress, and the app does not start until it is done. If you press Quit, the files already made are kept, and the rest are made at the next start. If wav files go missing from `sound\voice\` later (for example, you delete them), they are made again at the next start. Pilot names go in `sound\pilot\`.
- **Pilot names are not included** (only `CHO!`, `GORI`, and `KUMACHAN` are in `sound\pilot\` of the Japanese version). In the Japanese version, the app makes `sound\pilot\<name>.wav` in the VOICEVOX voice (Shikoku Metan, the same as `sound\voice\`) for a name that has no wav. The Japanese version includes the VOICEVOX speech synthesis parts (`voicevox\`), so this works even on a PC without VOICEVOX (see below).
- `Announce lap count and total` on the QR & Announcements tab sets whether the lap count and total time are read.
- To turn off all sounds, set `enabled` to `false` under `sound` in `config.yaml`.

### Reading pilot names in the VOICEVOX voice

This is for Japanese announcements only (English announcements do not use wav files and are read with Windows speech synthesis).

**It is made for you.** The first time a name with no wav is announced, the app makes `sound\pilot\<name>.wav` in the VOICEVOX voice (四国めたん / Shikoku Metan, ノーマル / Normal, speed 1.2). The `voicevox\` folder next to the exe of the Japanese version has the VOICEVOX speech synthesis parts (VOICEVOX CORE), so you do not need to install [VOICEVOX](https://voicevox.hiroshiba.jp/).

- Making one name takes 1 to 3 seconds. The announcement for that name waits; timing and lap sounds do not stop.
- If the `voicevox\` folder is missing (deleted), the wav is made in the Windows speech voice.
- A wav is made only once. To change a name made in the Windows voice to the VOICEVOX voice, delete that wav in `sound\pilot\`. It is made again at the next announcement.
- If the name is read wrongly, set its reading on the Pilot name readings tab of the settings (see below). You can also make the wav yourself as follows.

**Making the wav yourself:**

1. Install and start [VOICEVOX](https://voicevox.hiroshiba.jp/), and choose **四国めたん (Shikoku Metan), ノーマル (Normal)**. The voice in `sound\voice\` uses a speed of 1.2.
2. Type the pilot name, and export it as a wav. Keep the default output settings (mono, 24 kHz). With other settings, the name and the following words may not join smoothly.
3. Name the file exactly as the name in the QR code, like `CHO!.wav`, and put it in `sound\pilot\` next to the exe. If a wav made with the Windows voice is already there, overwrite it.

## LapRF output (LiveTime, etc.)

The app can send gate passes with a LapRF-compatible protocol to software that supports LapRF, such as LiveTime. This is off by default.

1. Turn on `Send passes with the LapRF protocol` on the General tab in the settings. Windows may ask you to allow network access.
2. In the other software, add a LapRF timer with this PC's IP address and port 5403.
3. Press Space to start timing. Passes are sent only while timing. A pass at or below `minLap` is not sent, so set `minLap` no higher than the minimum lap time in the other software.

Channels use the bands set in this app. Changing frequencies from the other software has no effect here.

## Settings

Change everyday settings in the **settings dialog (S key)**, available in standby. Settings are saved in `config.yaml` next to the exe.

The settings dialog can be shown in English or Japanese (`Language of this window` on the General tab). A change applies from the next time a dialog opens. The main screen and the ranking are always in English.

### General

![General tab of the settings](docs/images/settings-general.png)

| Item | Default | Description |
| --- | --- | --- |
| `Language of this window` | English | Language of the settings dialog and other dialogs (English / Japanese) |
| `CH1 band` to `CH4 band` | | Band of each channel (you can also change it with keys 1-4 or by clicking the video) |
| `Color theme (T key)` | Dark | Color theme. Light uses a white background that is easier to read in sunlight |
| `Receiver device names` | | Names of video devices to use as receivers (comma separated; part of the name is enough) |
| `Marker type` | FGM | Marker type (FGM / ArUco) |
| `Minimum ArUco marker size (%)` | 5 | Minimum ArUco marker size relative to the video height. Smaller markers are ignored (avoids reacting to distant gates) |
| `Markers required at once` | 1 | Number of ArUco markers that must be visible at once (ArUco only) |
| `FGM scan line interval (px)` | 4 | Spacing of the horizontal lines used to search for FGM |
| `FGM lines required for a marker` | 3 | An FGM is found when it is seen on this many consecutive lines |
| `Minimum FGM marker size (%)` | 4 | Minimum FGM marker width relative to the video height. Smaller markers are ignored |
| `FGM stripe tolerance` | 0.35 | How far the FGM stripe spacing may be off. Smaller rejects more false detections but makes distant markers harder to read |
| `Wait after marker appears (ms)` | 30 | A marker counts as visible after it is seen this long (ignores false detections). 0 = immediately |
| `Wait after marker is lost (ms)` | 200 | Time after the marker disappears before the pass is confirmed |
| `Seconds until the frequency is released` | 60 | If no pass for this many seconds, the channel is cleared and returns to the band name. 0 = never |
| `Clear when video is lost for (ms)` | 3000 | Clear the channel when there is no video for this long. 0 = never |
| `Send passes with the LapRF protocol` | Off | Send passes with a LapRF-compatible protocol on TCP port 5403 (see [LapRF output](#laprf-output-livetime-etc)) |

### QR & Announcements

![QR & Announcements tab of the settings](docs/images/settings-qr.png)

| Item | Default | Description |
| --- | --- | --- |
| `Read pilot names from QR codes` | On | Read pilot names from QR codes |
| `QR scan interval (ms)` | 500 | How often to look for QR codes (shorter uses more CPU) |
| `Announce pilot names` | On | Make announcements |
| `Announce lap count and total` | On | Add the lap count and total time to lap announcements |
| `Announcement language` | English | Announcement language (English / Japanese) |
| `QR read` / `Start pass` / `Lap` / `Lap count and total` / `New best lap` / `Clear` | | Text read by speech synthesis. `{name}` pilot name, `{band}` band, `{time}` lap time, `{lap}` lap count, `{total}` total seconds |
| `Speech voice` | Empty | Part of the speech voice name (empty = a voice for the language) |
| `Test name and time (sec)` | | Name and time used by the `Test ...` buttons |

### Pilot name readings

![Pilot name readings tab of the settings](docs/images/settings-readings.png)

Sets how a pilot name is read in Japanese announcements (for example `CHO!` -> `ちょー`). English announcements do not use it.

- Type the name exactly as in the QR code (including upper and lower case).
- Names that already have a wav in `sound\pilot\` are listed even without a reading (the reading is empty). Select one, type its reading, and press `Add / change`; its wav is made again with the new reading.
- `Add / change` adds or changes a row. Select a row and press `Delete` to remove it. `Test` plays "name, entry" with that reading.
- When you press `Save`, the app deletes `sound\pilot\<name>.wav` of each name whose reading changed, and makes it again with the new reading at the next announcement (a wav you made yourself is deleted too).

### Course

![Course tab of the settings](docs/images/settings-course.png)

| Item | Default | Description |
| --- | --- | --- |
| `minLap` | 10 | Laps at or below this (seconds) are not counted |
| `sessionTime1` | 90 | Seconds for MOST LAPS IN 90s in the ranking |

Other items (`betterLap`, `lapMeterMax`, and so on) are not used by this app.

## Troubleshooting

- **Version**: The version is the build date (for example `20261110`). It appears in the window title, at the bottom right of the standby banner, and at the top of the log. Please include it when you report a problem.
- **Log**: Written to `d-practice-cam.log` next to the exe.
- **debug.bat**: Starts the app with a console window showing a detailed log. Closing that window also closes the app.
- **No video from a receiver (NO SIGNAL)**: Check that no other app (OBS, or a second copy of d-practice-cam) is using the receiver. Connecting directly instead of through a USB hub may help.
- **Receiver not found**: Start with debug.bat and the log lists the video devices found. Enter the name under `Receiver device names` in the settings.
- **Some passes are not detected**: Check the fps at the top right of each video. It should be close to the receiver's frame rate (about 30 or 60). It is green at 28 or more and red at 20 or less. If it is lower, the PC is not fast enough. Try using fewer receivers (channels).

## License and credits

- This app is released under the MIT License (see `LICENSE`).
- This app uses open source software such as OpenCV, Python, and numpy. Their licenses are in `THIRD_PARTY_LICENSES\`.
- Japanese announcement voice (`sound\voice\` and the pilot name wav files that the Japanese version makes): VOICEVOX:四国めたん
- `voicevox\` of the Japanese version has the VOICEVOX speech synthesis parts ([VOICEVOX CORE](https://github.com/VOICEVOX/voicevox_core) is under the MIT License). The terms of VOICEVOX ONNX Runtime and the VOICEVOX voice model are in `voicevox\onnxruntime\TERMS.txt` and `voicevox\models\TERMS.txt` (Japanese), and the license of the Open JTalk dictionary is in `voicevox\dict\open_jtalk_dic_utf_8-1.11\COPYING`. Credit "VOICEVOX:四国めたん" when you use the voice made with them.
- Sound effects (`sound\lap.wav`, `bestlap.wav`, `errorlap.wav`, `boot.wav`): Made for this app and can be used on the same terms as the app.

## For developers

How to run from source and build the exe. The specification is in [docs/spec.md](docs/spec.md) (Japanese).

```
pip install -r requirements.txt
python main.py                      # Run from source (--video a.mp4 lets you try it without receivers)
python tests/test_app.py            # Check operation with synthetic video
python tools/make_voice.py          # Make the Japanese voice (sound\voice\) with VOICEVOX (start VOICEVOX first)
python tools/get_voicevox.py        # Get the VOICEVOX CORE parts for the Japanese version into voicevox\ (you agree to the terms)
pip install pyinstaller
python tools/build_exe.py           # Build the exe in dist\d-practice-cam\ (about 300 MB)
python tools/build_exe.py --public  # Build the public zips (dist\d-practice-cam_en_<date>.zip and dist\d-practice-cam_ja_<date>.zip)
```

`tools/build_exe.py` places `sound\` (including `sound\voice\`), `voicevox\` (if present), `config.yaml` (if present), `debug.bat`, `README.md`, and `README_jp.md` next to the exe. The public build (`--public`) leaves out `config.yaml` and `sound\voice\` (`sound\` has only the sound effects), and only the Japanese zip has `voicevox\`. When `config.yaml` does not exist yet and `sound\voice\` has wav files or `voicevox\` exists, the app starts with Japanese announcements.

The Japanese voice wav files are not in this repository or in the public zips. With `voicevox\`, the app makes them when it starts. You can also make all the wav files in `sound\voice\` by starting [VOICEVOX](https://voicevox.hiroshiba.jp/) and running `python tools/make_voice.py` (Shikoku Metan, Normal, speed 1.2). Credit "VOICEVOX:四国めたん" when you distribute them.
`sound\voice\` (voice wav files, about 71 MB), `voicevox\` (about 170 MB), and `config.yaml` are not in Git.
