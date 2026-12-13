# What can we check from published totals?

A statistical companion to Yuqi Li's report *Assessing the reproducibility of a large-scale phylogenetic analysis*.

**4,317 appears twice.** It counts the observations displayed in an earlier group figure and the records used for inference in a later reconstruction. Comparing those two numbers would give a perfect match for the wrong reason.

| Source | Inference records | Displayed observations |
| --- | ---: | ---: |
| [Yang et al. (2025), Figure 1A](https://doi.org/10.1016/j.jinf.2025.106542) | 4,216 | 4,216 |
| Earlier group analysis | 4,320 | 4,317 |
| Current reconstruction | 4,317 | 4,314 |

Comparing inference with inference gives **+2.40%** relative to the paper and **−0.07%** relative to the earlier group analysis. The two local displays differ by only three observations. Their category shares tell a more detailed story.

![Total variation is 0.73% for region and 2.76% for host or source. The largest change is a 2.76 percentage point increase in unknown avian.](results/shifts.svg)

## Reproduce the checks

Use Python 3.10 or newer. The scripts use only the standard library and work offline. From the repository root, run the following commands.

```sh
python reproduce.py --check
python -m unittest -v
```

The first command recalculates the two outputs in memory and returns a nonzero exit status if either differs from the saved version. To regenerate [the numerical results](results/summary.json) and [the chart](results/shifts.svg), run `python reproduce.py` without the flag.

## What each check establishes

| Report location | Inputs | Calculations |
| --- | --- | --- |
| Figure 1 and Section 4 | [Stage totals](data/summary.json) | Compare inference counts against each baseline using its own denominator. |
| Section 6 and Table A1 | [Category counts](data/categories.csv) | Check each column against its display total, then compare normalised distributions. |
| Section 8 and Figure 5 | Reported marginal and joint percentages | Calculate the four disjoint shares and the ratio between two readings of a statistic. |
| Section 9 and Table 3 | CPU minutes, wall minutes and thread count | Calculate average CPU equivalents and utilisation. These figures cannot establish speedup. |

For two distributions, total variation is half the sum of the absolute differences between corresponding shares. [The calculation](reproduce.py) uses exact fractions until the results are formatted. Two lists with identical category shares can contain entirely different observations.

The initial and corrected support rates are rounded inputs. The reported ninefold difference is 47.7 divided by 5.3. This calculation cannot verify how individual nodes were scored. The [tests](test_checks.py) include synthetic examples of disjoint distributions, repeated labels, invalid denominators and impossible overlaps.

## Scope and provenance

The two input files transcribe aggregate values from the report, including the earlier group's chart totals and the author's own summaries. This companion was prepared separately to check those values. It includes no individual records, sequence files, trees, original research scripts or third-party figures. It does not reconstruct the underlying analysis.
