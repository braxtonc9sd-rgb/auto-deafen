"""
Auto Deafen for Discord
-----------------------
Listens to your microphone (fully offline, using Vosk) and presses
Discord's "Toggle Deafen" keybind when you say a trigger phrase.

  Say "auto deafen"  -> deafens you
  Say "end deafen"   -> undeafens you

Discord's own mic mute/deafen does not stop this script from hearing you,
because it captures the mic separately. That means you can undeafen by voice.

Setup: see README.md
"""

import json
import os
import queue
import sys
import time
import urllib.request
import zipfile

import sounddevice as sd
from pynput.keyboard import Controller, Key
from vosk import KaldiRecognizer, Model, SetLogLevel

# ---------------- settings you can change ----------------
DEAFEN_PHRASE = "auto deafen"
UNDEAFEN_PHRASE = "end deafen"

# Must match the "Toggle Deafen" keybind you set in Discord
# (User Settings -> Keybinds). Default here: Ctrl+Shift+D (Cmd+Shift+D on Mac).
MODIFIERS = [Key.cmd if sys.platform == "darwin" else Key.ctrl, Key.shift]
KEY = "d"

COOLDOWN_SECONDS = 1.5  # ignore repeat triggers within this window
SAMPLE_RATE = 16000
MIC_DEVICE = None       # None = system default mic; or set an index from --list-mics
# ----------------------------------------------------------

MODEL_NAME = "vosk-model-small-en-us-0.15"
MODEL_URL = f"https://alphacephei.com/vosk/models/{MODEL_NAME}.zip"
HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(HERE, MODEL_NAME)

keyboard = Controller()
audio_q: "queue.Queue[bytes]" = queue.Queue()


def ensure_model() -> None:
    """Download the small English model (~40 MB) the first time."""
    if os.path.isdir(MODEL_DIR):
        return
    zip_path = MODEL_DIR + ".zip"
    print(f"Downloading speech model (~40 MB) from {MODEL_URL} ...")
    urllib.request.urlretrieve(MODEL_URL, zip_path)
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(HERE)
    os.remove(zip_path)
    print("Model ready.")


def press_toggle_deafen() -> None:
    for m in MODIFIERS:
        keyboard.press(m)
    keyboard.press(KEY)
    keyboard.release(KEY)
    for m in reversed(MODIFIERS):
        keyboard.release(m)


def audio_callback(indata, frames, time_info, status) -> None:
    if status:
        print(status, file=sys.stderr)
    audio_q.put(bytes(indata))


def main() -> None:
    if "--list-mics" in sys.argv:
        print(sd.query_devices())
        return

    ensure_model()
    SetLogLevel(-1)
    model = Model(MODEL_DIR)

    # Restricting the vocabulary to just our phrases makes recognition far more
    # accurate and cuts false triggers. "[unk]" soaks up everything else you say.
    grammar = json.dumps([DEAFEN_PHRASE, UNDEAFEN_PHRASE, "[unk]"])
    rec = KaldiRecognizer(model, SAMPLE_RATE, grammar)

    deafened = False
    last_trigger = 0.0

    with sd.RawInputStream(
        samplerate=SAMPLE_RATE,
        blocksize=8000,
        dtype="int16",
        channels=1,
        device=MIC_DEVICE,
        callback=audio_callback,
    ):
        print(f'Listening... say "{DEAFEN_PHRASE}" or "{UNDEAFEN_PHRASE}". Ctrl+C to quit.')
        while True:
            data = audio_q.get()
            if not rec.AcceptWaveform(data):
                continue

            text = json.loads(rec.Result()).get("text", "").strip()
            if not text:
                continue

            now = time.time()
            if now - last_trigger < COOLDOWN_SECONDS:
                continue

            if DEAFEN_PHRASE in text and not deafened:
                press_toggle_deafen()
                deafened = True
                last_trigger = now
                print("🔇 Deafened")
            elif UNDEAFEN_PHRASE in text and deafened:
                press_toggle_deafen()
                deafened = False
                last_trigger = now
                print("🔊 Undeafened")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nBye.")
