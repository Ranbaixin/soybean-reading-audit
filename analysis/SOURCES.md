# Provenance, permissions and prior work

## One statistical data source

Matheus Dalsente Krause and William Dale Beavis, [SoyURT version 1.0.0](https://cran.r-project.org/package=SoyURT), published 13 June 2022, [package DOI](https://doi.org/10.32614/CRAN.package.SoyURT). We used the single published yield-mean table through [the CSV endpoint](https://cran.r-universe.dev/SoyURT/data/pheno/csv). The [reference manual](https://cran.r-universe.dev/SoyURT/doc/manual.html) describes the entry means, trial names, locations, years and adjustment to 13 percent moisture. The original scale is bushels per acre. Our reported risk comparisons are dimensionless. Credit to the researchers, the [USDA Agricultural Research Service Northern Region Uniform Soybean Tests](https://www.ars.usda.gov/midwest-area/west-lafayette-in/crop-production-and-pest-control-research/docs/uniform-soybean-tests-northern-region/) and the cooperating institutions in the United States and Canada.

Retrieved 28 December 2026 UTC. The computational input was 4,161,075 bytes. Its SHA-256 is `265ee12e12835d481f5721c2915d4d11bb59454cefefe386c3a5821167e25997`. The endpoint serves a generated CSV, so the scripts stop on any byte change. The package source, the upstream reports and the CSV are different artifacts.

The [source study](https://doi.org/10.1002/agj2.70023) names SoyURT as a data release and describes exclusion of trials with low reliability or high coefficients of variation and of some low observations. It also describes multistage adjustment. The package offers estimated means. Earlier adjustments can link reported entries even within a single nominal trial. Hiding a reported value later cannot undo that linkage. We examine reconstruction of the released table, with neither raw plot prediction nor guarantees about the original data-processing chronology. We apply no new outcome thresholds.

## Separate rights and publication scope

The data package's [CRAN record](https://cran.r-project.org/package=SoyURT) and the [R-universe manual](https://cran.r-universe.dev/SoyURT/doc/manual.html) list [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [CRAN readme](https://cran.r-project.org/web/packages/SoyURT/readme/README.html) describes a data release. Our changes consist of filtering records, matching anonymous identifiers, creating validation partitions and computing normalized statistical comparisons. No endorsement is implied.

Individual cooperative progress reports contain a separate notice about obtaining permission before republishing statements or data, for example the introductions to the [1999 report](https://www.ars.usda.gov/ARSUserFiles/50200500/ust/1999.pdf#page=5) and the [2013 report](https://www.ars.usda.gov/ARSUserFiles/50200500/UST/2013.PDF#page=10). The package license does not establish blanket rights over those reports. This study uses the published research package. Its accompanying material reproduces no underlying report text, data tables, individual means, locations, entry identities, raw files or assignment lists. It provides attribution and shares only original analysis, code and aggregate diagnostics. Anyone contemplating redistribution of original material should resolve the corresponding permissions separately.

## Closest comparisons

| Prior work | Question and relation to this study |
|---|---|
| [Krause et al., Agronomy Journal](https://doi.org/10.1002/agj2.70023) | The same underlying network was used to analyze environmental variation and group locations. Our question concerns a fixed number of anonymous table reads to reconstruct a masked cell at a particular site. These are alternative analyses of the source material. |
| [Historical trial modeling](https://doi.org/10.1007/s00122-023-04470-3) | Published work explicitly uses the same package and trial stages for a different longitudinal estimand. The rows are neither novel observations nor an independent replication of the package's own provenance. |
| [Missingness in multi-environment trials](https://doi.org/10.1002/csc2.20621) and [multisite trial methods](https://www.agronomysociety.org.nz/files/2001_2._Analysing_multi-site_variety_trials_I.pdf) | Unbalanced support and combining sites have established statistical treatments. Here archive survival, roster matching and simulated uniform masking are kept distinct. |
| [Sparse testing and shared candidates](https://doi.org/10.1002/tpg2.20150) and [overlap under fixed budgets](https://doi.org/10.1002/tpg2.20558) | Fixed resources, common entries and overlap are established concerns. Those designs operate at the experiment level. Our unit of cost is reading an already available mean, without assumptions about planting or measurement costs. |
| [Optimization of approximate control variates](https://www.sciencedirect.com/science/article/pii/S0021999121007774) | Optimal linear weighting and sample overlap under cost constraints have a broader literature. This analysis specializes to a hidden cell with a potential matching observation, two site offsets and a finite matched roster. The anonymous-role restriction is important to the sharp threshold. |

This is a selective literature comparison. It supports the motivation and the distinctions above. No priority claim is made for control variates, sparse allocation, matrix inversion or the specific algebraic threshold.

The earlier European study in this research program used historical residuals and checked which site and year supplied other entries. This separate North American analysis estimates no European parameters, includes a matched observation of the masked identity at another site, pays for all participating means, and applies a decision fixed in an older region. It is an external investigation of measurement value. It does not reproduce the exact European endpoint.

## Local chronology

[The stage record](stages.csv) lists local timestamps and digests. These timestamps do not constitute an externally witnessed registration. Trial coverage was visible before the plan was recorded. The calibrated actions were saved separately before scoring. The first output attempt stopped on a repeated column name in the support table, which was corrected before any evaluation table was produced. The [weighting analysis](ROLE.md), [training deletions](REFIT.md) and [joint weighting analysis](DEPENDENCE.md) were added after the initial results. Concentration summaries and the chart were also prepared after scoring.
