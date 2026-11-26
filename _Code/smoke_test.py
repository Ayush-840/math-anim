"""
smoke_test.py -- checks that LaTeX (MathTex) and audio playback work.

Run: manim -ql _Code/smoke_test.py Smoke
"""

from pathlib import Path

from manim import MathTex, Scene, Text, Write

AUDIO = Path(__file__).parent / "audio"


class Smoke(Scene):
    def construct(self):
        eq = MathTex(r"A\vec{v}=\lambda\vec{v}")
        self.add_sound(str(AUDIO / "S2.2.mp3"))
        self.play(Write(eq))
        self.play(Write(Text("smoke test ok", font_size=36).next_to(eq, 2)))
        self.wait(1)
