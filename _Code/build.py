"""
build.py -- one command that builds the whole video.

Run from _Code/:  python build.py
or from the repo root:  python _Code/build.py

Steps: verify the math -> make narration audio -> render every scene at
1080p60 -> join the clips (normalising loudness) -> check the result with
ffprobe -> refresh Storyboard.pdf.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from style import STUDENT_ID

ROOT = Path(__file__).parent          # _Code/
REPO = ROOT.parent                    # repository root
AUDIO = ROOT / "audio"
MEDIA = ROOT / "media" / "videos" / "scenes" / "1080p60"

SCENES = [
    "Scene0Title",
    "Scene1Hook",
    "Scene2Concept",
    "Scene3Intuition",
    "Scene4Worked",
    "Scene5Interpret",
    "Scene6Summary",
    "Scene7Credits",
]

MAX_SECONDS = 420  # hard limit from the PRD (7:00)


def run(command, cwd=ROOT):
    print("+", " ".join(str(part) for part in command), flush=True)
    subprocess.run(command, cwd=cwd, check=True)


def safe_id():
    """Make a filename-safe version of the student ID."""
    cleaned = "".join(ch if ch.isalnum() else "_" for ch in STUDENT_ID)
    return cleaned.strip("_") or "StudentID"


def has_audio(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
         "stream=codec_type", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    )
    return "audio" in result.stdout


def add_silent_audio(source, target):
    """Give a silent scene an empty audio track so the clips can be joined."""
    run([
        "ffmpeg", "-y", "-v", "error", "-i", str(source),
        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(target),
    ])


def render_scenes():
    run([sys.executable, "-m", "manim", "-qh", "scenes.py", *SCENES])


def join_clips():
    """Give every clip an audio track, then concatenate and normalise."""
    prepared = []
    for name in SCENES:
        clip = MEDIA / f"{name}.mp4"
        if not clip.exists():
            raise SystemExit(f"Missing rendered clip: {clip}")
        if has_audio(clip):
            prepared.append(clip)
        else:
            fixed = MEDIA / f"{name}_with_audio.mp4"
            add_silent_audio(clip, fixed)
            prepared.append(fixed)

    concat_file = MEDIA / "concat.txt"
    concat_file.write_text(
        "".join(f"file '{clip.name}'\n" for clip in prepared), encoding="utf-8"
    )

    output = REPO / f"M3_AnimationVideo_Eigenvectors_{safe_id()}_Video.mp4"
    run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", str(concat_file),
        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
        "-pix_fmt", "yuv420p", "-r", "60",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        str(output),
    ])
    return output


def check_output(video):
    """Confirm 1920x1080, an audio track, and a duration within the limit."""
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format",
         "-of", "json", str(video)],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(probe.stdout)
    width = height = 0
    kinds = []
    for stream in info["streams"]:
        kinds.append(stream["codec_type"])
        if stream["codec_type"] == "video":
            width, height = stream["width"], stream["height"]
    duration = float(info["format"]["duration"])

    print(f"\nDuration: {duration:.1f}s ({int(duration) // 60}:{int(duration) % 60:02d})")
    print(f"Video:    {width}x{height}, streams: {kinds}")

    problems = []
    if (width, height) != (1920, 1080):
        problems.append(f"resolution is {width}x{height}, expected 1920x1080")
    if "audio" not in kinds:
        problems.append("no audio stream")
    if duration > MAX_SECONDS:
        problems.append(f"duration {duration:.1f}s exceeds {MAX_SECONDS}s")
    if problems:
        raise SystemExit("Output check failed: " + "; ".join(problems))
    print("Output check passed.")


def fix_tables(text):
    """Markdown needs a blank line before a table; the storyboard omits one."""
    lines = text.splitlines()
    fixed = []
    for line in lines:
        if (
            line.startswith("|")
            and fixed
            and fixed[-1].strip()
            and not fixed[-1].startswith("|")
        ):
            fixed.append("")
        fixed.append(line)
    return "\n".join(fixed)


def make_storyboard_pdf():
    """Render docs/STORYBOARD.md to Storyboard.pdf (pandoc, else weasyprint)."""
    source = REPO / "docs" / "STORYBOARD.md"
    target = REPO / "Storyboard.pdf"

    if shutil.which("pandoc"):
        try:
            run([
                "pandoc", str(source), "-o", str(target),
                "--pdf-engine=xelatex", "-V", "geometry:margin=2cm",
                "-V", 'mainfont=DejaVu Sans',
            ])
            print(f"Wrote {target.name} with pandoc.")
            return True
        except subprocess.CalledProcessError:
            print("pandoc/xelatex failed; trying weasyprint instead.")

    try:
        import markdown
        from weasyprint import HTML
    except (ImportError, OSError):
        # On macOS, Homebrew libraries live outside the default search path.
        os.environ.setdefault("DYLD_FALLBACK_LIBRARY_PATH", "/opt/homebrew/lib")
        try:
            import markdown
            from weasyprint import HTML
        except Exception:
            print(
                "Could not regenerate Storyboard.pdf: install pandoc, or "
                "`pip install markdown weasyprint`. The committed PDF is still valid."
            )
            return False

    body = markdown.markdown(
        fix_tables(source.read_text(encoding="utf-8")),
        extensions=["tables", "sane_lists"],
    )
    # Lucida Grande is a fallback for the î / ĵ glyphs, which Helvetica lacks.
    css = """
    @page { size: A4; margin: 18mm; }
    body { font-family: "Helvetica Neue", Helvetica, Arial, "Lucida Grande", sans-serif;
           font-size: 10.5pt; line-height: 1.45; color: #111; }
    h1 { font-size: 19pt; margin: 0 0 10pt 0; }
    h2 { font-size: 14pt; margin: 16pt 0 6pt 0; border-bottom: 1px solid #ccc; }
    h3 { font-size: 12pt; margin: 12pt 0 4pt 0; }
    table { border-collapse: collapse; width: 100%; margin: 8pt 0; font-size: 9pt; }
    th, td { border: 1px solid #bbb; padding: 3pt 5pt; vertical-align: top; }
    code { font-family: Menlo, monospace; font-size: 9pt; }
    blockquote { margin: 8pt 0; padding: 4pt 10pt; border-left: 3px solid #888;
                 background: #f5f5f5; }
    """
    html = (
        "<html><head><meta charset='utf-8'><style>"
        + css
        + "</style></head><body>"
        + body
        + "</body></html>"
    )
    HTML(string=html).write_pdf(str(target))
    print(f"Wrote {target.name} with weasyprint.")
    return True


def main():
    print("Step 1/5: verifying the math")
    run([sys.executable, "verify_math.py"])

    print("\nStep 2/5: generating narration audio")
    run([sys.executable, "tts.py"])

    print("\nStep 3/5: rendering scenes at 1080p60")
    render_scenes()

    print("\nStep 4/5: joining clips")
    video = join_clips()

    print("\nStep 5/5: checking the output and the storyboard PDF")
    check_output(video)
    make_storyboard_pdf()

    print(f"\nDone: {video}")


if __name__ == "__main__":
    main()
