---
summary: ACCESS-rAM3 u-by395 nests (UM v13.5) on 24 to 576 Cascade Lake cores each; text says ~20x (81%) for 2nd nest, ~16x (65%) for 1st; its figure shows less.
status: draft
models: [ACCESS-rAM3]
components: [UM]
platforms: [gadi-cascade-lake]
tags: [scaling, decomposition]
progress: complete
obtained_with:
  - configuration: u-by395/nci_access_ram3@unknown
    model_version: UM v13.5
    note: >-
      The notebook checks the Rose suite out with rosie checkout u-by395/nci_access_ram3 and states no revision
      (cell 4). It states UM v13.5 (cell 14) but no JULES version. The suite is on the Met Office's MOSRS, and
      could not be read.
evidence:
  - https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-rAM3/u-by395/nci_access_ram3.ipynb
revision: ac39fbfd3c2f
date: 2026-09-01
---

# Strong scaling of the ACCESS-rAM3 nests of u-by395

## Question

How do the run times, speedups and parallel efficiencies of the two nests of the
[ACCESS-rAM3](../../../../models/access-ram3.md) Regional Nesting Suite, in its tutorial configuration, change
from half a Cascade Lake node (24 cores) to 12 nodes (576 cores) per nest ([cell 4][nb], [cell 14][nb])? The
repository launched with scaling data for ACCESS-rAM3 ([5426/1](https://forum.access-hive.org.au/t/5426/1)), and
this notebook was announced as updated or replacing a previous one on 2026-09-30
([5426/10](https://forum.access-hive.org.au/t/5426/10)).

## Setup

Cells are numbered from 0, in the order of the [notebook][nb] at `ac39fbf`.

- **Packages** ([cell 3][nb]): only access.profiling is recorded, at 0.1
  ([v0.1](https://github.com/ACCESS-NRI/access-profiling/tree/v0.1), 2026-09-01).
- **Configuration**: the Rose suite `u-by395/nci_access_ram3`, the "Regional Nesting Suite forecast
  configuration", checked out from the Met Office's MOSRS with `rosie checkout u-by395/nci_access_ram3`
  "instead of `u-dg768`", with `rose-suite.conf.tutorial` as its rose-suite.conf ([cell 4][nb]). No revision is
  stated, and the suite could not be read for this page. The notebook gives the model as the
  [UM](../../../../components/um.md), v13.5 ([cell 14][nb]). "This configuration has two levels of nesting each
  with 450 by 450 grid cells": the first at 0.11 degrees, the second at 0.0198 degrees, so that the second
  "requires approximately 5.6 times as many time-steps for the same in-simulation run-time"; and the second nest
  "explicitly resolves advection whereas this is parameterized in the first level nest" ([cell 14][nb]). Cylc Rose
  runs the two nests "alongside tasks that negotiate the interaction between the nests" ([cell 14][nb]). The setup
  loads `cylc7` ([cell 4][nb]).
- **Changes to the suite** ([cell 8][nb]): the layouts of both nests, `rg01_rs01_m01_nproc` and
  `rg01_rs02_m01_nproc`, go from `18,16` to the layout of each size; `CRUN_LEN` and `CYCLE_INT_HR` go from 1 to
  6; the UM's `ltimer` is turned on, to "print timers for parsing"; and the walltime in
  `site/nci-gadi/suite-adds.rc` goes from `3600` to `6:0:0`.
- **Sizes**: 0.5, 1, 2, 3, 6 and 12 nodes of 48 cores, 24 to 576 cores per nest, on the `normal` queue
  ([cell 8][nb], [cell 14][nb]; see [Gadi](../../../../platforms/gadi.md)). "By default, the u-by395/access-ram3
  tutorial configuration uses 288 cores (6 nodes)", and "The upper limit of 12 nodes was due to limitations on
  the number of processes in the latitude direction of the domain for this configuration" ([cell 14][nb]).
  `ncpus` "represents the number of CPU cores used at each nesting level" ([cell 14][nb]); access-profiling reads
  it as the product of the first nest's layout ([cell 6][nb];
  [cylc_manager.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.1/src/access/profiling/cylc_manager.py#L42-L61)).
- **Decomposition** ([cell 8][nb]): for each size, both nests get the same layout, taken from those that
  `find_layouts_with_maxncore` returns for that many cores, with an even number of processes in x and at least
  as many in x as in y
  ([layout_config.py](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.1/src/access/config/layout_config.py#L133-L137)),
  choosing the one that leaves the smallest remainder modulo 48 ("choose the layout
  that minimizes waste"). The layouts chosen are not printed, as all the results were found archived.
- **Run length**: "6 hours of in-simulation time, which is representative of a typical chunk size used in
  practice" ([cell 14][nb]), instead of the default 1 hour ([cell 4][nb]).
- **Repeats**: one run per size: each size is one experiment ([cell 8][nb]).
- **Regions read**: `Lismore_d1100_GAL9_um_fcst_000_cycle20220226T0000Z` ("First level nest") and
  `Lismore_d0198_RAL3P3_um_fcst_000_cycle20220226T0000Z` ("Second level nest") of the `cylc_tasks` component, as
  `tmax` ([cell 13][nb]). access-profiling takes each from the Cylc suite database, as the time between the start
  and the exit of the task's job
  ([cylc_parser.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.1/src/access/profiling/cylc_parser.py#L70-L125);
  [log formats](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md)).
  The tasks between the nests are not read. Speedup and efficiency are relative to 24 cores ([cell 14][nb]).
- **Date**: the notebook does not state when the runs were made. The `date` is that of the last commit that
  changed the notebook (`53104a5`, "use latest access-profiling in rAM3 notebook (#16)"); the experiments already
  existed then ("Found archived result - skipping.", [cell 8][nb]).

## Results

Time of each size ([cell 13][nb]):

| ncpus (per nest) | 24 | 48 | 96 | 144 | 288 | 576 |
|---|---|---|---|---|---|---|
| First level nest (s) | 2331.00 | 1362.00 | 725.00 | 504.00 | 277.00 | 173.00 |
| Second level nest (s) | 7281.00 | 3623.00 | 1873.00 | 1297.00 | 672.00 | 394.00 |

The notebook's reading ([cell 14][nb]): relative to 24 cores, the second-level nest reaches "a speedup of
approximately 20x at 576 cores (12 cascadelake nodes)", an efficiency of approximately 81%; "For the first-level
nest, the speedup is approximately 16x corresponding to an efficiency of approx. 65%."

The figure of [cell 13][nb] does not show these values: at 576 cores, its speedup and efficiency curves of both
nests lie below them. The text is unchanged since the first revision, whose timings differ from these and whose
figure agrees with the text (see [Revisions](#revisions)).

## Summary

The notebook's own conclusions ([cell 14][nb]), for `u-by395/nci_access_ram3` with UM v13.5 on Cascade Lake:

- The second-level nest, the more expensive, speeds up about 20x at 576 cores relative to 24 cores, an
  efficiency of about 81%.
- The first-level nest speeds up about 16x, an efficiency of about 65%.
- The notebook attributes the differences in runtime and scaling efficiency "to the second-level nest having
  more timesteps and resolving advection explicitly".

Caveats: the current figure does not match these numbers (see [Results](#results)); one run per size; the
suite's revision is not stated. Findings drawn from this study are listed under
[ACCESS-rAM3 findings](../../../../INDEX.md#findings-access-ram3).

## Revisions

The content described above is from `53104a5` (2026-09-01), "use latest access-profiling in rAM3 notebook (#16)"
("use latest access-profiling", "use correct archive dir and capture plot return", "only add new exp if archive
not picked up", "skip exp copy if archive exists", "add access.profiling pkg ver to notebook"). It registers the
archived runs and reads them from there; its timings differ from those of the earlier revision, and its text is
unchanged.

- [`250a570`](https://github.com/ACCESS-NRI/access-model-scaling/blob/250a570cf8e979d7a7888ddb72e563b5b40e5bea/ACCESS-rAM3/u-by395/nci_access_ram3.ipynb)
  (2025-11-20), "Renamed files and changed directory structure.": it moved `ram3.ipynb`, unchanged since
  [`ff5c724`](https://github.com/ACCESS-NRI/access-model-scaling/blob/ff5c724637b891787c44f1646da4264d288018f6/ram3.ipynb)
  (2025-10-24, "Add rAM3 nb using tutorial case"), to its current path. It records no package versions and read
  the runs from `~/cylc-run` (cell 5). It has the same suite, sizes, changes and text. Its timings at 24, 48, 96,
  144, 288 and 576 cores were 2651.00, 1375.00, 732.00, 500.00, 273.00 and 168.00 s for the first nest, and
  7320.00, 3652.00, 1893.00, 1287.00, 665.00 and 369.00 s for the second (cell 6).

## Open questions

- Which numbers hold: the text's speedups and efficiencies, or the current timings and figure. Whether the runs
  were made again, or other runs were read, when the timings changed in `53104a5` is not stated.
- The suite's revision and its JULES version are not stated; the suite, on MOSRS, could not be read.
- The causes given for the different scaling of the nests (more time steps, advection resolved explicitly) are
  not measured; the notebook turns on the UM's timers but shows none.
- What limits the processes in the latitude direction, and so the sizes above 12 nodes, is not stated.
- Run-to-run variability is not measured (see
  [run-to-run variability](../../../../methodology/run-to-run-variability.md)).

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-rAM3/u-by395/nci_access_ram3.ipynb
