"""
style.py -- the single place for colours, font sizes, the matrix and student details.

Every scene imports from here, so the colour code stays consistent.
"""

from manim import BLUE, GREEN, RED, WHITE, YELLOW

# The matrix used throughout the video.
A = [[2, 1], [1, 2]]

# Colour code (storyboard "Colour code" table).
C_GRID = BLUE      # grid and basis vectors
C_TEST = YELLOW    # test vector (1, 0), not an eigenvector
C_EIG3 = GREEN     # eigenvector (1, 1) for lambda = 3
C_EIG1 = RED       # eigenvector (1, -1) for lambda = 1
C_TEXT = WHITE     # equations and labels

# Font sizes. The PRD requires 36 as the smallest body/label size and 48 for titles.
FS_TITLE = 48
FS_BODY = 36
FS_SMALL = 36   # labels: the PRD's 36 px minimum applies to these too

# Student details (the student replaces these two placeholders).
STUDENT_NAME = "<YOUR NAME>"
STUDENT_ID = "<STUDENT ID>"

TITLE = "Eigenvectors: The Directions a Matrix Only Stretches"
COURSE = "M3 — Linear Algebra and Calculus"
CONCEPT = "Concept: Eigenvalues and Eigenvectors"

# Unit vectors along the two eigen-directions, used for the eigen-lines.
EIG3_DIR = [1 / 2**0.5, 1 / 2**0.5, 0]   # direction of (1, 1)
EIG1_DIR = [1 / 2**0.5, -1 / 2**0.5, 0]  # direction of (1, -1)
