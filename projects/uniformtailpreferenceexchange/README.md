# UniformTailPreferenceExchange v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Preparing a reserve plan and asking a preference question can consume different resources. This study asks how the least-cost way to meet a fixed regret ceiling changes when a question credit becomes more expensive relative to preparation. These are synthetic exact work units.

With preparation prices steady/middle/spiky 1/5/1 and regret ceiling 1, only two nondominated cost pairs remain: (2,2), preparing the cheap pair with two question credits, and (5,0), preparing middle alone. A question-credit price r makes their total quotes 2 + 2r and 5. The former is cheaper below 3/2, both tie at 3/2, and middle alone is cheaper above 3/2. This switch holds for both clean answers and threshold overlap 1/40. With tighter ceiling 1/5, clean answers still permit (2,2); overlap 1/40 leaves only (7,3), using all three plans. At that overlap there is no zero-regret design in the stated question menu and cap.

The separate-budget solver computes the exact regret constrained by every feasible preparation tariff limit and each question-credit cap through five. For any qualifying design with setup quote p and question cap q, the solver examined limit p and q, so its returned qualifying design costs no more on either axis. Removing componentwise-dominated pairs preserves the optimal cost at every nonnegative exchange rate. Intersections of the remaining rational price lines identify exact switch rates; the quote returns efficient ties only. The independent oracle expands literal samples, enumerates 2,703 depth-two trees for each of 18 tariffs/uncertainty/regret configurations, then compares 108 exact price quotes and verifies equality of the whole undominated set through mutual domination and literal feasibility.

Run `python -m unittest -v` or `python tail_preference_exchange.py`. MIT. [Exact pooled-budget predecessor](https://github.com/mitty93-lang/TheRiversEra/tree/78cd66bb91b263086df6b9c40b5fbcbd2bb61582/releases/RE-ATHOS-UNIFORMTAILPREFERENCEPOOL-001/v0.1.0).

[Download immutable ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/b7edcb4811d6786efea6b2b700ae5f4c51300bca/releases/RE-ATHOS-UNIFORMTAILPREFERENCEEXCHANGE-001/UniformTailPreferenceExchange-v0.1.0.zip).
