# Can soil explain the taste of Finnish vegetables?

[Evaluation](../../EVALUATION.md) · [Reading notes](../../yapital/research/sources.py) · [Audit data](../../yapital/data/finland.json)

This historical experiment used seven curated works and 29 indexed passages. Its retrieval unit combined a finding with its limits. A narrow question made errors easy to inspect. Did a particular study establish where a crop was grown? Did researchers measure sugar or run a sensory panel?

The clearest positive example came from [Evers](https://doi.org/10.23986/afsci.72359). Carrots with similar sugar content received different taste ratings in southern Finland. The evidence described those ratings as indicative. The research draft preserved both details.

The most useful failure was geographic. A [soil trial](https://doi.org/10.1002/jsfa.5548) supported a result about peat-grown carrots. Framing that result as an answer about Finland implied a location the retrieved note did not establish. The audit counted that slide as mixed.

| Draft and slide | Assessment |
|---|---|
| Baseline 1.2–1.3 | Missing evidence for the daylight mechanism and its extension to carrot sugar. |
| Baseline 2.2–2.4 | Two mechanism gaps. [Pietola](https://doi.org/10.23986/afsci.72611) covers the soil comparison in 2.4. |
| Baseline 3.2–3.3 | No tomato ripeness or label-bias trial in the notes. |
| Research 1.2–1.3 | Mixed geography, then a supported comparison of variety and year. |
| Research 2.2–2.3 | Both the Evers result and its qualification were covered. |
| Research 3.2–3.4 | The [Norwegian panel](https://doi.org/10.1016/S0963-9969%2898%2900027-1) and [swede trial](https://doi.org/10.1016/j.foodchem.2015.09.049) support the site and temperature comparisons. |

## Rebuild the bibliography

After [installing the semantic extra and encoder](../../README.md), run `python -m yapital collect`. This contacts Crossref and the Finnish Natural Resources Institute repository. It validates allowlisted records, caches responses locally, deduplicates by DOI and compares keyword and vector rankings over the notes. Publisher metadata may have changed. Keep downloaded responses local.

V2 now searches only the material the writer provides for that request. A passage ID and an exact quote make a claim inspectable. The geography error shows why the final judgment belongs to the reader.
