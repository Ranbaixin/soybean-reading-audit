# A threshold for valuing a second site

This note derives a bound for a **single hidden table cell** under uniform masking. It conditions on the released arrays, without assuming a population distribution, independent trials or a causal relation. The [design](PLAN.md) specified the threshold before evaluating the second period. [The orientation analysis](ROLE.md) followed the main results.

## Random roles and the decision class

Take any weighted collection of site pairs. Each pair has a common list of $N$ entries and two vectors of reported means, one for the target site and one for the donor. Write $X,Y$ for these vectors. Draw the target entry uniformly. Assign peer identities to their roles by a uniform permutation of the remaining common list. Overlap between local and donor roles uses the same identities. An entry observed at both sites costs two reads. The target's value is hidden only locally. We compare rules using a budget of $k\ge3$ distinct other means and assume $N\ge k+1$ at every pair.

The allocation and linear coefficients are shared across pairs and independent of the sampled identities and held-out reports. The predictor must change by exactly a constant added to all local reports and remain unchanged under an additive offset at the donor. Thus local weights sum to one and donor weights to zero. An additional constant intercept cannot help because the mean error is zero on every pair. Fewer reads can be represented by zero weights. Randomizing among these plans cannot improve the best expected loss. Nonlinear, identity-specific, pair-specific, adaptive or multitarget predictors are outside this comparison.

Let $A,B,C$ be the weighted means of the within-pair local variance, donor variance and covariance, using sample divisors $N-1$. With a fair swap of the target and donor, $A=B$ and $h=C/A$. In general, set $h=C/\sqrt{AB}$ and multiply the donor vector by $\sqrt{A/B}$ to obtain equal weighted variances. Assume $A,B>0$ and $|h|<1$. The formulas below use this common scale and express mean squared errors in units of $A$. In the code, the main experiments name the two common-scale moments `v` and `c`.

For error coefficients $u_i,v_i$ with sums zero on each side, exact squared risk is

$$
R=\sum_i u_i^2+\sum_i v_i^2+2h\sum_i u_i v_i.
$$

To see this, subtract each vector's own mean. On a single pair a diagonal product has expectation $(N-1)/N$ times its sample moment. An off-diagonal product has expectation $-1/N$ times the same moment by summing over all distinct entries. Zero coefficient sums cancel the off-diagonal correction. Averaging gives the formula. There are no assumptions of independent entry outcomes.

## A comparison that excludes some apparent gains

The mean of $k$ distinct local peers has risk $1+1/k$. Suppose an alternative never queries the donor report for the target entry. On the peer positions let local and donor prediction weights be $l_i,r_i$, filling unused positions with zero. The risk is

$$
1+\sum_i(l_i+h r_i)^2+(1-h^2)\sum_i r_i^2\ge 1+1/k.
$$

There are at most $k$ distinct peer identities and the coefficients in the first square sum to one. The lower bound follows from the sum-of-squares inequality. This handles the all-local comparator, schemes using other identities at the donor and duplicates removed from an underfilled budget.

## Overlap and allocation

Now include the donor target. Let $n$ be the number of local peers, $m$ the number of donor peers, and $r$ the number of peer identities observed at both sites. Thus $n+m+1=k$, $n\ge1$ and $0\le r\le\min(n,m)$. Denote the donor target weight by $b$ and the square of $h$ by $x$. Completing its square gives

$$
R=1-x+(b-h)^2+\sum_i(l_i^2+r_i^2+2h l_i r_i),
$$

where the indexed $r_i$ are donor coefficients. Minimize the positive definite quadratic over its observed coordinates, with local sum one and the sum of donor peers plus $b-h$ equal to $-h$.

For clarity, use a matrix $H$ for the quadratic terms after the constant and a matrix $G$ of the two sum constraints, with right-hand side $q=(1,-h)^T$. The minimum beyond $1-x$ is $q^T(GH^{-1}G^T)^{-1}q$, by eliminating the equality multipliers. Each matched pair contributes an inverse block with diagonal $1/(1-x)$ and off-diagonal $-h/(1-x)$. Every other block is a scalar one. Therefore

$$
GH^{-1}G^T=
\begin{pmatrix}
n+r x/(1-x)&-rh/(1-x)\\
-rh/(1-x)&m+1+r x/(1-x)
\end{pmatrix}.
$$

Direct inversion gives

$$
R_* = 1-x + \frac{m+1+x(n-r)}
 {n(m+1)+rx(k-r)/(1-x)}.
$$

Increasing the overlap decreases the numerator weakly and increases the denominator weakly because $r<k/2$. Full possible overlap is optimal at fixed counts. For $n<m$ this reduces to $(1-x)(1+1/n)$. Such a donor-heavy plan cannot improve on keeping the same $n$ and $m=n$ with unused extra reads. Moving the extra reads to new local peers can only weakly reduce the risk.

For $n\ge m\ge1$ take $r=m$. The minimum and one attaining choice are

$$
R_m(x)=\frac{1-x}{1-(1-x)/(n+1)-x/(m+1)},
\qquad
b=\frac{hm(n+1)}{n(m+1)-x(n-m)}.
$$

Use $u=(1-hb)/n$ on each local-only peer, $a=u+hb/m$ on each matched local peer, and $-b/m$ on each corresponding donor peer. These coefficients meet the two sums and give the displayed risk by substitution. If $m=0$ the donor target must have zero weight and the plan cannot beat the all-local mean.

## Sharp decision boundary

For $m\ge1$ put $D_m=k(n+1)(m+1)-(k+1)(n-m)>0$. Comparing $R_m(x)$ with $1+1/k$ gives the strict condition $x>(m+1)^2/D_m$. At $m=1$ the threshold is $4/(k^2+3)$. For every other admissible $m$,

$$
(m+1)^2(k^2+3)-4D_m
=(m-1)\{k^2(m-1)+4mk+3m+1\}\ge0.
$$

Thus some allowed linear plan improves on the equal-cost local mean **if and only if**

$$
|h|>2/\sqrt{k^2+3}.
$$

At equality the local rule is still optimal. This boundary describes access to the best coefficients for the evaluation distribution. The historical rule has a separate threshold.

A narrower plan uses $m=n=(k-1)/2$ for odd $k$. With the optimal coefficient its risk is $(1+1/m)(1-x)$, so it beats the equal-cost local mean only when $|h|>1/\sqrt{k}$. The two thresholds agree at $k=3$. Buying matching observations at every peer becomes unnecessarily restrictive for larger budgets.

## Applying historical coefficients and breaking the match

With fair direction and frozen calibration coefficients $a,u,b$, define

$$
P=1+ma^2+(n-m)u^2,
\qquad Q=b^2(1+1/m),
\qquad Z=2b(1+a).
$$

Risk at the test moments is $P+Q-Zh$. In this study $Z>0$, yielding a fixed-rule break-even value $(P+Q-1-1/k)/Z$. Substituting a distinct donor entry for the donor target while retaining matched peers reduces $Z$ to $2ab$. Moving every donor identity off the local list makes $Z=0$. Both controls retain the budget. These changes follow from the diagonal products in the first formula.

Under unequal orientation weights the frozen, unrescaled rule has absolute risk $PA+QB-ZC$. If $A_i,B_i$ are the two variances before averaging directions on pair $i$, reversing a pair changes the excess over the local comparator by

$$
(P-1-1/k-Q)(A_i-B_i).
$$

If each pair's orientation probability can depart independently from one half by at most $d$, the greatest change in aggregate excess, in either sign, equals $d$ times the weighted sum of the absolute values of these differences. The endpoints are attained by orienting every pair toward its locally worse or better use. This describes adversarial importance weighting. It does not give prospectively available information about a pair.

## Independent checks

[check.py](check.py) solves the original equality-constrained normal equations on individual observed roles, including partially overlapping and donor-heavy plans. It calculates the archive moments using all unordered differences of entry pairs. On every prime-sized primary roster, the independent check also enumerates the $N(N-1)$ permutations mapping role $j$ to $(s j+t)$ modulo $N$, over nonzero $s$ and all $t$. For two distinct roles this traverses every ordered pair of different entries once. A squared linear error depends only on such products and single-role squares. Thus these direct checks integrate exactly over role randomization, up to numerical rounding, without enumerating every full permutation. Neither check is a claim about variation between future field trials.
