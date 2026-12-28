# When is a matched result from another site worth reading?

**A fixed-budget test on North American soybean trial means**  
Ran Baixin with OpenAI Codex (GPT-6)

How much is a second site worth when every reported mean costs one read? An allocation fixed using an older region lowered mean squared error by 4.42% with fifteen reads on a new region and period. A nine-read gain reversed when each target site received equal weight. For pairs crossing the two regions, the historical rule had no advantage at any tested budget.

[Read the technical note](FINDINGS.md) · [Explore the chart](comparison.html) · [Check the mathematical argument](PROOF.md) · [Review source conditions](SOURCES.md)

These are post-harvest masking exercises on a published table. The local plan and historical decisions were recorded before evaluating the later years. The weight and sensitivity extensions are marked separately. No registration, peer review or prospective forecast is claimed.

## Quick check without input data

Use a regular CPython installation with its standard library. The supported replay environments are CPython 3.12 and 3.14 on Linux. No additional packages, credentials or external services are used by the scripts. From this directory, run

    python3 -IB run.py

This verifies the file and stage digests, checks arithmetic relations among published quantities and regenerates the chart in memory. The bundled SHA-256 list checks consistency against this copy. An independent reference to a specific release is needed to authenticate it. Open [comparison.html](comparison.html) locally in a browser for an offline view. Radio buttons select the panel and a table expands below the chart.

## Recompute from the source

Read [the attribution and permission notes](SOURCES.md) first. The only input is the published SoyURT 1.0.0 table from Krause and Beavis. Raw records are deliberately excluded. Obtain [the exported CSV](https://cran.r-universe.dev/SoyURT/data/pheno/csv) separately. This example keeps it outside the analysis directory and fails if that input directory already exists.

    (
      set -e
      umask 077
      mkdir ../soyurt-input
      curl -q --fail --location --output ../soyurt-input/trials.csv https://cran.r-universe.dev/SoyURT/data/pheno/csv
      python3 -IB run.py --input ../soyurt-input/trials.csv
    )

Alternatively run the final command with the path to an existing local copy. No download occurs inside Python. The expected file is 4,161,075 bytes with SHA-256

    265ee12e12835d481f5721c2915d4d11bb59454cefefe386c3a5821167e25997

Even a change in CSV formatting triggers rejection. Keep the original bytes. Do not change the pin to force an unsupported replay. The scripts write no raw records or trial-specific outputs. Run without optimization because arithmetic checks require Python assertions.

Full replay reconstructs all 15 analysis tables, including the calibration table. It reruns the fixed design and post hoc analyses serially. [The second implementation](check.py) independently constructs the panels, computes moments by pairwise differences and solves the constrained coefficient problems on individual observed roles. It evaluates 993,408 squared errors directly on all 92 prime-sized common rosters of the primary panel using pairwise-balanced permutations. It also checks the distinct input counts, support overlap, orientation extremes, wider target frame, calibration and test omissions, and adverse weight brackets. It does not import the study implementation. This is a computational cross-check by the same research collaboration.

## Reading the tables

All risk ratios are dimensionless, with 1 indicating parity. Ratios use the all-local rule at the same budget unless explicitly marked. The interactive chart plots improvements as 100 times one minus each ratio. The technical note labels changes in MSE using the opposite sign.

| Records | What to check |
|---|---|
| [Plan](PLAN.md), [frozen action](FROZEN.md), [stage digests](stages.csv) | Local chronology. The extension files describe choices made after scoring. |
| [Calibration](calibration.csv) | n local peers, m of these also consulted remotely, plus one remote target. Coefficients a, u and b apply to the matched local, other local and remote contrast respectively. The threshold column is **squared**. The ratio column forces a mixed action. |
| [Filter](filter.csv), [support](support.csv) | Counts are sequential exclusions. Pairs are occurrences within sheets. Cell counts site-years. Links counts distinct site-year-entry records. Matched repetitions sum common roster lengths over pair occurrences. |
| [Evaluation](evaluation.csv) | The conditional mixed action differs from the historical policy when the policy stays local. The matched-peers rule matches all local peers. Its unit variant sets its donor coefficient to one. Only paired_vs_cheap uses a cheaper local denominator. Regret divides excess MSE over hindsight by all-local MSE. |
| [Years](years.csv), [sensitivity](sensitivity.csv), [omissions](deletion.csv) | Primary E–E. Comparisons are conditional on the represented subsets. Single-block omissions use forced mixed actions. Unit variance normalizes both MSEs within pair before aggregation. |
| [Expanded](expanded.csv) | Broader eligible targets and local peer frame. The standardized mixed change and local frame change sum to the overall mixed ratio minus one. |
| [Roles](roles.csv), [orientation](orientation.csv), [budgets](frontier.csv) | [Post hoc role comparisons](ROLE.md). Orientation changes use the original local denominator. The budget sweep reports the **unsquared** oracle threshold and sets the remote peer count to zero when local is chosen. |
| [Refits](refit.csv) | [Post hoc calibration deletions](REFIT.md). Choices give remote peer count and frequency. Zero means all-local. |
| [Shared weights](shared.csv), [joint omissions](cross-deletion.csv) | [Post hoc shared blocks](DEPENDENCE.md). Bounds are open at strictly_above and closed at at_most. NA records no tie through four. Omissions use the rebuilt hierarchy. These tables refer to forced mixed actions. |
| [Concentration](concentration.csv) | Post hoc marginal draw and local-loss shares by grouping. Inverse HHI is the reciprocal sum of squared shares, a concentration statistic. |

The demonstration's code uses [Apache-2.0](LICENSE). Original documentation and aggregate results use [CC BY 4.0](LICENSE-DOCUMENTATION). See [NOTICE](NOTICE) for the source and collaboration credits. Package attribution and upstream report conditions remain separate.

## Release note added after analysis

This public copy omits geographic names. The five evaluation units have zero-based indices 1, 2, 4, 8 and 9 in the sorted list of distinct administrative suffixes in the pinned input. The split, coefficients, sample, data tables and calculations are unchanged. The original timestamps and digests of PLAN.md and core.py in stages.csv refer to the local originals. SHA256SUMS verifies this distribution. The local plan is not a public preregistration.
