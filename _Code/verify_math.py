"""
verify_math.py -- checks every number that appears on screen in the video.

Run: python _Code/verify_math.py
Exits with code 1 if any check fails.
"""

import numpy as np
import sympy as sp

A = np.array([[2, 1], [1, 2]])
lam = sp.symbols("lambda")
M = sp.Matrix(A)

# --- Scene 4: characteristic polynomial and eigenvalues -------------------
assert sp.expand((M - lam * sp.eye(2)).det()) == lam**2 - 4 * lam + 3
assert sp.factor(lam**2 - 4 * lam + 3) == (lam - 3) * (lam - 1)
assert set(np.round(np.linalg.eigvals(A), 9)) == {1.0, 3.0}

# --- Scene 4: A - lambda*I matrices --------------------------------------
assert ((A - 3 * np.eye(2)) == [[-1, 1], [1, -1]]).all()
assert ((A - np.eye(2)) == [[1, 1], [1, 1]]).all()

# --- Scenes 1, 3, 5: images of the test vectors --------------------------
assert (A @ [1, 1] == [3, 3]).all()
assert (A @ [1, -1] == [1, -1]).all()
assert (A @ [1, 0] == [2, 1]).all()

# (1, 0) is NOT an eigenvector: its image is not parallel to it
assert abs(np.linalg.det(np.array([[1, 0], A @ [1, 0]]))) != 0

# --- Scene 5: determinant, trace, orthogonality --------------------------
assert round(np.linalg.det(A)) == 3
assert np.trace(A) == 4
assert np.dot([1, 1], [1, -1]) == 0

# --- Scene 5: image of the unit circle is an ellipse with axes 3 and 1 ---
t = np.linspace(0, 2 * np.pi, 10001)
r = np.linalg.norm(A @ np.vstack([np.cos(t), np.sin(t)]), axis=0)
assert abs(r.max() - 3) < 1e-6 and abs(r.min() - 1) < 1e-6

# --- Scene 5: decomposition used in the narration ------------------------
assert np.allclose(0.5 * np.array([1, 1]) + 0.5 * np.array([1, -1]), [1, 0])
assert np.allclose(3 * 0.5 * np.array([1, 1]) + 0.5 * np.array([1, -1]), [2, 1])

# --- Scene 2: the scaling examples --------------------------------------
assert np.allclose(3 * np.array([1, 0]), [3, 0])   # lambda = 3
assert np.allclose(1 * np.array([1, 0]), [1, 0])   # lambda = 1
assert np.allclose(-1 * np.array([1, 0]), [-1, 0])  # lambda = -1 (flip, same line)

print("All math checks passed.")
