"""
tts.py -- turns narration.json into one MP3 per beat plus audio/durations.json.

Run: python _Code/tts.py [--force]
Existing MP3s are reused, so the build works offline once audio/ is committed.
"""

import asyncio
import json
import sys
from pathlib import Path

import edge_tts
from mutagen.mp3 import MP3

ROOT = Path(__file__).parent
AUDIO = ROOT / "audio"


async def synth(text, out, voice, rate):
    """Call edge-tts, retrying a few times if the network is flaky."""
    last_error = None
    for attempt in range(3):
        try:
            await edge_tts.Communicate(text, voice, rate=rate).save(str(out))
            return
        except Exception as error:  # network / rate-limit errors
            last_error = error
            print(f"  attempt {attempt + 1} failed: {error}")
            await asyncio.sleep(2)
    raise last_error


async def main(force=False):
    cfg = json.loads((ROOT / "narration.json").read_text(encoding="utf-8"))
    AUDIO.mkdir(exist_ok=True)
    durations = {}
    for beat in cfg["beats"]:
        out = AUDIO / f"{beat['id']}.mp3"
        if force or not out.exists():
            print(f"synthesising {beat['id']} ...")
            await synth(beat["text"], out, cfg["voice"], cfg["rate"])
        durations[beat["id"]] = round(MP3(out).info.length, 3)
    (AUDIO / "durations.json").write_text(json.dumps(durations, indent=2))
    print(f"{len(durations)} beats, total narration: {sum(durations.values()):.1f}s")


if __name__ == "__main__":
    asyncio.run(main(force="--force" in sys.argv))
