# TRD — M3 Animation Video: Eigenvalues and Eigenvectors

Instructions for the coding agent. Read `docs/PRD.md` and `docs/STORYBOARD.md` first. STORYBOARD.md is the content source of truth: copy narration word-for-word and reproduce every visual described there. Build in the order of §10.

## 1. Stack
| Component | Choice |
|---|---|
| Language | Python 3.10+ |
| Animation | Manim Community Edition (`manim`, latest 0.18+/0.19) |
| Voiceover | `edge-tts` (Python API) |
| Audio duration | `mutagen` (MP3 length) |
| Math check | `numpy`, `sympy` |
| Video assembly | FFmpeg (system install) |
| LaTeX | MiKTeX (Windows) / TeX Live (Linux) / MacTeX (macOS) |
| Storyboard PDF | `pandoc` (preferred) or `markdown` + `weasyprint` fallback |

`_Code/requirements.txt`:
```
manim
edge-tts
mutagen
numpy
sympy
```

## 2. Environment smoke test (do this first)
```bash
pip install -r _Code/requirements.txt
ffmpeg -version
latex --version
manim -pql _Code/smoke_test.py Smoke
```
`smoke_test.py` renders `MathTex(r"A\vec{v}=\lambda\vec{v}")` and plays one `add_sound` clip. If LaTeX or sound fails, stop and fix the environment before writing scenes.

## 3. File layout
```
_Code/
├── requirements.txt
├── smoke_test.py
├── narration.json       # beats, copied verbatim from STORYBOARD.md
├── tts.py               # narration.json -> audio/*.mp3 + audio/durations.json
├── verify_math.py       # asserts every on-screen number
├── style.py             # colours, font sizes, the matrix A, shared constants
├── narrated.py          # NarratedScene base class (audio sync helper)
├── scenes.py            # Scene0Title ... Scene7Credits
├── build.py             # one-command pipeline
└── audio/               # generated (commit it, so build works offline)
```

## 4. Narration data and TTS

### 4.1 `narration.json`
```json
{
  "voice": "en-US-AndrewNeural",
  "rate": "-5%",
  "beats": [
    {"id": "S1.1", "text": "Take any arrow on this grid, and hit it with a matrix. Watch what happens."},
    {"id": "S1.2", "text": "..."}
  ]
}
```
- One entry per `[S#.#]` tag in STORYBOARD.md, in order, text copied exactly (without the italic stage directions).
- Voice alternatives if the student prefers: `en-IN-PrabhatNeural`, `en-IN-NeerjaNeural`, `en-US-AriaNeural`. List all with `edge-tts --list-voices`.

### 4.2 `tts.py`
```python
import asyncio, json
from pathlib import Path
import edge_tts
from mutagen.mp3 import MP3

ROOT = Path(__file__).parent
AUDIO = ROOT / "audio"

async def synth(text, out, voice, rate):
    await edge_tts.Communicate(text, voice, rate=rate).save(str(out))

async def main(force=False):
    cfg = json.loads((ROOT / "narration.json").read_text(encoding="utf-8"))
    AUDIO.mkdir(exist_ok=True)
    durations = {}
    for beat in cfg["beats"]:
        out = AUDIO / f"{beat['id']}.mp3"
        if force or not out.exists():          # cache: don't re-call the API
            await synth(beat["text"], out, cfg["voice"], cfg["rate"])
        durations[beat["id"]] = round(MP3(out).info.length, 3)
    (AUDIO / "durations.json").write_text(json.dumps(durations, indent=2))
    print(f"total narration: {sum(durations.values()):.1f}s")

if __name__ == "__main__":
    import sys
    asyncio.run(main(force="--force" in sys.argv))
```
Requires internet. Add a retry (3 attempts, 2 s backoff) around `synth`.

## 5. Audio sync — `narrated.py`
All storyboard scenes inherit from this. Animation timing is driven by audio length, so narration is never cut off.

```python
import json
from pathlib import Path
from manim import Scene, LinearTransformationScene

AUDIO = Path(__file__).parent / "audio"
DUR = json.loads((AUDIO / "durations.json").read_text())
GAP = 0.35  # silence between beats

class NarrationMixin:
    def beat(self, beat_id, *steps):
        """
        Play one narration beat.
        steps: each item is (list_of_animations, run_time) played in sequence.
        Total animation time is capped to the audio length; the rest is a wait.
        """
        d = DUR[beat_id]
        self.add_sound(str(AUDIO / f"{beat_id}.mp3"))
        used = 0.0
        for anims, rt in steps:
            rt = min(rt, max(d - used, 0.1))
            self.play(*anims, run_time=rt)
            used += rt
        if d > used:
            self.wait(d - used)
        self.wait(GAP)

class NarratedScene(NarrationMixin, Scene): pass
class NarratedLTScene(NarrationMixin, LinearTransformationScene): pass
```
Usage:
```python
self.beat("S3.4",
    ([GrowArrow(green)], 1.0),
    ([ApplyMatrix(A, ...)], 2.5))
```
Rule: animations for a beat must fit inside that beat's audio duration.

## 6. Style — `style.py`
```python
from manim import BLUE, YELLOW, GREEN, RED, WHITE
A = [[2, 1], [1, 2]]
C_GRID, C_TEST, C_EIG3, C_EIG1, C_TEXT = BLUE, YELLOW, GREEN, RED, WHITE
FS_TITLE, FS_BODY, FS_SMALL = 48, 36, 30   # never below 30
STUDENT_NAME = "<YOUR NAME>"
STUDENT_ID = "<STUDENT ID>"
TITLE = "Eigenvectors: The Directions a Matrix Only Stretches"
```
- Background: Manim default dark background.
- Equations with `MathTex`; matrices with `Matrix` or `MathTex(r"\begin{bmatrix}2&1\\1&2\end{bmatrix}")`.
- Use `set_color_by_tex` / `tex_to_color_map` so λ = 3 terms are green and λ = 1 terms are red.
- Animate one step at a time: `Write`, `TransformMatchingTex`, `Indicate`, `Create`.

## 7. Scenes — `scenes.py`
One Manim class per storyboard scene. Each scene starts and ends on a clean screen (`FadeOut` everything at the end) so the concatenated video has clean cuts.

| Class | Base | Beats | Implementation notes |
|---|---|---|---|
| `Scene0Title` | `Scene` | none | Title, "Concept: Eigenvalues and Eigenvectors", "M3 — Linear Algebra and Calculus", name & ID. Hold 5 s. |
| `Scene1Hook` | `NarratedLTScene` | S1.1–S1.4 | ~10 arrows (include (1,1) and (1,−1) scaled, e.g. (1.2,1.2), (1,−1)). For each, a faint dashed line through origin along its original direction (NOT transformable). `apply_matrix(A)`. Then `Indicate` the two eigen-arrows. Question `Text` at top. |
| `Scene2Concept` | `NarratedScene` | S2.1–S2.5 | Definition via `MathTex`. Mini demo: on a number line through origin, arrow v and Av for λ = 3, 1, −1. Objective as `Paragraph`/`Text`, ≤ 2 lines. |
| `Scene3Intuition` | `NarratedLTScene` | S3.1–S3.6 | Show matrix A top-left (`add_background_mobject` / fixed). î, ĵ via `show_basis_vectors=True`. For S3.3–S3.5: add the vector as transformable, `apply_matrix(A)`, then reset (`apply_inverse(A)` or rebuild scene state). Label landing coords. S3.6: draw full green and red lines `Line(-7*d, 7*d)`. |
| `Scene4Worked` | `NarratedScene` | S4.1–S4.7 | Left column: derivation, each line `TransformMatchingTex` from previous. Right column: A − λI matrix. Box eigenvalues with `SurroundingRectangle` in green/red. Row-reduction sub-steps for each λ. S4.7: two check lines with green/red ✓ (`MathTex(r"\checkmark")`). Keep at most ~5 lines visible; fade old lines up. |
| `Scene5Interpret` | `NarratedLTScene` | S5.1–S5.4 | Green/red eigen-lines. S5.2: yellow (1,0) = ½(1,1) + ½(1,−1); show components as green/red arrows, scale green by 3, red by 1, show resultant (2,1). S5.3: `Circle(radius=1)` as transformable mobject, `apply_matrix(A)` → ellipse; label semi-axes 3 and 1. S5.4: unit square → parallelogram, `MathTex(r"\det A = 3 = 3\times 1")`, `RightAngle` between eigen-lines. |
| `Scene6Summary` | `NarratedScene` | S6.1–S6.3 | Three numbered takeaways (text from STORYBOARD.md), revealed one per beat. |
| `Scene7Credits` | `Scene` | none | Closing frame: references, tools, AI disclosure, music "none", name & ID — exact text from STORYBOARD.md "Credits". Hold 8 s. Font ≥ 30. |

LinearTransformationScene notes:
- Default frame covers x ∈ [−7, 7], y ∈ [−4, 4]; (3,3) and the ellipse fit. Do not change the coordinate scale.
- Vectors meant to move must go through `add_vector` / `add_transformable_mobject`; labels that should stay put go through `add_foreground_mobject` or are added after.
- Faint guide lines in Scene 1 must NOT transform (they show the "original line").

## 8. Math verification — `verify_math.py`
Exit code non-zero on any failure.
```python
import numpy as np, sympy as sp
A = np.array([[2, 1], [1, 2]])
lam = sp.symbols("lambda")
M = sp.Matrix(A)
assert sp.expand((M - lam*sp.eye(2)).det()) == lam**2 - 4*lam + 3
assert sp.factor(lam**2 - 4*lam + 3) == (lam - 3)*(lam - 1)
assert set(np.round(np.linalg.eigvals(A), 9)) == {1.0, 3.0}
assert (A @ [1, 1] == [3, 3]).all()
assert (A @ [1, -1] == [1, -1]).all()
assert (A @ [1, 0] == [2, 1]).all()               # not an eigenvector
assert np.cross([1, 0], A @ [1, 0]) != 0
assert round(np.linalg.det(A)) == 3 and np.trace(A) == 4
assert np.dot([1, 1], [1, -1]) == 0
assert ((A - 3*np.eye(2)) == [[-1, 1], [1, -1]]).all()
assert ((A - np.eye(2)) == [[1, 1], [1, 1]]).all()
# ellipse: image of unit circle has max radius 3, min radius 1
t = np.linspace(0, 2*np.pi, 10001)
r = np.linalg.norm(A @ np.vstack([np.cos(t), np.sin(t)]), axis=0)
assert abs(r.max() - 3) < 1e-6 and abs(r.min() - 1) < 1e-6
# decomposition used in Scene 5
assert np.allclose(0.5*np.array([1, 1]) + 0.5*np.array([1, -1]), [1, 0])
print("All math checks passed.")
```

## 9. Build pipeline — `build.py`
Run from `_Code/`. Steps:
1. `python verify_math.py` → abort on failure.
2. `python tts.py` → audio + durations.
3. Render each scene at 1080p60:
   `manim -qh --disable_caching scenes.py Scene0Title Scene1Hook Scene2Concept Scene3Intuition Scene4Worked Scene5Interpret Scene6Summary Scene7Credits`
4. Collect MP4s from `media/videos/scenes/1080p60/` in scene order; write `concat.txt`.
5. Concatenate and normalise (re-encode for safe joins; silent scenes get a silent audio track via `-af apad` handling — simplest: in Scene0/Scene7 add a short silent MP3 with `add_sound` so every clip has audio):
   ```
   ffmpeg -y -f concat -safe 0 -i concat.txt \
     -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -r 60 \
     -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:a aac -b:a 192k \
     ../M3_AnimationVideo_Eigenvectors_<StudentID>_Video.mp4
   ```
6. `ffprobe` the output: assert width 1920, height 1080, audio stream present, duration ≤ 420 s. Print final duration.
7. Generate `../Storyboard.pdf` from `../docs/STORYBOARD.md`:
   `pandoc ../docs/STORYBOARD.md -o ../Storyboard.pdf --pdf-engine=xelatex -V geometry:margin=2cm`
   (fallback: weasyprint). Pandoc needs fonts that render "λ", "î", "✓" — use xelatex with `-V mainfont="DejaVu Sans"`.

Use `subprocess.run(..., check=True)`. Read the student ID from `style.STUDENT_ID` for the output filename.

## 10. Build order for the agent
1. Repo skeleton + requirements + smoke test (§2). Confirm renders.
2. `verify_math.py` (§8) — must pass.
3. `narration.json` from STORYBOARD.md, then `tts.py`; print total narration time (expect ~5 min).
4. `style.py`, `narrated.py`.
5. Scenes one at a time, previewing each at low quality (`manim -pql scenes.py SceneN...`) before moving on. Order: 0, 3, 4, 5, 1, 2, 6, 7 (hardest visuals first).
6. `build.py` full 1080p render.
7. README.md (§11), Storyboard.pdf, commit, push, set repo Public.

## 11. README.md contents
- Title, concept, student name & ID, learning objective.
- Link/embed note for the MP4 in the repo root.
- Repo structure.
- How to build (install, `python build.py`).
- How the audio sync works (2–3 sentences, for the viva).
- **AI disclosure:** storyboard & narration drafted with Claude (Anthropic); code written with an AI coding agent and reviewed/understood by the student; voiceover synthesized with edge-tts (Microsoft neural TTS). No background music.
- References: Strang, *Introduction to Linear Algebra*; 3Blue1Brown, *Essence of Linear Algebra* (conceptual reference only).

## 12. Code rules
- Plain, flat Python; no clever metaprogramming. A comment above each animation block saying which beat and what it shows.
- No hard-coded absolute paths; use `Path(__file__).parent`.
- Don't change narration text, matrix, colours or numbers. If something in the storyboard is impossible, stop and report instead of improvising.
- Commit `audio/` so the video can be rebuilt without internet. Add `media/` to `.gitignore` (final MP4 is committed at root, not in `media/`).
