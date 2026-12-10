---
summary: access-profiling (v0.3) generates, runs and parses profiling studies of the ACCESS models, and computes speedup and efficiency; main adds SU and SYPD.
models: [ACCESS-OM2, ACCESS-OM3, ACCESS-rOM3, ACCESS-ESM1.5, ACCESS-ESM1.6, ACCESS-AM3, ACCESS-rAM3, ACCESS-CM3]
tags: [scaling, layout, timers, run-to-run-variability]
---

# access-profiling

access-profiling is ACCESS-NRI's Python package "aimed at simplifying and automating the process of profiling and
optimising parallel applications", developed with the ACCESS models in mind. "A profiling study is defined by three
parts": the application, the workflow engine that runs it, and the experiment that is modified to create the others
([README L7-L19](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/README.md?plain=1#L7-L19)). Its documentation is at
access-profiling.readthedocs.io; this page links its sources at the tag `v0.3`, under
[documentation/docs/pages](https://github.com/ACCESS-NRI/access-profiling/tree/v0.3/documentation/docs/pages).

## What it does

As of `v0.3` (commit `4c23f5e`, 2026-12-02):

- **Managers and presets.** `PayuManager` runs ACCESS-ESM1.5, ACCESS-ESM1.6, ACCESS-OM2 and ACCESS-OM3, and
  `CylcRoseManager` the Rose suites of ACCESS-AM3, ACCESS-rAM3 and ACCESS-CM3. Each model has presets, with the
  release each describes as the control
  ([ACCESS models L3-L17](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L3-L17)).
  The model pages here summarise each preset: [ACCESS-OM2](../models/access-om2.md),
  [ACCESS-OM3](../models/access-om3.md), [ACCESS-rOM3](../models/access-rom3.md),
  [ACCESS-ESM1.5](../models/access-esm1.5.md), [ACCESS-ESM1.6](../models/access-esm1.6.md),
  [ACCESS-AM3](../models/access-am3.md), [ACCESS-rAM3](../models/access-ram3.md) and
  [ACCESS-CM3](../models/access-cm3.md).
- **Layouts.** It searches the layouts of a number of cores with [access-config-utils](access-config-utils.md),
  which it requires at `>=0.7`, and generates and runs the Payu experiments with experiment-generator and
  experiment-runner ([pyproject.toml L19-L30](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/pyproject.toml#L19-L30);
  [payu_manager.py L6-L7](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/payu_manager.py#L6-L7)).
- **Parsing.** Parsers read the timers of FMS (MOM5 and MOM6), the ESMF summary, CICE5 and CICE6, the UM's timer
  summary and total walltime, Payu's job file, and the Cylc suite log and database
  ([log formats L9-L18](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L9-L18)).
  Each region gets those of the metrics `count`, `tmin`, `tmax`, `tavg`, `tmed`, `tstd`, `tfrac`, `pemin` and
  `pemax` that its parser gives, taken over the PEs that ran it; a log with one time per region gives `tmax` only
  ([logs and metrics L20-L38](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/logs-and-metrics.md?plain=1#L20-L38);
  [log formats L9-L18](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L9-L18)).
  See [ESMF profiling](esmf-profiling.md) and [reading timers](../methodology/reading-timers.md).
- **Derived metrics.** It computes the parallel speedup, `S(n) = T(n0) / T(n)` relative to the fewest cores `n0`,
  and the efficiency, `E(n) = S(n) n0 / n` in percent
  ([scaling.py L20-L63](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/scaling.py#L20-L63);
  [scaling studies L73-L82](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/scaling-studies.md?plain=1#L73-L82)).
  The cores of a run are those its job was charged for, idle cores included
  ([managing experiments L85](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/managing-experiments.md?plain=1#L85);
  [cylc-rose-suites.md L379-L389](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L379-L389)).
  No code at `v0.3` computes the cost of a run in SU or simulated years per day, and its documentation names SU only
  in its list of abbreviations
  ([abbreviations.md L22](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/abbreviations.md?plain=1#L22)).
  These are gaps to report there, not numbers to compute here ([README of this knowledge base](../README.md);
  [metrics](../methodology/metrics.md)). `main` has computed both since `v0.3` ([Fixed after `v0.3`](#fixed-after-v03)).
- **The notebook guide.** `python -m access.profiling guide` prints `guide.md`, which ships with the package "so that
  whoever writes a notebook, a coding agent included, reads the version that matches the package installed"
  ([__main__.py L4-L8](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/__main__.py#L4-L8);
  [guide.md](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/guide.md)). Its last
  section says that generating, running, archiving, adding, forgetting and deleting "act on the study", and that an
  agent writes these cells and leaves running them to a person, unless it is asked to run them
  ([guide.md L187-L192](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/guide.md?plain=1#L187-L192)).
- **Versions and provenance.** `show_versions()` prints the versions of Python, of access-profiling and of each
  package it requires
  ([versions.py L30-L58](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/versions.py#L30-L58)).
  The study file keeps a history of calls, each with its time, the access-profiling version, the manager and the
  application. Only a call that generated experiments also records the control and the control options; an
  experiment added or deleted records none
  ([manager.py L461-L487](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/manager.py#L461-L487);
  reported as [issue 138](https://github.com/ACCESS-NRI/access-profiling/issues/138), and fixed after `v0.3`:
  [Fixed after `v0.3`](#fixed-after-v03)).
  A git control records its repository and its start point as given, "a tag, a branch or a commit"
  ([control.py L83-L84](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/control.py#L83-L84),
  [L121-L122](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/control.py#L121-L122)),
  so a branch is recorded by its name, not by the commit it was at.
- **Repeats.** Payu experiments can be run several times, with `run_experiments(nruns=3)`
  ([guide.md L33-L40](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/guide.md?plain=1#L33-L40));
  each Rose suite runs once
  ([cylc-rose-suites.md L20-L21](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L20-L21)).
  See [run-to-run variability](../methodology/run-to-run-variability.md).

## Fixed after `v0.3`

The five gaps reported from this knowledge base on 2026-12-03 were fixed on `main` after `v0.3`, by the pull
requests below. As of 2026-12-08, `main` is at `1a9260b` and no release holds them. This repository's
`requirements.txt` installs access-profiling from `main`, so an environment set up since has them, and a notebook's
`show_versions()` says which version it ran. Each fix was checked at `1a9260b`, where the 1838 tests of
access-profiling pass. The rest of this page describes `v0.3`.

- **Cost in SU and model years per day** ([issue 136](https://github.com/ACCESS-NRI/access-profiling/issues/136); pull request 141, merged 2026-12-07).
  `nci.with_cost(results, queue, job=...)` adds the cost of each experiment's job in SU, and per model year, and
  `model_years.with_model_years_per_day(results, job=...)` its model years per day. Both take the `tmax` of a region
  that the study names as the job, such as Payu's `payu_total_duration_seconds`
  ([nci.py L4-L16](https://github.com/ACCESS-NRI/access-profiling/blob/1a9260b3f64d2df49d77769ee8b144a53f067993/src/access/profiling/nci.py#L4-L16);
  [model_years.py L3-L10](https://github.com/ACCESS-NRI/access-profiling/blob/1a9260b3f64d2df49d77769ee8b144a53f067993/src/access/profiling/model_years.py#L3-L10);
  [scaling-studies.md L170-L181](https://github.com/ACCESS-NRI/access-profiling/blob/1a9260b3f64d2df49d77769ee8b144a53f067993/documentation/docs/pages/user-guide/scaling-studies.md?plain=1#L170-L181)).
  Its rates are those of NCI's
  [Queue Limits and Charge Rates](https://opus.nci.org.au/spaces/Help/pages/236881198/Queue+Limits) for Gadi's
  CPU queues, 2 SU per CPU-hour for `normal` and `normalsr`, and match that page on 2026-12-08
  ([nci.py L42-L56](https://github.com/ACCESS-NRI/access-profiling/blob/1a9260b3f64d2df49d77769ee8b144a53f067993/src/access/profiling/nci.py#L42-L56)). It charges for the CPUs alone: a job that asked for
  more memory than its CPUs' share of a node is charged more by NCI ([Gadi](../platforms/gadi.md#charging)).
- **ESMF's summary** ([issue 137](https://github.com/ACCESS-NRI/access-profiling/issues/137); pull request 144, merged 2026-12-06). A region whose `Count` is
  `MULTIPLE` is kept, with its count missing, and the flat format merges a repeated region by adding its `Mean`,
  `count`, `tmin` and `tmax`. The issue's example now gives 12 s, not 7 s. The merged `tmin` and `tmax` are bounds
  on the region's extremes, not the extremes
  ([esmf_parser.py L36-L49, L195-L205](https://github.com/ACCESS-NRI/access-profiling/blob/1a9260b3f64d2df49d77769ee8b144a53f067993/src/access/profiling/esmf_parser.py#L36-L205)). See
  [ESMF profiling](esmf-profiling.md).
- **The versions of added runs** ([issue 138](https://github.com/ACCESS-NRI/access-profiling/issues/138); pull request 143, merged 2026-12-06). For each Payu run
  it adds, `add_experiment_from_directory` records the repository, the commit the run started from (`payu_run_id`,
  from Payu's run log), the `modules` and the Payu version, read from the job file of the run's latest attempt.
  Each is null where that file has none, so a run whose run log was off records no commit
  ([payu_manager.py L1088-L1126](https://github.com/ACCESS-NRI/access-profiling/blob/1a9260b3f64d2df49d77769ee8b144a53f067993/src/access/profiling/payu_manager.py#L1088-L1126)). For a Rose suite,
  `add_rose_experiment` records the suite's `log/rose-suite-run.version`: its revision, and whether it had
  uncommitted changes ([cylc_manager.py L933-L955](https://github.com/ACCESS-NRI/access-profiling/blob/1a9260b3f64d2df49d77769ee8b144a53f067993/src/access/profiling/cylc_manager.py#L933-L955)).
- **CICE5's timers** ([issue 139](https://github.com/ACCESS-NRI/access-profiling/issues/139); pull request 142, merged 2026-12-04). The parser reads a timer whose
  name holds a space or punctuation, such as `Cat Conv`, and refuses a `Timer` line it cannot read
  ([cice5_parser.py L64-L84](https://github.com/ACCESS-NRI/access-profiling/blob/1a9260b3f64d2df49d77769ee8b144a53f067993/src/access/profiling/cice5_parser.py#L64-L84)).
- **ACCESS-ESM1.6's sea ice** ([issue 140](https://github.com/ACCESS-NRI/access-profiling/issues/140); pull request 168, merged 2026-12-08). This fixed the
  documentation, not the preset: its layouts still run `cice_access.exe`. It now says that no release up to
  `access-esm1p6/2026.04.002` installs it, so a run with a layout stops before the model starts, and that a study
  of a release with layouts loads a prerelease of ACCESS-ESM1.6 pull request 221, `access-esm1p6/pr221-<n>`, which
  does ([esm16.py L17-L31](https://github.com/ACCESS-NRI/access-profiling/blob/1a9260b3f64d2df49d77769ee8b144a53f067993/src/access/profiling/models/esm16.py#L17-L31)). Its tutorial loads
  `access-esm1p6/pr221-2`
  ([experiments.md L35-L41](https://github.com/ACCESS-NRI/access-profiling/blob/1a9260b3f64d2df49d77769ee8b144a53f067993/documentation/docs/pages/user-guide/experiments.md?plain=1#L35-L41)). See
  [ACCESS-ESM1.6](../models/access-esm1.6.md).

## Use it for

- Every study notebook of this repository, which follows its guide and shows `show_versions()`
  ([AGENTS.md](../../AGENTS.md)).
- The kinds of study its guide lists: a scaling study, the best layout for a budget, a setting varied across sizes, a
  comparison of configurations, a comparison of runs made some other way (`add_experiment_from_directory`, or
  `add_rose_experiment` for a Rose suite), and run-to-run variability
  ([guide.md L29-L43](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/guide.md?plain=1#L29-L43)).
  See [study design](../methodology/study-design.md).
- Reading what a release's layout is, from a preset or from the control's own files (`from_control`)
  ([ACCESS models L11-L17](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L11-L17)).

## Versions

- The tags are `v0.1` (2026-09-01), `v0.2` (2026-10-06) and `v0.3` (2026-12-02). A study's version is in the output
  of its `show_versions()` cell, and in the history of its study file.
- `v0.2` exported a class for each of four models, `AM3Profiling`, `ESM16Profiling`, `OM3Profiling` and
  `RAM3Profiling`
  ([__init__.py L12-L18](https://github.com/ACCESS-NRI/access-profiling/blob/v0.2/src/access/profiling/__init__.py#L12-L18)).
  `v0.3` replaces them with the two managers, applications with presets, and control sources, and adds the guide
  ([__init__.py L1-L15](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/__init__.py#L1-L15));
  `versions.py` and `guide.md` are not in `v0.2`. A notebook written for these classes, such as those of ACCESS-AM3
  in access-model-scaling at `ac39fbf`, which ran with `0.2.dev18+g365cebc4d`, a commit between `v0.1` and `v0.2`, and
  use `AM3Profiling` (cells 3 and 9), therefore does not run with `v0.3` unchanged
  ([n96e study](../studies/access-model-scaling/ACCESS-AM3/release-n96e-3.0/nci_access_am3.md)).
