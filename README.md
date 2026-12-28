# When is a matched result from another site worth reading? A fixed-budget test on North American soybean trial means

**Ran Baixin** · Technical report · Version 1.0.0 · OpenAI Codex (GPT-6) assisted

[Report and supporting tables](https://doi.org/10.5281/zenodo.25702521) · [Reproduce](REPRODUCE.md) · [Sources and terms](NOTICE.md)

Reconstruct a hidden entry in an existing table. A second site reports the same entry. When is it worth spending part of a fixed budget on that site? We study a reader who can consult a limited number of already published means after harvest.

| Reads | Historical choice | Change in mean squared error on later held-out sites |
|---:|---|---:|
| 3 | Three local peers | 0% |
| 5 | Five local peers | 0% |
| 9 | Seven local peers and two donor reads | −1.93% |
| 15 | Eleven local peers and four donor reads | −4.42% |

The baseline spends the same number of reads locally. If forced to mix at three reads, the reader loses 38.17% against that baseline even though the same estimate gains 7.88% against a single local peer. Choosing target sites uniformly changes the nine-read result to a loss of 0.40%. Cross-group donors also give a small loss at fifteen reads.

## Try the checks

Run `sh reproduce.sh` on Linux with Python 3.12 or 3.14. The default command needs no network or external packages. It checks the released analysis, regenerates the interval decisions, and validates both sides of every regret bound. The [full replay](REPRODUCE.md) also tests the numerical procedure against the cited source.

- [Initial plan and filtering](analysis/PLAN.md) and [historical decision](analysis/FROZEN.md)
- [Empirical results and limitations](analysis/FINDINGS.md) and [interactive budget comparison](analysis/comparison.html), which opens locally in a browser
- [Threshold proof](analysis/PROOF.md) for anonymous, shift-equivariant linear rules
- [Which plan to choose if the moment shifts](checks/DECISIONS.md), a post hoc extension with [39 paired certificates](checks/fixed.csv)
- [Independent rational verifier](checks/verify.py), separate from the optimizers
- [Report source](report/main.typ) and [prior work](analysis/SOURCES.md)

The observations come from Krause and Beavis, [SoyURT 1.0.0](https://doi.org/10.32614/CRAN.package.SoyURT). The values are adjusted trial means. All claims here concern a specified masking distribution. A read is a unit of access to a table. No inference about the returns to added field experiments or the quality of pre-harvest forecasts follows.

## Citation and terms

The report DOI is reserved for this version. If the deposit is still being processed, use the source revision and [CITATION.cff](CITATION.cff). Code is Apache-2.0. Original text and summary material are CC BY 4.0. See [scope and attribution](NOTICE.md). This report has not undergone peer review.
