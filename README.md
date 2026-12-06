# Auto Deafen for Discord

Say **"auto deafen"** and you're deafened in Discord. Say **"end deafen"** to undeafen.
Speech recognition runs offline with [Vosk](https://alphacephei.com/vosk/), so no audio leaves your computer.

## How it works

The script listens to your mic for just those two phrases. When it hears one, it presses
Discord's **Toggle Deafen** keybind for you. It captures the mic on its own, apart from Discord,
so it can still hear "end deafen" while you're deafened.

## Setup (Windows)

1. Install [Python 3.9+](https://www.python.org/downloads/).
2. In Discord: **User Settings → Keybinds → Add a Keybind**, set the action to **Toggle Deafen** and the keybind to **Ctrl+Shift+D**.
3. Double-click **`setup.bat`**. It installs the packages and downloads the ~40 MB speech model, and writes its output to `setup_log.txt`.
4. Double-click **`start.bat`** to run it. Keep the window open (minimized is fine).

### macOS / Linux

```
pip install -r requirements.txt
python auto_deafen.py
```
Use **Cmd+Shift+D** on macOS, and give your terminal Accessibility and Microphone permission.
On Linux, key presses need X11.

## Customizing

The settings are at the top of `auto_deafen.py`:
- `DEAFEN_PHRASE` / `UNDEAFEN_PHRASE`: the trigger phrases. Use common English words, because the small model ignores words it doesn't know ("undeafen" isn't one it knows).
- `MODIFIERS` / `KEY`: change these if you used a different keybind.
- `MIC_DEVICE`: run `python auto_deafen.py --list-mics` to pick a mic.

## Notes

- Keybinds don't fire while Discord's settings page is open.
- If it doesn't work inside some games, install **Discord System Helper** (Discord shows the prompt in Keybind settings).
- The script keeps track of whether it thinks you're deafened. If you deafen manually, saying the other phrase once puts it back in sync.
