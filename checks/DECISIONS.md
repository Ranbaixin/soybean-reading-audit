# How much does flexibility buy?

This extension was designed after inspecting the original experimental results. It applies to the anonymous, fixed linear rules in [the threshold proof](../analysis/PROOF.md). It uses no new measurement. The uncertainty ranges illustrate sensitivity. No range is a confidence statement.

Let $h$ denote the ratio of averaged covariance to averaged marginal variance with equal site orientations. Fix $k$ and divide every loss by the risk of the all-local mean, $1+1/k$, on the common scale. For a fixed allowed rule $a$ the normalized risk $f_a$ is affine in $h$. We also consider mixtures, drawing **one complete rule** independently before each target. Costs stay exactly $k$.

## Risk and regret

Let $V(h)=\min_a f_a(h)$. It is concave as the infimum of affine functions. [The allocation proof](../analysis/PROOF.md) gives an explicit optimizer at every $|h|<1$. If one minimizes the maximum loss over $[L,U]$, take the rule tuned at the point nearest zero. Every rule has maximum at least the optimum there, and the tuned rule has slope opposite to that point's sign or stays local. This proves attainment.

If instead one minimizes maximum regret $f_a(h)-V(h)$, every rule or mixture has its largest regret at an endpoint by convexity. Let $\ell(h)$ interpolate $V(L)$ and $V(U)$. For any $h$ in the interval, the maximal regret of **every** rule, including mixtures, is at least

$$V(h)-\ell(h).$$

Indeed the weighted mean of the two endpoint regrets at the interpolation weights is $f_a(h)-\ell(h)$. For an upper bound just evaluate both endpoint regrets of any feasible mixture. If two optimal lines at a moment $c$ straddle the chord slope $s$, choose their probabilities to give average slope $s$. Then the two endpoint regrets equal $V(c)-\ell(c)$ and attain the lower bound. A single tangent line with that slope works too. The implementation finds rational approximations on either side of the optimizing point. The bound check requires only feasibility and arithmetic. The location of an exact optimizer need never be asserted.

## An additional bound for a fixed rule

For a design using $m$ fully matched peers write $V_m$ for the conditional minimum at each $h$, with $V_0=1$. Any plan with the same read pattern has maximal regret at least $V_m(t_m)-\ell(t_m)$ at **any** chosen point $t_m$. Pick a separate point for each matched count. The minimum of those lower bounds applies to the entire fixed class. To see this, orient each partially overlapping allocation to its full-overlap benchmark and, if it has excess donor peers, use the plan with the counts exchanged. These pointwise dominations hold before taking the lower bound. Plans without the matching target or using no donor peers have risk at least one. Unused reads can always receive coefficient zero.

The verifier checks the domination numerically with fractions at the actual witness points for every admissible integer pattern, including donor-heavy patterns. It evaluates an explicit fixed rule for the upper bound. Every fixed and randomized gap is bounded by subtracting one version's upper bound from the other's lower bound, and conversely. A strictly positive lower bound certifies that randomization helps. Overlapping brackets leave the sign undecided.

## Files and units

- [interval.csv](interval.csv) gives minimax **loss** decisions for 52 combinations, including point calibration. The range called `omissions` uses the extrema across the 52 calibration omissions. `attenuation` replaces the lower endpoint with half the historical moment. `sign_unknown` changes that lower endpoint's sign.
- [bounds.json](bounds.json) gives the exact rational points `h0`, `h1`, `point`, mixture mass `p` on the first option and the two regret bounds. The names `m0` and `m1` count matched peers. Zero is the all-local rule. Positive counts use the weights on page 6 of the report. [regret.csv](regret.csv) adds the historical action's regret, that of the worst-loss minimizer, and results if the mixed policy had been used on the three later panels.
- [fixed.json](fixed.json) gives one point per count, in order from zero. Its `m` selects the exhibited plan, tuned at that point. [fixed.csv](fixed.csv) compares the bounds. Exact rational files take precedence over decimal display. Ratios are in units of all-local MSE. Multiply regret by 100 for percentage points on that scale.
- [verify.py](verify.py) reads these files without importing the search programs. It solves the two-by-two equality system independently for the weights. Its calculations refer to the released decimal inputs. Rounding in the source summaries and sampling variation across future archives are outside these numerical brackets.

The sharp advantage of randomizing in 20 of 39 evaluated settings is descriptive of this grid. It does not show that this family of intervals, this cost model or the loss criterion matches another use. [Stoye](https://stoye.economics.cornell.edu/docs/ManyTreatments.pdf) gives related context for randomization under minimax regret in a different decision problem.
