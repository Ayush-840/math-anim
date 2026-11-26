"""
narrated.py -- audio-driven timing.

Each narration beat has one MP3 whose length is known (audio/durations.json).
`beat()` starts the clip, plays the animations for that beat, and then waits
out whatever is left of the clip, so the narration is never cut off and the
next beat's animation cannot start while this clip is still speaking.
"""

import json
from pathlib import Path

import numpy as np
from manim import (
    ApplyPointwiseFunction,
    FadeOut,
    LinearTransformationScene,
    Scene,
    Transform,
    VGroup,
    Vector,
)

AUDIO = Path(__file__).parent / "audio"

# Durations are measured once by tts.py, so the build does not need the network.
DUR = json.loads((AUDIO / "durations.json").read_text(encoding="utf-8"))

GAP = 0.35  # short silence between beats


class NarrationMixin:
    def beat(self, beat_id, *steps, gap=GAP):
        """
        Play one narration beat.

        steps: (animations, run_time) pairs, played in order. An item may also
        be (callable, run_time); the callable receives the allowed time for its
        own animation and is used in the LinearTransformationScene, where
        apply_matrix() plays itself. Total animation time is capped to the
        audio length; whatever remains is a wait.
        """
        duration = DUR[beat_id]
        self.add_sound(str(AUDIO / f"{beat_id}.mp3"))
        used = 0.0
        for animations, run_time in steps:
            run_time = float(min(run_time, max(duration - used, 0.1)))
            if callable(animations):
                animations(run_time)
            else:
                self.play(*animations, run_time=run_time)
            used += run_time
        if duration > used:
            self.wait(duration - used)
        self.wait(gap)

    def clear_scene(self, run_time=0.8):
        """Fade everything out so the next scene starts on a clean screen."""
        self.play(*[FadeOut(mob) for mob in list(self.mobjects)], run_time=run_time)

    def rest_of_beat(self, beat_id, used):
        """Wait out the rest of a beat whose animations were timed by hand."""
        remaining = DUR[beat_id] - used
        if remaining > 0:
            self.wait(remaining)
        self.wait(GAP)


class NarratedScene(NarrationMixin, Scene):
    pass


class NarratedLTScene(NarrationMixin, LinearTransformationScene):
    def apply_linear(self, matrix, run_time=3.0):
        """
        Apply a matrix to the grid and every vector on it.

        This is the same idea as LinearTransformationScene.apply_matrix, but it
        skips empty helper animations, which makes it safe to call repeatedly
        (the built-in method fails on a second call in Manim 0.22).
        """
        function = self.get_matrix_transformation(matrix)
        animations = [
            ApplyPointwiseFunction(function, mob)
            for mob in self.transformable_mobjects
        ]
        if self.moving_vectors:
            targets = VGroup(*[
                Vector(
                    function(vector.get_end()),
                    color=vector.get_color(),
                    stroke_width=vector.get_stroke_width(),
                )
                for vector in self.moving_vectors
            ])
            animations.append(Transform(VGroup(*self.moving_vectors), targets, path_arc=0))
        self.play(*animations, run_time=run_time)

    def apply_linear_inverse(self, matrix, run_time=1.0):
        """Undo apply_linear: put the grid and vectors back where they started."""
        self.apply_linear(np.linalg.inv(np.array(matrix)), run_time=run_time)
