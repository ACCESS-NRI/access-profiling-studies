---
summary: ACCESS-AM3 n512e-1.0 (UM v13.8) on 576 to 4704 Cascade Lake cores gives about 6.9x speedup at 4704 cores (84%), after almost 120% efficiency at 1248.
status: draft
models: [ACCESS-AM3]
components: [UM]
platforms: [gadi-cascade-lake]
tags: [scaling, decomposition, threading, io]
progress: complete
obtained_with:
  - configuration: ACCESS-NRI/access-am3-configs@release-n512e-1.0
    model_version: UM v13.8, JULES unknown
    note: >-
      The notebook states UM v13.8 (cell 16) but no JULES version. The AM3 release notes (forum 5446/5) name the
      release n512e-aeroclim-1.0, not release-n512e-1.0, so their versions are not used. access-am3-configs is
      private, so the suite could not be read.
evidence:
  - https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n512e-1.0/nci_access_am3.ipynb
revision: ac39fbfd3c2f
date: 2026-09-09
---

# Strong scaling of ACCESS-AM3 n512e-1.0

## Question

How do the run time, speedup and parallel efficiency of the [ACCESS-AM3](../../../../models/access-am3.md)
n512e configuration v1.0, a global atmosphere run by the [UM](../../../../components/um.md) with OpenMP threads
and an IO server, change from 12 to 98 Cascade Lake nodes (576 to 4704 cores) ([cell 5][nb], [cell 16][nb])?
ACCESS-NRI planned scaling data for the "n512e-aeroclim configuration v1.0" for the NCMAS 2027 applications
([5426/9](https://forum.access-hive.org.au/t/5426/9)), and announced `release-n512e-1.0/nci_access_am3` as new on
2026-09-30 ([5426/10](https://forum.access-hive.org.au/t/5426/10)).

## Setup

Cells are numbered from 0, in the order of the [notebook][nb] at `ac39fbf`.

- **Packages** ([cell 3][nb]): only access.profiling is recorded, at 0.2.dev18+g365cebc4d, a development version
  at commit
  [`365cebc`](https://github.com/ACCESS-NRI/access-profiling/commit/365cebc4d411767b59ea9f717e6313e64bf9519b)
  (2026-09-09).
- **Configuration**: the tag `release-n512e-1.0` of access-am3-configs ([cell 5][nb], [cell 7][nb]). The
  repository is private
  ([n96e notebook, cell 5](https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n96e-3.0/nci_access_am3.ipynb)),
  and it could not be read for this page. When an earlier revision of the notebook cloned
  the tag, git checked out commit `28b48c13deb3fc1b0afb1ea6548c1416dbe4ecc9`
  ([`6c6db6c`, cell 7](https://github.com/ACCESS-NRI/access-model-scaling/blob/6c6db6cec0ece5c83f1703fa828a69830906fe8a/ACCESS-AM3/release-n512e-1.0/nci_access_am3.ipynb)).
  The configuration is a global atmosphere at N512 resolution, "a 1024 by 768 grid in longitude and latitude",
  run with UM v13.8 ([cell 16][nb]). The setup loads `cylc7` ([cell 5][nb]).
- **Changes to the suite** ([cell 9][nb]): in rose-suite.conf, `MAIN_ATM_PROCX` and `MAIN_ATM_PROCY` go from 36
  to the layout of each size, `MAIN_CLOCK` from `'PT3H30M'` to `'PT5H00M'`, `EXPT_RUNLEN` and `EXPT_RESUB` from
  `'P1M'` to `'P1W'`, and `NETCDF_PP` from `true` to `false`; `per_cpu` of the `pbs_mem` macro in
  `site/nci_gadi.rc` goes from 2 to 4, to "ensure there's enough memory for the smaller-node cases"; and the UM's
  `ltimer` is turned on, to "print timers for parsing".
- **Threads and IO server** ([cell 14][nb], [cell 16][nb]): each process runs 2 OpenMP threads
  (`MAIN_OMPTHR_ATM=2`), and 48 more MPI ranks form the UM's IO server (`MAIN_IOS_NPROC=48`). "Those IO server
  ranks are threaded in exactly the same way as the atmosphere ranks: the launcher is invoked with
  `--map-by node:PE=2`", and they "are interleaved among the atmosphere ranks by the UM rather than being placed
  on nodes of their own". The cores of a run are therefore
  `(MAIN_ATM_PROCX * MAIN_ATM_PROCY + MAIN_IOS_NPROC) * MAIN_OMPTHR_ATM`, "which is what the `pbs_cpus` macro in
  `site/nci_gadi.rc` requests from PBS and what `ncpus` reports in the figure".
- **Sizes**: from "12 nodes (240 atmosphere ranks + 48 IO server ranks, so `(240 + 48) * 2 = 576` cores)" to
  "98 nodes (2304 atmosphere ranks + 48 IO server ranks, so `(2304 + 48) * 2 = 4704` cores)", on the `normal`
  queue ([cell 16][nb]; see [Gadi](../../../../platforms/gadi.md)). The experiments are named after their
  atmosphere ranks: 240, 288, 576, 1152, 1296 and 2304 ([cell 9][nb], [cell 16][nb]). The 12-node case is the
  reference, "as it is the smallest number of nodes that can run the problem" ([cell 16][nb]).
- **Decomposition** ([cell 9][nb]): for each size, the UM's layout is taken from those that
  `find_layouts_with_maxncore` returns for that many atmosphere ranks, with an even number of processes in x and
  at least as many in x as in y
  ([layout_config.py](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.2/src/access/config/layout_config.py#L78-L81)),
  choosing the one that leaves the smallest remainder modulo 48 ("choose the layout
  that minimizes waste"). The layouts chosen are not printed, as all the results were found archived. In
  production, the layout is 36 by 36 processes ([cell 16][nb]).
- **Run length**: "1 week of in-simulation time (reduced from the 1 month default)" ([cell 16][nb]; also
  [cell 5][nb] and the `EXPT_RUNLEN` of [cell 9][nb]).
- **Repeats**: one run per size: each size is one experiment ([cell 9][nb]).
- **Region read**: `atmos_main_cycle20070101T0000Z` of the `cylc_tasks` component, as `tmax`, relabelled "UM"
  ([cell 15][nb]). access-profiling takes it from the Cylc suite database, as the time between the start and the
  exit of the task's job
  ([cylc_parser.py](https://github.com/ACCESS-NRI/access-profiling/blob/365cebc4d411767b59ea9f717e6313e64bf9519b/src/access/profiling/cylc_parser.py#L70-L125);
  [log formats](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md)).
  The notebook: "The timings reported only reflect the time taken for the model to execute (`atmos_main`), and
  excludes any pre- and post-processing steps" ([cell 16][nb]). Speedup and efficiency are relative to 576 cores
  ([cell 16][nb]).
- **Date**: the notebook does not state when the runs were made. The `date` is that of the last commit that
  changed the notebook (`fd8f162`, "# cores for xlabel"); the experiments already existed then ("Found archived
  result - skipping.", [cell 9][nb]).

## Results

Time of each size ([cell 15][nb]):

| # cores | 576 | 672 | 1248 | 2400 | 2688 | 4704 |
|---|---|---|---|---|---|---|
| UM, `atmos_main` (s) | 14189.00 | 12005.00 | 5566.00 | 2983.00 | 2820.00 | 2066.00 |

The notebook's reading ([cell 16][nb]): "When compared to the base value of 576 CPU cores (12 Cascade Lake
nodes), we achieve a speedup of approximately 6.9x at 4704 cores (98 Cascade Lake nodes) - representing an
efficiency of approximately 84%."

## Summary

The notebook's own conclusions ([cell 16][nb]), for `release-n512e-1.0` with UM v13.8 on Cascade Lake:

- "Efficiency initially increases to almost 120% at 1248 cores, likely due to improved cache reuse as the number
  of columns per core decreases."
- "Eventually, the communication time begins to dominate, resulting in a final 84% scaling efficiency", with a
  speedup of about 6.9x at 4704 cores.
- The production layout, "`(36*36 + 48) * 2 = 2688` CPU cores (56 Cascade Lake nodes)", corresponds to "an
  approximate speedup of 5.0x relative to 576 cores (efficiency of ~108%)".

Caveats: one run per size, of 1 week; the notebook shows no measurement of the cache reuse or the communication
time it describes. Findings drawn from this study are listed under
[ACCESS-AM3 findings](../../../../INDEX.md#findings-access-am3).

## Revisions

- [`6c6db6c`](https://github.com/ACCESS-NRI/access-model-scaling/blob/6c6db6cec0ece5c83f1703fa828a69830906fe8a/ACCESS-AM3/release-n512e-1.0/nci_access_am3.ipynb)
  (2026-09-09), "put files into shared dirs": access.profiling 0.2.dev8+gaf94eebf4; the same tag, timings and
  text, its x axis labelled `ncpus`. It moved the clone, the runs and the archive to shared directories, read the
  runs with `AM3Profiling` instead of `RAM3Profiling`, rewrote the description of the IO server and the sizes,
  and added the production layout. `fd8f162` then labelled the x axis "# cores" and recorded access.profiling
  0.2.dev18+g365cebc4d.
- [`aaa1135`](https://github.com/ACCESS-NRI/access-model-scaling/blob/aaa11357a6e4a7adcc7c8b25607ec2f2bca8e039/ACCESS-AM3/release-n512e-1.0/nci_access_am3.ipynb)
  (2026-09-09), "update discussion for n512e-1.0": access.profiling 0.2.dev8+gaf94eebf4; the same timings. Its
  text said that the configuration "requests an additional node to act as an IO server", that the tests ran
  "between 11 nodes (240 MPI ranks + IO server) and 48 nodes (2304 MPI ranks + IO server)", and compared with
  "the base value of 528 CPU cores (11 Cascade Lake nodes)", with the same 6.9x and 84% at 4704 cores.
- [`e58ce2f`](https://github.com/ACCESS-NRI/access-model-scaling/blob/e58ce2fe721ba6c109961480a8a8bbfa54911531/ACCESS-AM3/release-n512e-1.0/nci_access_am3.ipynb)
  (2026-09-09), "fix efficiency ylims": access.profiling 0.2.dev6+geeac058d2.d20260904; the same timings and the
  text of `212c1de`. It removed the cell of 1-month runs.
- [`212c1de`](https://github.com/ACCESS-NRI/access-model-scaling/blob/212c1de1ca3683ed5b6a238f6ebd379ed861d9c1/ACCESS-AM3/release-n512e-1.0/nci_access_am3.ipynb)
  (2026-09-09), "add ACCESS-AM3 notebooks": access.profiling 0.2.dev2+g6cf15c30c; the same tag and 1-week timings.
  Its text gave the sizes as "between 5 nodes (240 MPI ranks) and 48 nodes (2304 MPI ranks)" and ended with
  "TODO: add measured speedup/efficiency numbers once the archived-result parsing issue is resolved and this
  notebook has been rerun end-to-end." A further cell, "# results from 1 month run (instead of 1 week)", gave
  65070.00, 49672.00, 22391.00, 11325.00, 10299.00 and 6517.00 s at 576, 672, 1248, 2400, 2688 and 4704 cores
  (cell 17).

## Open questions

- Whether `release-n512e-1.0` is the beta release "n512e-aeroclim-1.0" of the release notes
  ([5446/5](https://forum.access-hive.org.au/t/5446/5)) is not stated, so its JULES version is unknown.
- The notebook calls the cache reuse only "likely", and shows no timers for the communication it says
  dominates, although it turns on the UM's timers.
- The first revision also had 1-month runs, removed without comment; how the run length changes the scaling is
  not discussed.
- The layouts of the sizes other than production's 36 by 36 are not shown.
- access-am3-configs is private: the configuration, and what the tag points to now, could not be checked.
- Run-to-run variability is not measured (see
  [run-to-run variability](../../../../methodology/run-to-run-variability.md)).

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n512e-1.0/nci_access_am3.ipynb
