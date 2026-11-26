"""
scenes.py -- one Manim class per storyboard scene.

Scenes 0 and 7 have no narration. Every other scene inherits from
NarratedScene / NarratedLTScene and plays one `beat()` per [S#.#] tag in
docs/STORYBOARD.md, so the narration drives the animation timing.
"""

import numpy as np
from manim import (
    BLACK,
    BOLD,
    DL,
    DOWN,
    DR,
    LEFT,
    ORIGIN,
    RIGHT,
    UL,
    UP,
    ApplyMatrix,
    Arrow,
    Circle,
    Create,
    DashedLine,
    FadeIn,
    FadeOut,
    GrowArrow,
    Indicate,
    LaggedStart,
    Line,
    MathTex,
    Matrix,
    RightAngle,
    Scene,
    SurroundingRectangle,
    Text,
    Transform,
    VGroup,
    Vector,
    Write,
)

from narrated import NarratedLTScene, NarratedScene
from style import (
    A,
    C_EIG1,
    C_EIG3,
    C_GRID,
    C_TEST,
    C_TEXT,
    CONCEPT,
    COURSE,
    EIG1_DIR,
    EIG3_DIR,
    FS_BODY,
    FS_SMALL,
    FS_TITLE,
    STUDENT_ID,
    STUDENT_NAME,
)

# Grid styling for the LinearTransformationScene-based scenes.
PLANE_BG = {
    "background_line_style": {
        "stroke_color": C_GRID,
        "stroke_width": 1.2,
        "stroke_opacity": 0.30,
    }
}
PLANE_FG = {
    "background_line_style": {
        "stroke_color": C_GRID,
        "stroke_width": 1.8,
        "stroke_opacity": 0.65,
    }
}


class Scene0Title(Scene):
    """Opening frame: title, concept, course, student name and ID."""

    def construct(self):
        title_1 = Text("Eigenvectors:", font_size=FS_TITLE, weight=BOLD)
        title_2 = Text("The Directions a Matrix Only Stretches", font_size=FS_TITLE)
        title_2.next_to(title_1, DOWN, buff=0.2)
        header = VGroup(title_1, title_2).move_to(UP * 2.2)

        concept = Text(CONCEPT, font_size=40).next_to(header, DOWN, buff=0.9)
        course = Text(COURSE, font_size=34).next_to(concept, DOWN, buff=0.3)
        rule = Line(LEFT * 4, RIGHT * 4, stroke_width=2, color=C_GRID)
        rule.next_to(course, DOWN, buff=0.45)
        student = Text(
            f"{STUDENT_NAME}   |   {STUDENT_ID}", font_size=34
        ).next_to(rule, DOWN, buff=0.45)

        self.play(FadeIn(header, shift=UP * 0.3), run_time=1.5)
        self.play(Write(concept), run_time=1.2)
        self.play(FadeIn(course), FadeIn(rule), FadeIn(student), run_time=1.0)
        self.wait(3.2)          # hold ~5 s of title card
        self.play(FadeOut(VGroup(header, concept, course, rule, student)), run_time=0.8)


class Scene1Hook(NarratedLTScene):
    """Scene 1: many arrows, most get knocked off their own line."""

    def __init__(self, **kwargs):
        kwargs.setdefault("show_basis_vectors", False)
        kwargs.setdefault("include_background_plane", False)
        kwargs.setdefault("background_plane_kwargs", PLANE_BG)
        kwargs.setdefault("foreground_plane_kwargs", PLANE_FG)
        super().__init__(**kwargs)

    def construct(self):
        # (coordinates, colour, opacity): 8 ordinary arrows plus the test and eigen arrows.
        specs = [
            ((2, 1), C_TEXT, 0.55), ((1, 2), C_TEXT, 0.55),
            ((-1, 1.5), C_TEXT, 0.55), ((2, -1), C_TEXT, 0.55),
            ((-2, -1), C_TEXT, 0.55), ((-1.5, 0.5), C_TEXT, 0.55),
            ((0.5, -1.5), C_TEXT, 0.55),
            ((1, 0), C_TEST, 1.0),                       # yellow test vector
            ((1, 1), C_EIG3, 1.0), ((1.2, 1.2), C_EIG3, 0.85),
            ((1, -1), C_EIG1, 1.0),                      # red eigenvector
        ]

        # Faint guide lines show where each arrow started. They are added with a
        # plain self.add(), so the linear transformation never moves them.
        guides = []
        for coords, colour, _ in specs:
            d = np.array([coords[0], coords[1], 0.0])
            d = d / np.linalg.norm(d)
            guide = DashedLine(
                -9 * d, 9 * d, dash_length=0.15, color=colour,
                stroke_width=1.2, stroke_opacity=0.18,
            )
            self.add(guide)
            guides.append(guide)

        arrows = [
            self.add_vector(
                np.array([coords[0], coords[1], 0.0]),
                color=colour, stroke_width=5, stroke_opacity=opacity,
            )
            for coords, colour, opacity in specs
        ]

        # [S1.1] arrows appear on the grid, with their original lines.
        self.beat(
            "S1.1",
            (lambda rt: self.play(
                LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.06),
                *[Create(g) for g in guides],
                run_time=rt,
            ), 3.0),
        )

        # [S1.2] A is applied: most arrows turn off their guide lines.
        self.beat("S1.2", (lambda rt: self.apply_linear(A, run_time=rt), 6.0))

        # [S1.3] the eigen-arrows glow: they only got longer or shorter.
        eigen_arrows = arrows[8:11]
        self.beat(
            "S1.3",
            (lambda rt: self.play(
                *[
                    Indicate(a, color=a.get_color(), scale_factor=1.4)
                    for a in eigen_arrows
                ],
                run_time=rt,
            ), 4.0),
        )

        # [S1.4] the question, then the name for these special arrows.
        question = Text("Which arrows don't turn?", font_size=FS_TITLE)
        question.to_corner(UL, buff=0.4)
        question.add_background_rectangle(color=BLACK, opacity=0.65, buff=0.15)
        green_tip = arrows[8].get_end()
        red_tip = arrows[10].get_end()
        name_green = Text("eigenvector", font_size=FS_SMALL, color=C_EIG3)
        name_green.next_to(green_tip, RIGHT, buff=0.15)
        name_red = Text("eigenvector", font_size=FS_SMALL, color=C_EIG1)
        name_red.next_to(red_tip, RIGHT, buff=0.15)
        self.beat(
            "S1.4",
            (lambda rt: self.play(Write(question), run_time=rt), 1.5),
            (lambda rt: self.play(FadeIn(name_green), FadeIn(name_red), run_time=rt), 1.5),
        )

        self.wait(1.0)
        self.clear_scene()


class Scene2Concept(NarratedScene):
    """Scene 2: the definition of an eigenvector and three scaling examples."""

    def construct(self):
        # Definition block (left).
        d1 = MathTex(r"A\ \text{is an } n\times n\ \text{matrix}", font_size=FS_BODY)
        d1.move_to([-4.2, 3.05, 0])
        d2 = MathTex(r"\vec{v}\neq\mathbf{0}", font_size=44)
        d2.move_to([-5.35, 2.0, 0])
        d3 = MathTex(r"A\vec{v}=\lambda\vec{v}", font_size=FS_TITLE)
        d3.move_to([-4.5, 0.95, 0])

        # [S2.1] write the definition, ending on A v = lambda v.
        self.beat(
            "S2.1",
            (lambda rt: self.play(Write(d1), run_time=rt), 2.0),
            (lambda rt: self.play(Write(d2), run_time=rt), 1.5),
            (lambda rt: self.play(Write(d3), run_time=rt), 2.5),
        )

        # [S2.2] v and A v on one line: lambda is the scaling factor.
        origin = np.array([1.4, 2.2, 0.0])
        axis = Line([0.8, 2.2, 0], [6.9, 2.2, 0], color=C_TEXT, stroke_width=1.5)
        v_arrow = Arrow(origin, origin + [1.3, 0, 0], buff=0, color=C_TEXT, stroke_width=5)
        av_arrow = Arrow(origin, origin + [3.9, 0, 0], buff=0, color=C_TEXT, stroke_width=5)
        v_label = MathTex("v", font_size=FS_BODY).next_to(v_arrow.get_end(), UP, buff=0.1)
        av_label = MathTex(r"A\vec{v}", font_size=FS_BODY).next_to(
            av_arrow.get_end(), UP, buff=0.1
        )
        lambda_label = MathTex(r"\lambda", font_size=FS_BODY, color=C_TEST)
        lambda_label.move_to([4.2, 2.85, 0])
        eigen_label = Text("eigenvalue = scaling factor", font_size=FS_SMALL)
        eigen_label.move_to([3.6, 1.4, 0])
        self.beat(
            "S2.2",
            (lambda rt: self.play(Create(axis), GrowArrow(v_arrow), FadeIn(v_label), run_time=rt), 2.0),
            (lambda rt: self.play(GrowArrow(av_arrow), FadeIn(av_label), FadeIn(lambda_label), run_time=rt), 2.0),
            (lambda rt: self.play(Write(eigen_label), run_time=rt), 1.5),
        )

        # [S2.3] three mini examples: lambda = 3 (stretch), 1 (same), -1 (flip).
        row_y = -1.6
        examples = VGroup()
        for cx, lam, length, caption in [
            (-4.4, 3, 2.7, "stretch"),
            (0.0, 1, 0.9, "same"),
            (4.4, -1, -0.9, "flip"),
        ]:
            start = np.array([cx - 1.2, row_y, 0.0])
            mini_axis = Line(
                [cx - 2.0, row_y, 0], [cx + 2.0, row_y, 0],
                color=C_GRID, stroke_width=1.5, stroke_opacity=0.6,
            )
            original = DashedLine(
                start, start + [0.9, 0, 0], dash_length=0.1,
                color=C_TEXT, stroke_opacity=0.5, stroke_width=2,
            )
            scaled = Arrow(start, start + [length, 0, 0], buff=0, color=C_TEXT, stroke_width=5)
            lam_label = MathTex(rf"\lambda={lam}", font_size=FS_BODY)
            lam_label.next_to(mini_axis, DOWN, buff=0.28)
            cap = Text(caption, font_size=FS_SMALL)
            cap.next_to(mini_axis, UP, buff=0.22)
            examples.add(VGroup(mini_axis, original, scaled, lam_label, cap))

        self.beat(
            "S2.3",
            (lambda rt: self.play(Create(examples[0][0]), run_time=rt), 0.7),
            (lambda rt: self.play(FadeIn(examples[0][1]), run_time=rt), 0.5),
            (lambda rt: self.play(GrowArrow(examples[0][2]), FadeIn(examples[0][3]), FadeIn(examples[0][4]), run_time=rt), 1.3),
            (lambda rt: self.play(GrowArrow(examples[1][2]), FadeIn(examples[1][3]), FadeIn(examples[1][4]), Create(examples[1][0]), FadeIn(examples[1][1]), run_time=rt), 1.3),
            (lambda rt: self.play(GrowArrow(examples[2][2]), FadeIn(examples[2][3]), FadeIn(examples[2][4]), Create(examples[2][0]), FadeIn(examples[2][1]), run_time=rt), 1.3),
        )

        # [S2.4] v must be nonzero: highlight v != 0 and show why.
        v_box = SurroundingRectangle(d2, color=C_TEST, buff=0.16)
        why = MathTex(r"A\mathbf{0}=\lambda\mathbf{0}\ \forall\lambda", font_size=FS_SMALL)
        why.move_to([2.6, 0.6, 0])
        self.beat(
            "S2.4",
            (lambda rt: self.play(Create(v_box), run_time=rt), 1.2),
            (lambda rt: self.play(Indicate(d2, color=C_TEST, scale_factor=1.2), Write(why), run_time=rt), 2.5),
        )

        # [S2.5] learning objective, with the mini examples cleared away.
        objective = VGroup(
            Text("By the end of this video, you'll be able to explain", font_size=FS_BODY),
            Text("why eigenvectors are the directions a matrix only stretches,", font_size=FS_BODY),
            Text("and find them for any 2 × 2 matrix.", font_size=FS_BODY),
        ).arrange(DOWN, buff=0.22)
        objective.move_to([0, -2.3, 0])
        self.beat(
            "S2.5",
            (lambda rt: self.play(
                FadeOut(examples), FadeOut(why), FadeOut(axis), FadeOut(v_arrow),
                FadeOut(av_arrow), FadeOut(v_label), FadeOut(av_label),
                FadeOut(lambda_label), FadeOut(eigen_label), FadeOut(v_box),
                run_time=rt,
            ), 1.5),
            (lambda rt: self.play(Write(objective), run_time=rt), 3.5),
        )
        self.wait(1.0)
        self.clear_scene()


class Scene3Intuition(NarratedLTScene):
    """Scene 3: the matrix, the basis vectors, and the two eigen-directions."""

    def __init__(self, **kwargs):
        kwargs.setdefault("show_basis_vectors", True)
        kwargs.setdefault("include_background_plane", False)
        kwargs.setdefault("i_hat_color", C_GRID)
        kwargs.setdefault("j_hat_color", C_GRID)
        kwargs.setdefault("background_plane_kwargs", PLANE_BG)
        kwargs.setdefault("foreground_plane_kwargs", PLANE_FG)
        super().__init__(**kwargs)

    def clear_transform(self, run_time=1.0):
        """Put the grid back where it started."""
        self.apply_linear_inverse(A, run_time=run_time)

    def drop_vector(self, vector, run_time=0.5):
        """Fade a vector out and stop transforming it."""
        self.play(FadeOut(vector), run_time=run_time)
        if vector in self.moving_vectors:
            self.moving_vectors.remove(vector)
        self.remove(vector)

    def construct(self):
        # The matrix, fixed in the top-left corner (never transformed).
        mat = Matrix(A, h_buff=1.1, v_buff=0.9).scale(0.72)
        mat_label = MathTex("A=", font_size=44)
        matrix_group = VGroup(mat_label, mat).arrange(RIGHT, buff=0.18)
        matrix_group.to_corner(UL, buff=0.4)
        matrix_group.add_background_rectangle(color=BLACK, opacity=0.75, buff=0.18)

        # [S3.1] matrix appears, columns highlighted.
        boxes = VGroup(*[
            SurroundingRectangle(col, color=C_TEST, buff=0.1)
            for col in mat.get_columns()
        ])
        self.beat(
            "S3.1",
            (lambda rt: self.play(Write(matrix_group), run_time=rt), 2.0),
            (lambda rt: self.play(*[Create(b) for b in boxes], run_time=rt), 2.5),
        )
        self.add_foreground_mobject(matrix_group)

        # [S3.2] i-hat -> (2, 1), j-hat -> (1, 2).
        i_label = MathTex(r"\hat{\imath}", font_size=42, color=C_GRID)
        i_label.next_to(self.i_hat.get_end(), RIGHT, buff=0.12)
        j_label = MathTex(r"\hat{\jmath}", font_size=42, color=C_GRID)
        j_label.next_to(self.j_hat.get_end(), UP, buff=0.12)
        i_land = MathTex("(2,1)", font_size=FS_BODY).move_to([2.45, 0.75, 0])
        j_land = MathTex("(1,2)", font_size=FS_BODY).move_to([0.55, 2.35, 0])

        # Move the basis vectors with Transform (clean arrow heads), and slide
        # their labels along without distorting the letter shapes.
        matrix = np.array(A)
        i_target = Vector(np.append(matrix @ np.array([1, 0]), 0), color=C_GRID, stroke_width=6)
        j_target = Vector(np.append(matrix @ np.array([0, 1]), 0), color=C_GRID, stroke_width=6)
        i_home = Vector([1, 0, 0], color=C_GRID, stroke_width=6)
        j_home = Vector([0, 1, 0], color=C_GRID, stroke_width=6)
        self.beat(
            "S3.2",
            (lambda rt: self.play(FadeIn(i_label), FadeIn(j_label), run_time=rt), 0.8),
            (lambda rt: self.play(
                Transform(self.i_hat, i_target),
                Transform(self.j_hat, j_target),
                i_label.animate.next_to(i_target.get_end(), RIGHT, buff=0.12),
                j_label.animate.next_to(j_target.get_end(), UP, buff=0.12),
                run_time=rt,
            ), 3.0),
            (lambda rt: self.play(FadeIn(i_land), FadeIn(j_land), run_time=rt), 1.0),
        )
        # Put the basis vectors back so the next demo starts from a clean grid.
        self.play(
            Transform(self.i_hat, i_home),
            Transform(self.j_hat, j_home),
            i_label.animate.next_to(i_home.get_end(), RIGHT, buff=0.12),
            j_label.animate.next_to(j_home.get_end(), UP, buff=0.12),
            FadeOut(VGroup(i_land, j_land, boxes, i_label, j_label)),
            run_time=1.0,
        )

        # [S3.3] yellow (1, 0): lands on (2, 1), off its line -> not an eigenvector.
        yellow = self.add_vector([1, 0, 0], color=C_TEST, stroke_width=5)
        yellow_guide = DashedLine(
            [-6.6, 0, 0], [6.6, 0, 0], dash_length=0.18,
            color=C_TEST, stroke_width=1.4, stroke_opacity=0.3,
        )
        self.add(yellow_guide)
        yellow_land = MathTex("(2,1)", font_size=FS_BODY).move_to([2.5, 1.15, 0])
        not_eig = Text("not an eigenvector", font_size=FS_SMALL, color=C_TEST)
        not_eig.next_to(yellow_land, DOWN, buff=0.15)
        self.beat(
            "S3.3",
            (lambda rt: self.play(GrowArrow(yellow), Create(yellow_guide), run_time=rt), 1.5),
            (lambda rt: self.apply_linear(A, run_time=rt), 4.5),
            (lambda rt: self.play(FadeIn(yellow_land), FadeIn(not_eig), run_time=rt), 1.2),
        )
        self.play(FadeOut(yellow_land), FadeOut(not_eig), run_time=0.4)
        self.drop_vector(yellow)
        self.play(FadeOut(yellow_guide), run_time=0.3)
        self.clear_transform(0.9)

        # [S3.4] green (1, 1): lands on (3, 3) -> same line, three times longer.
        green = self.add_vector([1, 1, 0], color=C_EIG3, stroke_width=5)
        green_guide = DashedLine(
            -6.9 * np.array(EIG3_DIR), 6.9 * np.array(EIG3_DIR), dash_length=0.18,
            color=C_EIG3, stroke_width=1.4, stroke_opacity=0.3,
        )
        self.add(green_guide)
        green_land = MathTex("(3,3)", font_size=FS_BODY).move_to([3.3, 3.2, 0])
        self.beat(
            "S3.4",
            (lambda rt: self.play(GrowArrow(green), Create(green_guide), run_time=rt), 1.2),
            (lambda rt: self.apply_linear(A, run_time=rt), 3.0),
            (lambda rt: self.play(FadeIn(green_land), run_time=rt), 0.8),
        )
        self.play(FadeOut(green_land), run_time=0.3)
        self.drop_vector(green)
        self.play(FadeOut(green_guide), run_time=0.3)
        self.clear_transform(0.9)

        # [S3.5] red (1, -1): lands exactly on itself.
        red = self.add_vector([1, -1, 0], color=C_EIG1, stroke_width=5)
        red_guide = DashedLine(
            -7.2 * np.array(EIG1_DIR), 7.2 * np.array(EIG1_DIR), dash_length=0.18,
            color=C_EIG1, stroke_width=1.4, stroke_opacity=0.3,
        )
        self.add(red_guide)
        red_land = MathTex("(1,-1)", font_size=FS_BODY).move_to([2.1, -1.75, 0])
        self.beat(
            "S3.5",
            (lambda rt: self.play(GrowArrow(red), Create(red_guide), run_time=rt), 1.2),
            (lambda rt: self.apply_linear(A, run_time=rt), 2.6),
            (lambda rt: self.play(FadeIn(red_land), run_time=rt), 0.8),
        )
        self.play(FadeOut(red_land), run_time=0.3)
        self.drop_vector(red)
        self.play(FadeOut(red_guide), run_time=0.3)
        self.clear_transform(0.9)

        # [S3.6] the two full eigen-lines.
        green_line = Line(-9 * np.array(EIG3_DIR), 9 * np.array(EIG3_DIR),
                          color=C_EIG3, stroke_width=4)
        red_line = Line(-9 * np.array(EIG1_DIR), 9 * np.array(EIG1_DIR),
                        color=C_EIG1, stroke_width=4)
        green_tag = MathTex(r"\lambda=3", font_size=FS_BODY, color=C_EIG3)
        green_tag.move_to([4.1, 2.9, 0])
        red_tag = MathTex(r"\lambda=1", font_size=FS_BODY, color=C_EIG1)
        red_tag.move_to([4.1, -3.1, 0])
        self.beat(
            "S3.6",
            (lambda rt: self.play(Create(green_line), Create(red_line), run_time=rt), 2.5),
            (lambda rt: self.play(FadeIn(green_tag), FadeIn(red_tag), run_time=rt), 1.2),
        )
        self.wait(1.0)
        self.clear_scene()


class Scene4Worked(NarratedScene):
    """Scene 4: derive the characteristic polynomial, then both eigenvectors."""

    def construct(self):
        self.lines = []    # equations currently shown in the left column
        self.right = None  # matrix currently shown in the right column

        # [S4.1] start from A v = lambda v and move everything to one side.
        self.beat(
            "S4.1",
            (lambda rt: self.push(MathTex(r"A\vec{v}=\lambda\vec{v}", font_size=42), rt), 2.0),
            (lambda rt: self.push(MathTex(r"A\vec{v}-\lambda I\vec{v}=\mathbf{0}", font_size=FS_BODY), rt), 2.5),
            (lambda rt: self.push(MathTex(r"(A-\lambda I)\vec{v}=\mathbf{0}", font_size=FS_BODY), rt), 2.5),
        )

        # [S4.2] a nonzero v needs A - lambda I to be singular, so det = 0.
        det = MathTex(r"\det(A-\lambda I)=0", font_size=42)
        self.beat(
            "S4.2",
            (lambda rt: self.push(det, rt), 2.5),
            (lambda rt: self.play(Indicate(det, color=C_TEST, scale_factor=1.15), run_time=rt), 1.5),
        )

        # [S4.3] write A - lambda I for our matrix, on the right.
        rmat = MathTex(
            r"A-\lambda I=\begin{bmatrix}2-\lambda&1\\1&2-\lambda\end{bmatrix}",
            font_size=FS_BODY,
        )
        rmat.move_to([3.85, 1.5, 0])
        self.beat("S4.3", (lambda rt: self.show_right(rmat, rt), 2.5))

        # [S4.4] expand the determinant; eigenvalues 3 and 1, boxed in colour.
        lam3 = MathTex(r"\lambda=3", font_size=42, color=C_EIG3)
        lam1 = MathTex(r"\lambda=1", font_size=42, color=C_EIG1)
        eig_group = VGroup(lam3, lam1).arrange(RIGHT, buff=1.2).move_to([3.85, -0.7, 0])
        box3 = SurroundingRectangle(lam3, color=C_EIG3, buff=0.18)
        box1 = SurroundingRectangle(lam1, color=C_EIG1, buff=0.18)
        self.beat(
            "S4.4",
            (lambda rt: self.push(MathTex(r"(2-\lambda)^2-1=0", font_size=FS_BODY), rt), 2.2),
            (lambda rt: self.push(MathTex(r"\lambda^2-4\lambda+3=0", font_size=FS_BODY), rt), 2.2),
            (lambda rt: self.push(MathTex(r"(\lambda-3)(\lambda-1)=0", font_size=FS_BODY), rt), 2.2),
            (lambda rt: self.push(MathTex(r"\lambda=3\ \ \text{or}\ \ \lambda=1", font_size=FS_BODY), rt), 2.2),
            (lambda rt: self.play(
                FadeIn(eig_group), Create(box3), Create(box1), run_time=rt
            ), 2.0),
        )

        # [S4.5] lambda = 3: A - 3I, then -x + y = 0, so y = x and v = (1, 1).
        rmat3 = MathTex(
            r"A-3I=\begin{bmatrix}-1&1\\1&-1\end{bmatrix}", font_size=FS_BODY
        )
        rmat3.move_to([3.85, 1.5, 0])
        self.beat(
            "S4.5",
            (lambda rt: self.show_right(rmat3, rt), 2.0),
            (lambda rt: self.push(MathTex(r"-x+y=0\ \Rightarrow\ y=x", font_size=FS_BODY), rt), 2.5),
            (lambda rt: self.push(
                MathTex(r"\vec{v}=\begin{bmatrix}1\\1\end{bmatrix}", font_size=42, color=C_EIG3), rt
            ), 2.0),
        )

        # [S4.6] lambda = 1: A - I, then x + y = 0, so v = (1, -1).
        rmat1 = MathTex(
            r"A-I=\begin{bmatrix}1&1\\1&1\end{bmatrix}", font_size=FS_BODY
        )
        rmat1.move_to([3.85, 1.5, 0])
        self.beat(
            "S4.6",
            (lambda rt: self.show_right(rmat1, rt), 2.0),
            (lambda rt: self.push(MathTex(r"x+y=0\ \Rightarrow\ y=-x", font_size=FS_BODY), rt), 2.5),
            (lambda rt: self.push(
                MathTex(r"\vec{v}=\begin{bmatrix}1\\-1\end{bmatrix}", font_size=42, color=C_EIG1), rt
            ), 2.0),
        )

        # [S4.7] substitution check with a tick for each eigenvalue.
        self.play(
            FadeOut(VGroup(*self.lines)), FadeOut(eig_group),
            FadeOut(box3), FadeOut(box1),
            run_time=0.8,
        )
        self.lines = []
        check1 = MathTex(
            r"\begin{bmatrix}2&1\\1&2\end{bmatrix}\begin{bmatrix}1\\1\end{bmatrix}"
            r"=\begin{bmatrix}3\\3\end{bmatrix}=3\begin{bmatrix}1\\1\end{bmatrix}",
            font_size=FS_BODY,
        )
        tick1 = MathTex(r"\checkmark", font_size=44, color=C_EIG3)
        group1 = VGroup(check1, tick1).arrange(RIGHT, buff=0.3).move_to([-3.7, 1.2, 0])
        check2 = MathTex(
            r"\begin{bmatrix}2&1\\1&2\end{bmatrix}\begin{bmatrix}1\\-1\end{bmatrix}"
            r"=\begin{bmatrix}1\\-1\end{bmatrix}=1\begin{bmatrix}1\\-1\end{bmatrix}",
            font_size=FS_BODY,
        )
        tick2 = MathTex(r"\checkmark", font_size=44, color=C_EIG1)
        group2 = VGroup(check2, tick2).arrange(RIGHT, buff=0.3).move_to([-3.7, -1.0, 0])
        self.beat(
            "S4.7",
            (lambda rt: self.play(Write(group1), run_time=rt), 3.0),
            (lambda rt: self.play(Write(group2), run_time=rt), 3.0),
        )
        self.wait(0.8)
        self.clear_scene()

    def push(self, mob, run_time):
        """Add one equation to the left column, scrolling old lines up."""
        if len(self.lines) == 4:
            oldest = self.lines.pop(0)
            anims = [FadeOut(oldest)] + [ln.animate.shift(UP * 0.9) for ln in self.lines]
        else:
            anims = []
        self.lines.append(mob)
        mob.move_to([-3.6, 2.2 - 0.9 * (len(self.lines) - 1), 0])
        self.play(Write(mob), *anims, run_time=run_time)

    def show_right(self, mob, run_time):
        """Show a matrix in the right column, replacing the previous one."""
        if self.right is None:
            self.play(Write(mob), run_time=run_time)
        else:
            self.play(FadeOut(self.right), Write(mob), run_time=run_time)
        self.right = mob


class Scene5Interpret(NarratedLTScene):
    """Scene 5: what the eigenvalues mean geometrically."""

    def __init__(self, **kwargs):
        kwargs.setdefault("show_basis_vectors", False)
        kwargs.setdefault("include_background_plane", False)
        kwargs.setdefault("background_plane_kwargs", PLANE_BG)
        kwargs.setdefault("foreground_plane_kwargs", PLANE_FG)
        super().__init__(**kwargs)

    def apply_to_plane(self, mobject, matrix, run_time):
        """Make a mobject transformable, then apply the matrix to the plane."""
        self.add_transformable_mobject(mobject)
        self.apply_linear(matrix, run_time=run_time)

    def construct(self):
        # [S5.1] green and red eigen-lines.
        green_line = Line(-9 * np.array(EIG3_DIR), 9 * np.array(EIG3_DIR),
                          color=C_EIG3, stroke_width=4)
        red_line = Line(-9 * np.array(EIG1_DIR), 9 * np.array(EIG1_DIR),
                        color=C_EIG1, stroke_width=4)
        green_tag = MathTex(r"\lambda=3", font_size=FS_BODY, color=C_EIG3)
        green_tag.move_to([3.9, 3.35, 0])
        red_tag = MathTex(r"\lambda=1", font_size=FS_BODY, color=C_EIG1)
        red_tag.move_to([3.9, -3.45, 0])
        self.beat(
            "S5.1",
            (lambda rt: self.play(Create(green_line), Create(red_line), run_time=rt), 2.5),
            (lambda rt: self.play(FadeIn(green_tag), FadeIn(red_tag), run_time=rt), 1.5),
        )

        # [S5.2] split (1, 0) into green and red parts, stretch the green one.
        origin = np.array([0.0, 0.0, 0.0])
        v_arrow = Arrow(origin, [1, 0, 0], buff=0, color=C_TEST, stroke_width=5)
        green_part = Arrow(origin, [0.5, 0.5, 0], buff=0, color=C_EIG3, stroke_width=5)
        red_part = Arrow([0.5, 0.5, 0], [1, 0, 0], buff=0, color=C_EIG1, stroke_width=5)
        big_green = Arrow(origin, [1.5, 1.5, 0], buff=0, color=C_EIG3, stroke_width=5)
        big_red = Arrow([1.5, 1.5, 0], [2, 1, 0], buff=0, color=C_EIG1, stroke_width=5)
        v_result = Arrow(origin, [2, 1, 0], buff=0, color=C_TEST, stroke_width=6)
        half_v = MathTex(r"\tfrac{1}{2}\vec{v}", font_size=FS_SMALL, color=C_EIG3)
        half_v.move_to([-0.1, 0.8, 0])
        half_v2 = MathTex(r"\tfrac{1}{2}\vec{v}", font_size=FS_SMALL, color=C_EIG1)
        half_v2.move_to([1.2, -0.35, 0])
        times3 = Text("× 3", font_size=FS_SMALL, color=C_EIG3).move_to([0.55, 1.85, 0])
        result_label = MathTex("(2,1)", font_size=FS_BODY).move_to([2.3, 0.55, 0])
        self.beat(
            "S5.2",
            (lambda rt: self.play(
                GrowArrow(v_arrow), GrowArrow(green_part), GrowArrow(red_part),
                FadeIn(half_v), FadeIn(half_v2), run_time=rt,
            ), 2.5),
            (lambda rt: self.play(
                Transform(green_part, big_green),
                Transform(red_part, big_red),
                Transform(v_arrow, v_result),
                FadeIn(times3), run_time=rt,
            ), 3.5),
            (lambda rt: self.play(FadeIn(result_label), run_time=rt), 1.5),
        )

        # [S5.3] the unit circle becomes an ellipse with semi-axes 3 and 1.
        circle = Circle(radius=1, color=C_TEXT, stroke_width=4)
        circle_label = Text("unit circle", font_size=FS_SMALL).move_to([1.5, 1.5, 0])
        axis3 = MathTex("3", font_size=44, color=C_EIG3).move_to([2.65, 2.25, 0])
        axis1 = MathTex("1", font_size=44, color=C_EIG1).move_to([1.0, -1.05, 0])
        self.beat(
            "S5.3",
            (lambda rt: self.play(
                FadeOut(VGroup(v_arrow, green_part, red_part, half_v, half_v2, times3, result_label)),
                run_time=rt,
            ), 1.2),
            (lambda rt: self.play(Create(circle), FadeIn(circle_label), run_time=rt), 2.0),
            (lambda rt: self.apply_to_plane(circle, A, rt), 4.0),
            (lambda rt: self.play(FadeIn(axis3), FadeIn(axis1), run_time=rt), 1.0),
        )
        self.play(FadeOut(circle), FadeOut(circle_label), FadeOut(axis3), FadeOut(axis1), run_time=0.6)
        self.transformable_mobjects.remove(circle)
        self.apply_linear_inverse(A, run_time=1.0)

        # [S5.4] unit square becomes a parallelogram of area 3.
        square = self.get_unit_square(color=C_TEST, opacity=0.25, stroke_width=3)
        det_text = MathTex(r"\det A=4-1=3=3\times1", font_size=40)
        det_text.to_corner(UL, buff=0.5)
        det_text.add_background_rectangle(color=BLACK, opacity=0.75, buff=0.15)
        area_label = Text("area = 3", font_size=FS_SMALL).move_to([2.9, 1.4, 0])
        right_angle = RightAngle(green_line, red_line, length=0.45, color=C_TEXT)
        perp = MathTex(r"(1,1)\cdot(1,-1)=0", font_size=FS_BODY)
        perp.to_corner(DL, buff=0.5)
        perp.add_background_rectangle(color=BLACK, opacity=0.75, buff=0.15)
        self.beat(
            "S5.4",
            (lambda rt: self.play(Create(square), FadeIn(det_text), run_time=rt), 2.0),
            (lambda rt: self.apply_to_plane(square, A, rt), 4.0),
            (lambda rt: self.play(
                FadeIn(area_label), Create(right_angle), FadeIn(perp), run_time=rt
            ), 2.5),
        )
        self.wait(0.8)
        self.clear_scene()


class Scene6Summary(NarratedScene):
    """Scene 6: three takeaways, revealed one per beat."""

    def construct(self):
        block1 = VGroup(
            Text("1.  An eigenvector is a direction A only stretches,", font_size=FS_BODY),
            Text("      never turns:", font_size=FS_BODY),
            MathTex(r"A\vec{v}=\lambda\vec{v}", font_size=FS_TITLE),
        ).arrange(DOWN, buff=0.14)
        block1.move_to([0, 2.45, 0])

        block2 = VGroup(
            Text("2.  The eigenvalue λ is the stretch factor", font_size=FS_BODY),
            Text("      along that direction.", font_size=FS_BODY),
        ).arrange(DOWN, buff=0.14)
        block2.move_to([0, 0.55, 0])

        block3 = VGroup(
            Text("3.  Find the eigenvalues from", font_size=FS_BODY),
            MathTex(r"\det(A-\lambda I)=0,", font_size=FS_BODY),
            Text("then the eigenvectors from", font_size=FS_BODY),
            MathTex(r"(A-\lambda I)\vec{v}=\mathbf{0}", font_size=FS_BODY),
        ).arrange(DOWN, buff=0.14)
        block3.move_to([0, -1.95, 0])

        thanks = Text("Thanks for watching.", font_size=FS_BODY)
        thanks.move_to([0, -3.55, 0])

        # [S6.1] takeaway one.
        self.beat("S6.1", (lambda rt: self.play(FadeIn(block1, shift=LEFT * 0.4), run_time=rt), 2.0))
        # [S6.2] takeaway two.
        self.beat("S6.2", (lambda rt: self.play(FadeIn(block2, shift=LEFT * 0.4), run_time=rt), 1.5))
        # [S6.3] takeaway three, then the sign-off.
        self.beat(
            "S6.3",
            (lambda rt: self.play(FadeIn(block3, shift=LEFT * 0.4), run_time=rt), 2.0),
            (lambda rt: self.play(FadeIn(thanks), run_time=rt), 1.5),
        )
        self.wait(1.2)
        self.clear_scene()


class Scene7Credits(Scene):
    """Closing frame: references, tools, AI disclosure, name and ID."""

    def construct(self):
        heading = Text("Thank you for watching", font_size=FS_TITLE, weight=BOLD)
        heading.to_edge(UP, buff=0.55)

        lines = [
            "References: Gilbert Strang, Introduction to Linear Algebra;",
            "3Blue1Brown, Essence of Linear Algebra",
            "     (conceptual reference only; all animations are original)",
            "Animation: Manim Community Edition (Python)",
            "Voiceover: AI-generated with edge-tts (Microsoft neural TTS)",
            "AI disclosure: storyboard and narration drafted with Claude",
            "     (Anthropic); animation code written with an AI coding agent",
            "     and reviewed by the student; voice is AI-synthesized.",
            "Music: none",
        ]
        body = VGroup(*[Text(line, font_size=FS_BODY) for line in lines])
        body.arrange(DOWN, buff=0.12)
        body.next_to(heading, DOWN, buff=0.4)

        student = Text(f"{STUDENT_NAME} — {STUDENT_ID}", font_size=FS_BODY)
        student.next_to(body, DOWN, buff=0.35)

        self.play(FadeIn(heading), run_time=0.8)
        self.play(FadeIn(body, shift=UP * 0.15), FadeIn(student), run_time=1.0)
        self.wait(6.5)   # closing frame holds for ~8 seconds

