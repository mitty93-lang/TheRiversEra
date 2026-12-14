# Harmonic oscillator: gradient, reversal, and discrete energy

This original general-purpose numerical note is inspired by two historical ATHOS records about potential gradients and integration. It uses only a unit-mass scalar oscillator with convex quadratic potential, no underlying runtime code. For positive k, the potential is kx²/2 and its negative derivative is −kx. The centered derivative agrees exactly for any nonzero rational step because the potential is quadratic.

The velocity-Verlet step is kick, drift, kick. The inverse reverses the order and negates the time step; the two kick stages agree in form, so exact arithmetic recovers the initial state. For a fixed step h in this oscillator, direct multiplication of the two-by-two update matrix verifies that (v² + k(1−kh²/4)x²)/2 is invariant. That invariant is distinct from ordinary oscillator energy; this verifier checks the ordinary energy difference rather than claiming it is zero. It makes no claim about arbitrary models or time steps.

Run `python -I -B oscillator.py` to verify the gradient, reversal and discrete invariant with exact rational arithmetic.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
