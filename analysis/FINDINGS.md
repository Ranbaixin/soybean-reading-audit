# When is a matched result from another site worth reading?

**A fixed-budget test on North American soybean trial means**

Ran Baixin with OpenAI Codex (GPT-6) · Technical note · Local exploratory study

An archive reader wants to reconstruct a hidden table cell. The reader could consult other entries at the same site, or spend some of those reads at another site that lists the same entries. A three-read comparison looks promising if the local alternative gets only **one** read. The same comparison increases mean squared error by **38.17%** when both sides get three. At fifteen reads, a previously selected mixed allocation reduces mean squared error by **4.42%** on a geographically and temporally held-out panel. That advantage disappears for pairs crossing the two regions.

[Compare budgets interactively](comparison.html) · [Inspect the derivation](PROOF.md) · [Recompute the tables](README.md) · [Review sources and rights](SOURCES.md)

## What the experiment measures

We use the [SoyURT data package](https://doi.org/10.32614/CRAN.package.SoyURT) by Krause and Beavis. Its field-trial entries are already reported, adjusted estimates. We mask one existing mean at a time **after harvest**. All strategies share the same hidden-entry distribution and pay one unit per additional reported mean they consult. The price of finding a matching site and the availability of roster membership are taken as given. Each case starts with an empty cache and a fixed historical rule.

The target is reconstruction error on the published table. A read has no asserted monetary value. It does not correspond to a plot, a season, or an independent field measurement. The exercise cannot establish pre-harvest forecast skill, the value of changing field operations, or performance on records that were never reported.

A sheet consists of one year, exact trial code and maturity group. We exclude checks and combined trial labels. An eligible pair of sites on that sheet must share at least 16 remaining entry keys. We choose a represented year uniformly, then a sheet uniformly within year, then an eligible pair uniformly within sheet. We give each direction equal probability. A target entry and the peer entries are drawn uniformly without replacement on the common list. We integrate squared error analytically over these roles. We divide the resulting average by the average error of consulting the same number of distinct local peers. A ratio below one favors the alternative. Averaging separate ratios can give different answers.

### Which information entered the decision?

The [initial plan](PLAN.md) came after checking coverage and before calculating any yield contrast. E comprises five of the twelve administrative units. W comprises the other seven units. Coverage informed the assignment of one unit. These are administrative groups. Geographic distance and climate remain uncontrolled.

- **Before fitting**, we could see the archive's identifiers, eligibility, panel sizes and which entries appeared where. We used every literal entry key seen anywhere in W through 2004 to exclude returning entries from all later panels. This removed 171 otherwise eligible late rows. The exclusion list includes keys from checks and combined trials. Names alone cannot detect aliases.
- **Fitting** used eligible W–W pairs in 1989–2004 only. Within each pair, compute the two sample variances and covariance on its matched roster with divisor one less than the roster size. Average the two variances, then weight that average and the covariance separately by the year, sheet and pair probabilities above. Their ratio, covariance divided by variance, gave the single dimensionless coefficient **h = 0.30659465**. This procedure gives more influence to high-variance rosters than an average of correlations. It removes the overall units of measurement. The [calibration record](calibration.csv) fixes the decision, peer counts and coefficients before evaluation. Neither late outcomes nor early E outcomes informed those choices.
- **At reconstruction**, the reader knows the roster, pair and hidden identity. The rule uses only the specified reads and its fitted numbers. It cannot see the held-out value or a site-specific relationship fitted to this roster. Neither site receives a fitted site effect.
- **At scoring**, evaluation means determine actual risks. The same dimensionless statistic calculated on each evaluation panel explains its performance and defines a hindsight lower bound. It does not enter the historical decision. In directional comparisons the corresponding statistic is the average covariance divided by the geometric mean of the two average variances. The historical weights stay on their original scale even then.

| Cohort | Years represented | Sites | Sheets | Pairs within sheets | Distinct means used | h |
|---|---:|---:|---:|---:|---:|---:|
| Calibration W–W | 16 | 36 | 85 | 1,325 | 14,159 | 0.30659 |
| Primary later E–E | 14 | 14 | 54 | 238 | 4,262 | 0.28188 |
| Later W–W | 15 | 19 | 68 | 267 | 5,285 | 0.22526 |
| Later E–W | 15 | 33 | 75 | 587 | 10,108 | 0.19562 |

The later period spans 2005–2019. Only one E site remained in 2005, so the primary test covers 2006–2019. Its 1,068 distinct entry keys, 14 locations and 14 years share no literal keys of those types with calibration. In contrast, each of the two other late diagnostics reuses 14 calibration sites. Early E–E shares all 16 years and 2,025 eligible entry keys with calibration. Rows also recur across diagnostics. See [cohort overlap](support.csv) and [filter counts](filter.csv).

## What a second site can buy

A mixed action reads the target identity at the second site. It also reads n local peers and the corresponding values for m of them at the second site, for a total of k = n + m + 1. It combines the local peer values with the donor target's difference from the donor peers' mean. In the local component, peers with a matched donor receive a different weight. Both site offsets cancel in the error.

Consider a common fixed linear predictor using anonymous roles, preserving local shifts and ignoring donor shifts. Assume positive aggregate variances, absolute h below one and at least k + 1 common entries. For k of at least three, **some** allocation in this class can beat the all-local mean exactly when

$$
|h| > 2/\sqrt{k^2+3}.
$$

The [proof](PROOF.md) allows partial peer overlap and checking more peers remotely than locally. The best allocation matches all possible peer identities at fixed counts. The boundary is reached first with one matched peer. Requiring a match for *every* local peer is more restrictive and gives the threshold $1/\sqrt{k}$ for odd k. A rule that never reads the donor target cannot beat the local mean in this class. Nonlinear, entry-specific, pair-specific and adaptive rules are outside the argument.

The boundary describes what is possible with the right population coefficients. A fixed historical action has its own break-even point. At nine reads, the best linear class needs absolute h above 0.21822. The particular historical mixed action needs h above 0.23249 at fair orientation. The later W–W statistic is between them. A beneficial action exists there, yet the selected one loses.

### Primary test with equal budgets

| Reads | Local + donor reads if mixed | Historical choice | Forced mixed MSE ratio | Chosen MSE ratio | Hindsight ratio |
|---:|---:|---|---:|---:|---:|
| 3 | 1 + 2 | Local only | 1.38173 | 1.00000 | 1.00000 |
| 5 | 3 + 2 | Local only | 1.05119 | 1.00000 | 1.00000 |
| 9 | 7 + 2 | Mixed | 0.98068 | 0.98068 | 0.98023 |
| 15 | 11 + 4 | Mixed | 0.95583 | 0.95583 | 0.95527 |

[The four planned budgets](evaluation.csv) include the primary endpoints 3 and 15. Forcing a mixed action at three reads yields 0.92116 against a **one-read** local comparison. Increasing the local budget to three changes the same numerator's denominator and reverses the apparent gain. At nine reads, matching every local peer gives 1.03630, worse than the 0.98068 from matching one out of seven. At fifteen reads three out of eleven peers are matched.

To check why matching matters, we spent exactly the same budget but replaced the donor target with an unrelated entry, keeping the matched peers. MSE rose above the local baseline by 7.33% at nine and 9.07% at fifteen. Using entirely disjoint donor identities raised it by 9.10% and 10.55%, respectively. These controls preserve the participating sites and the coefficient magnitudes.

### Where the decision fails

| Later panel | Nine reads | Fifteen reads | First gain using historical rule | First possible gain in hindsight |
|---|---:|---:|---:|---:|
| E–E | −1.93% | −4.42% | 7 | 7 |
| W–W | +0.28% | −1.41% | 11 | 9 |
| E–W | +1.44% | +0.16% | None through 15 | 11 |

The percentages are changes in MSE from local-only, so negative values favor mixing. The [complete 3–15 sweep](frontier.csv) extends the four planned comparisons after seeing their results. A new region with two sites from the same group gave better transport of this rule than a donor across groups. This observation cannot isolate geography from stage, year, scale or selection.

In E–E the mixed choice wins in 10 of 14 years at nine reads and 11 of 14 at fifteen. It loses in 2006, 2010 and 2019 at both budgets. The nine-read result also turns adverse on UT sheets (+0.93%) and unequal rosters (+0.68%). The fifteen-read change remains favorable across the reported [subgroup checks](sensitivity.csv), including UT sheets (−0.54%). These are overlapping subsets. See [each represented year](years.csv).

Expanding to every ordered pair whose local list has at least 16 entries gives 489 directions across sheets. Of these, 476 have at least 16 shared entries. Under the broader sampling rule 97.58% of target mass qualifies for a mixed action. We spend the full budget locally if the target is unavailable at the donor or the overlap is too small. The all-local comparison now draws peers from the entire retained local roster. The [overall MSE ratios](expanded.csv) become 0.97932 at nine and 0.95471 at fifteen. This control includes unshared local entries and still requires observed local outcomes.

## How much do overlapping sites matter?

**The 238 pairs within sheets represent only 57 distinct pairs of sites.** Their 5,868 common-entry occurrences reuse the same records. One year contributes 83 pair occurrences. One site receives 29.10% of the probability of being the target and 33.66% of the expected all-local loss. Inverse concentration, one divided by the sum of squared target-site probabilities, is 5.82 across 14 sites. This is a description of weights, with no conversion to independent sample size. The [concentration table](concentration.csv) also covers calibration and the other panels.

Three post hoc checks show why a universal nine-read rule would overstate this result.

1. **Which sites are represented.** Selecting a target site uniformly and then a pair uniformly from its occurrences changes the nine-read change from −1.93% to +0.40%. Drawing the target direction afresh after that pair selection still gives +0.41%. Mixing the primary and uniform-target sampling laws at the level of expected losses gives a tie at 82.70% uniform-target mass. Conversely, at the original pair masses, even choosing the worse target direction independently for every pair leaves an advantage equal to at least 0.97% of the original all-local risk, rounded. The fifteen-read advantage under uniform targets is 1.26%. See [weighting](roles.csv) and [orientation limits](orientation.csv).
2. **Block deletion.** All 14 single-year and 14 single-site [evaluation omissions](deletion.csv) keep the nine- and fifteen-read gains. Removing a site in both roles **and** an entire year together changes the weighting hierarchy. At nine reads, five of 196 such omissions yield losses, up to +0.44%. At fifteen, all 196 keep a gain of at least 1.20%, rounded. Separately, all 52 [calibration omissions](refit.csv) of a site or a year preserve the four decisions to stay local or mix and the direction of the gains on E–E. They do change some preferred peer counts. The exclusion list and test support stay fixed for these refits. See the [joint omissions](cross-deletion.csv).
3. **Shared importance weights.** Give every site a single multiplier used in both roles and every year another multiplier. Each lies between 1 and L. Multiply a pair's existing mass by the factors for its two endpoints and year, then normalize globally. Every occurrence shares its factors with all other uses of those blocks. L = 2 permits an eightfold range of multipliers on individual records. Both gains survive. The first possible tie lies in (2.10546875, 2.10595703125] at nine and (2.95458984375, 2.955078125] at fifteen. At nine, changing only year factors requires L above 3.34228 and site factors alone cannot reverse the sign through L = 4. In this restricted family, the signed excess numerator is affine in each factor separately. Its minimum occurs at a vertex. We enumerate all 16,384 endpoint choices for sites and choose each year's adverse endpoint conditional on them. [Exact integer signs](shared.csv) bracket the first possible tie.

The uniform-target alternative changes which year and sheet frequencies are induced by a site. It is distinct from multiplying both sites' original masses and from changing only the orientation of an existing pair. These differences explain why the checks need not agree.

## Evidential limits

The results are conditional expectations for an explicit finite archive and masking scheme. No sampling plan for future sites or years is available. We report influence and worst-case signs under stated changes, without treating repeated pairs, entry permutations or deletion scenarios as independent replications. The sensitivity brackets are neither confidence intervals nor probabilities. No joint shock to both fitting and testing populations was assumed.

The original release contains adjusted means and follows upstream quality and selection rules. Earlier adjustment could couple entries. This analysis cannot remove information shared during creation of those reports. Its split uses nominal trial year, with no claim about exact historical publication dates. Roster availability, selective participation, aliases and heterogeneous precision remain possible limitations. The analysis uses no measurements or fitted values from the earlier European wheat study. It tests a different question on a separate archival source. See [permissions and prior work](SOURCES.md).

For this type of reconstruction, report the actual local alternative at equal cost. Specify how the target site is sampled and whether the donor may cross groups. The nine-read and fifteen-read comparisons show why these design choices can outweigh an apparent aggregate improvement.
