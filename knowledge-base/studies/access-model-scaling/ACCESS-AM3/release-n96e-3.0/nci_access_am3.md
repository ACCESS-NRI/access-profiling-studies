---
summary: ACCESS-AM3 n96e-3.0 (UM v13.8) on 24 to 1152 Cascade Lake cores gives about 19x speedup at 1152 cores (40% efficiency); production uses 576 cores at ~66%.
status: draft
models: [ACCESS-AM3]
components: [UM]
platforms: [gadi-cascade-lake]
tags: [scaling, decomposition, halo-exchange, io]
progress: complete
obtained_with:
  - configuration: ACCESS-NRI/access-am3-configs@release-n96e-3.0
    model_version: UM v13.8, JULES vn7.8   # UM from the notebook (cell 15); both from forum 5446/5, release n96e-3.0
evidence:
  - https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n96e-3.0/nci_access_am3.ipynb
revision: ac39fbfd3c2f
date: 2026-09-09
---

# Strong scaling of ACCESS-AM3 n96e-3.0

## Question

How do the run time, speedup and parallel efficiency of the [ACCESS-AM3](../../../../models/access-am3.md)
n96e configuration v3.0, a global atmosphere run by the [UM](../../../../components/um.md), change from half a
Cascade Lake node (24 cores) to 24 nodes (1152 cores) ([cell 5][nb], [cell 15][nb])? ACCESS-NRI planned scaling
data for this released configuration for the NCMAS 2027 applications
([5426/9](https://forum.access-hive.org.au/t/5426/9)), and announced it as new on 2026-09-30
([5426/10](https://forum.access-hive.org.au/t/5426/10)).

## Setup

Cells are numbered from 0, in the order of the [notebook][nb] at `ac39fbf`.

- **Packages** ([cell 3][nb]): only access.profiling is recorded, at 0.2.dev18+g365cebc4d, a development version
  at commit
  [`365cebc`](https://github.com/ACCESS-NRI/access-profiling/commit/365cebc4d411767b59ea9f717e6313e64bf9519b)
  (2026-09-09).
- **Configuration**: the tag `release-n96e-3.0` of access-am3-configs, cloned from GitHub instead of a Met Office
  SVN repository ([cell 5][nb], [cell 7][nb]). "At the time of writing, the `access-am3-configs` repository is
  private" ([cell 5][nb]), and it could not be read for this page. When an earlier revision of the notebook cloned
  the tag, git checked out commit `43f3f9de23d045302aea03508e3d821f1934bcba`
  ([`6c6db6c`, cell 7](https://github.com/ACCESS-NRI/access-model-scaling/blob/6c6db6cec0ece5c83f1703fa828a69830906fe8a/ACCESS-AM3/release-n96e-3.0/nci_access_am3.ipynb)).
  The configuration is a global atmosphere at N96 resolution, "a 192 by 144 grid in longitude and latitude, with
  85 vertical levels", run with UM v13.8 ([cell 15][nb]). The AM3 release notes for "n96e-3.0" give UM v13.8 and
  JULES vn7.8 ([5446/5](https://forum.access-hive.org.au/t/5446/5)). The setup loads `cylc7` ([cell 5][nb]).
- **Changes to the suite** ([cell 9][nb]): in rose-suite.conf, `MAIN_ATM_PROCX` and `MAIN_ATM_PROCY` go from 24
  to the layout of each size, `EXPT_RUNLEN` from `'P12M'` to `'P1M'`, `MAIN_CLOCK` from `'PT1H10M'` to
  `'PT24H00M'` and `NETCDF_PP` from `true` to `false`; `per_cpu` of the `pbs_mem` macro in `site/nci_gadi.rc`
  goes from 2 to 4, to "ensure there's enough memory for 24-core case"; and the UM's `ltimer` is turned on, to
  "print timers for parsing".
- **Sizes**: 0.5, 1, 2, 3, 6, 12 and 24 nodes of 48 cores, on the `normal` queue ([cell 9][nb], [cell 15][nb];
  see [Gadi](../../../../platforms/gadi.md)). The UM uses neither OpenMP threads nor its IO server
  ([cell 15][nb]).
- **Decomposition** ([cell 9][nb]): for each size, the UM's layout is taken from those that
  `find_layouts_with_maxncore` returns for that many cores, with an even number of processes in x and at least
  as many in x as in y
  ([layout_config.py](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.2/src/access/config/layout_config.py#L78-L81)),
  choosing the one that leaves the smallest remainder of cores modulo 48 ("choose the
  layout that minimizes waste"). The layouts chosen are not printed, as all the results were found archived. In
  production, the layout is 24 by 24 processes, 576 cores ([cell 15][nb]).
- **Run length**: "1 month of in-simulation time (reduced from the 12-month default)" ([cell 15][nb]), as set
  by `EXPT_RUNLEN` ([cell 9][nb]). The introduction says instead that a "Single 1h chunk of in-simulation time is
  used (rather than 12h that comes by default)" ([cell 5][nb]).
- **Repeats**: one run per size: each size is one experiment ([cell 9][nb]).
- **Region read**: `atmos_main_cycle19820101T0000Z` of the `cylc_tasks` component, as `tmax`, relabelled "UM"
  ([cell 14][nb]). access-profiling takes it from the Cylc suite database, as the time between the start and the
  exit of the task's job
  ([cylc_parser.py](https://github.com/ACCESS-NRI/access-profiling/blob/365cebc4d411767b59ea9f717e6313e64bf9519b/src/access/profiling/cylc_parser.py#L70-L125);
  [log formats](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md)).
  The notebook: "The timings reported only reflect the time taken for the model to execute (`atmos_main`), and
  excludes any pre- and post-processing steps" ([cell 15][nb]). The cores are those of the UM's layout, read from
  each experiment's configuration
  ([cylc_manager.py](https://github.com/ACCESS-NRI/access-profiling/blob/365cebc4d411767b59ea9f717e6313e64bf9519b/src/access/profiling/cylc_manager.py#L67-L75)).
  Speedup and efficiency are relative to 24 cores ([cell 15][nb]).
- **Date**: the notebook does not state when the runs were made. The `date` is that of the last commit that
  changed the notebook (`fd8f162`, "# cores for xlabel"); the experiments already existed then ("Found archived
  result - skipping.", [cell 9][nb]).

## Results

Time of each size ([cell 14][nb]):

| # cores | 24 | 48 | 96 | 144 | 288 | 576 | 1152 |
|---|---|---|---|---|---|---|---|
| UM, `atmos_main` (s) | 19770.00 | 10042.00 | 5133.00 | 3537.00 | 2135.00 | 1256.00 | 1030.00 |

The notebook's reading ([cell 15][nb]): "When compared to the base value of 24 CPU cores, we achieve a speedup of
approximately 19x at 1152 cores (24 Cascade Lake nodes) - representing an efficiency of approximately 40%.
Efficiency degrades steadily with core count, from around 98% at 48 cores down to 40% at 1152 cores."

## Summary

The notebook's own conclusions ([cell 15][nb]), for `release-n96e-3.0` with UM v13.8 on Cascade Lake:

- About 19x speedup at 1152 cores relative to 24 cores, an efficiency of about 40%.
- "At N96 resolution the global grid is only 192 by 144 points, so at 1152 cores each processor owns only around
  24 grid columns. This results in communication due to halo exchanges increasingly dominating as a proportion of
  total runtime."
- The production layout of 24 by 24 processes, 576 cores, corresponds "to an approximate speedup of 15.7x,
  relative to 24 cores (efficiency of ~66%)".
- OpenMP threading and the UM IO server are not used; "Despite this, IO takes, at most, 5% of the total runtime
  in these tests."

Caveats: one run per size; the notebook shows no timers for the halo exchanges or the IO it describes. Findings
drawn from this study are listed under [ACCESS-AM3 findings](../../../../INDEX.md#findings-access-am3).

## Revisions

- [`6c6db6c`](https://github.com/ACCESS-NRI/access-model-scaling/blob/6c6db6cec0ece5c83f1703fa828a69830906fe8a/ACCESS-AM3/release-n96e-3.0/nci_access_am3.ipynb)
  (2026-09-09), "put files into shared dirs": access.profiling 0.2.dev8+gaf94eebf4; the same tag, timings and
  text, its x axis labelled `ncpus`. It moved the clone and the runs to shared directories, and read
  the runs with `AM3Profiling` instead of `RAM3Profiling`. `fd8f162` then labelled the x axis "# cores" and
  recorded access.profiling 0.2.dev18+g365cebc4d.
- [`212c1de`](https://github.com/ACCESS-NRI/access-model-scaling/blob/212c1de1ca3683ed5b6a238f6ebd379ed861d9c1/ACCESS-AM3/release-n96e-3.0/nci_access_am3.ipynb)
  (2026-09-09), "add ACCESS-AM3 notebooks": access.profiling 0.2.dev2+g6cf15c30c; the same tag and timings. Its
  text named the repository `access-ram-configs` and had no paragraph on the production layout.

## Open questions

- Which run length the archived runs used: 1 month ([cell 9][nb], [cell 15][nb]) or the "Single 1h chunk" of
  [cell 5][nb].
- The cause given for the drop in efficiency (halo exchanges) and the share of IO ("at most, 5%") are stated
  without timers in the notebook, although it turns on the UM's timers.
- The layouts of the sizes other than production's 24 by 24 are not shown.
- access-am3-configs is private: the configuration, and what the tag points to now, could not be checked.
- OpenMP threading and the UM IO server are not tested ([cell 15][nb]).
- Run-to-run variability is not measured (see
  [run-to-run variability](../../../../methodology/run-to-run-variability.md)).

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n96e-3.0/nci_access_am3.ipynb
