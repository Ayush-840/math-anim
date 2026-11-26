# Eigenvectors: The Directions a Matrix Only Stretches

**M3 Internal Assessment — Animation Video**
**Concept:** eigenvalues and eigenvectors of a 2×2 matrix
**Student:** `<YOUR NAME>` — **ID:** `<STUDENT ID>`
**Course:** Linear Algebra and Calculus (M3)

**Learning objective:** by the end of this video, the viewer will be able to explain
why eigenvectors are the directions a matrix only stretches (never turns), and find
the eigenvalues and eigenvectors of a 2×2 matrix by hand.

The finished video is in the repository root:
`M3_AnimationVideo_Eigenvectors_<STUDENT ID>_Video.mp4` (1920×1080, 60 fps, H.264 + AAC,
about 5:30 long). The storyboard script is also available as `Storyboard.pdf`.

---

## Repo structure

```
.
├── M3_AnimationVideo_Eigenvectors_<STUDENT ID>_Video.mp4   final video
├── Storyboard.pdf                                          storyboard + script, as PDF
├── README.md
├── docs/
│   ├── PRD.md          what the project must do
│   ├── TRD.md          how it is built
│   └── STORYBOARD.md   the single source of truth for every visual and line of narration
└── _Code/
    ├── requirements.txt
    ├── smoke_test.py    checks that LaTeX and audio work on your machine
    ├── narration.json   29 narration beats, copied word-for-word from the storyboard
    ├── tts.py           narration.json -> audio/S#.#.mp3 + audio/durations.json
    ├── verify_math.py   checks every number that appears on screen
    ├── style.py         colours, font sizes, the matrix, student details
    ├── narrated.py      the audio-sync base class (`beat()`)
    ├── scenes.py        Scene0Title ... Scene7Credits
    ├── build.py         one-command build
    └── audio/           generated narration (committed, so the build works offline)
```

## How to build

Requirements: Python 3.10+, FFmpeg, a LaTeX installation (for Manim's `MathTex`),
and the Python packages in `_Code/requirements.txt`.

```bash
pip install -r _Code/requirements.txt
cd _Code
manim -pql smoke_test.py Smoke     # optional: confirms LaTeX + audio work
python build.py                    # verify math -> narration -> render -> join -> check
```

`build.py` runs `verify_math.py` first and stops if any number shown on screen is wrong.
It then reuses or generates the narration MP3s, renders all eight scenes at 1080p60,
adds a silent audio track to the two scenes that have no narration, joins the clips while
normalising loudness, and finally checks the output with `ffprobe` (1920×1080, audio track
present, duration ≤ 7:00). The finished MP4 is written to the repository root.

`Storyboard.pdf` is regenerated from `docs/STORYBOARD.md` with pandoc (or WeasyPrint).
If neither tool is installed the step is skipped with a message — the committed PDF is
still valid.

The narration needs the internet only once: `tts.py` caches every clip in `_Code/audio/`,
and `audio/durations.json` stores their exact lengths, so a later build works offline.

## How the audio sync works (for the viva)

Every `[S#.#]` tag in the storyboard is one **beat**: one MP3, one group of animations.
`tts.py` measures each clip's length with `mutagen` and writes it to `audio/durations.json`.
In `narrated.py`, `beat()` starts the clip with `add_sound`, plays the animations for that
beat, and then waits out whatever time is left of the clip. Animation time is capped to the
audio length, so a scene never cuts off a sentence and the next beat's animation cannot start
while the current sentence is still being spoken.

## Authorship and AI disclosure

- **Storyboard and narration script:** written by me, `<YOUR NAME>` (see `docs/STORYBOARD.md`
  and `Storyboard.pdf`). The wording, the numbers, the colour scheme and the beat structure
  are my own work and are the single source of truth for the whole video.
- **Animation code:** written with an AI coding agent, then reviewed and understood by me.
- **Voiceover:** AI-synthesised with `edge-tts` (Microsoft Edge neural text-to-speech), voice `en-US-AndrewNeural`.
- **Music:** none.

## References

- Gilbert Strang, *Introduction to Linear Algebra*.
- 3Blue1Brown, *Essence of Linear Algebra* — conceptual reference only; all animations here are original.
