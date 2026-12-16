# TetherOrder

A static mathematics benchmark for the TetherSegments programme. With a given incoming force, each ideal constant-acceleration segment adds mass equal to incoming force times a positive coefficient w and transmits force multiplied by 1+gw, with signed acceleration g. In a constant-stress segment this matches the exponential transfer after defining w from that transfer; at zero acceleration it reduces to the length-times-density/allowable-stress coefficient. The benchmark isolates order effects, rather than proposing physically reorderable orbital gravity, structural dynamics, hardware, or deployment.

For two adjacent segments A and B, swapping them leaves total terminal force unchanged since the two transfer multipliers commute. Their mass difference (AB minus BA) is incoming force times wA times wB times (gA−gB). Downstream mass does not change because downstream incoming force does not change. Thus every adjacent inversion can be swapped to reduce mass and sorting by increasing acceleration is a global minimum over unrestricted permutations. Decreasing order attains the maximum. The theorem includes zero acceleration, negative acceleration, and ties as long as all segments preserve positive tension.

Run `python -I -B tetherorder.py EXAMPLE.json` with consistent force, acceleration and coefficient units. Invalid nonpositive transfers exit 2. The reference exhaustively compares all arrangements under separately calculated forward force and mass.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
