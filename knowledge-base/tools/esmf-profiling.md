---
summary: ESMF's built-in profiler (v8.9.1), turned on by environment variables, times every component phase per PET; access-profiling reads its summary for ACCESS-OM3.
models: [ACCESS-OM3, ACCESS-rOM3, ACCESS-CM3]
components: [ESMF, CMEPS]
tags: [timers, coupling]
---

# ESMF profiling

ESMF has a built-in profiler: "Timing information for all phases of all ESMF components executing in an application
can be automatically collected using the `ESMF_RUNTIME_PROFILE` environment variable", and code regions can be timed
by hand with API calls
([Trace_desc.tex L15-L29](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_desc.tex#L15-L29)).
It is part of ESMF ([esmf-org/esmf](https://github.com/esmf-org/esmf/tree/v8.9.1)), and its documentation is built
from the LaTeX sources in
[src/Infrastructure/Trace/doc](https://github.com/esmf-org/esmf/tree/v8.9.1/src/Infrastructure/Trace/doc). This page
links them at the tag `v8.9.1`, the ESMF of the ACCESS-OM3 deployments `2026.05.002`, `2026.05.004` and `2026.11.000`
([spack.yaml L52-L54](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.002/spack.yaml#L52-L54),
[L57-L59](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.004/spack.yaml#L57-L59),
[L58-L60](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.11.000/spack.yaml#L58-L60)).

## What it does

As of ESMF `v8.9.1`:

- **Turning it on.** Profiling is off by default. Setting `ESMF_RUNTIME_PROFILE` to `ON` turns it on, without
  recompiling ([Trace_usage.tex L13-L19](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L13-L19)).
  `ESMF_RUNTIME_PROFILE_OUTPUT` chooses the output, `TEXT` (the default), `SUMMARY` or `BINARY`, several in a
  space-separated list, and `ESMF_RUNTIME_PROFILE_PETLIST` limits the PETs profiled
  ([Trace_desc.tex L34-L44](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_desc.tex#L34-L44)).
- **Outputs.** `TEXT` writes a profile for each PET, at the end of its ESMF log or in `ESMF_Profile.XXX`
  ([Trace_usage.tex L31-L36](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L31-L36)).
  `SUMMARY` writes one file, `ESMF_Profile.summary`, with the tree of regions "aggregated across all PETs", and
  `"TEXT SUMMARY"` writes both
  ([L100-L116](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L100-L116),
  [L167-L174](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L167-L174)).
  `BINARY` is for import into esmf-profiler ([Trace_desc.tex L24-L29](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_desc.tex#L24-L29)).
- **Regions.** A region is a component phase, such as an initialise, run or finalise phase, or code between
  `ESMF_TraceRegionEnter()` and `ESMF_TraceRegionExit()`. Regions nest, the same region can appear in several places
  of the tree, component names are in square brackets, such as `[OCN]` and `[ATM-TO-OCN]`, and the times are elapsed
  wall-clock times on each PET
  ([Trace_usage.tex L72-L86](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L72-L86)).
- **The summary's columns.** `PETs` and `PEs` count the reporting PETs that ran the region and their PEs. `Count` is
  "the number of times each reporting PET executed the region or 'MULTIPLE' if not all PETs executed the region the
  same number of times". `Mean`, `Min` and `Max` are taken "across all reporting PETs of the total time spent in the
  region", and `Min PET` and `Max PET` name the PETs of the minimum and maximum
  ([L154-L165](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L154-L165)).
  The mean is therefore a total per PET, not the time of one call. Only reporting PETs are summarised, and PET 0
  is always profiled when profiling is on
  ([L167-L169](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L167-L169),
  [L194-L197](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L194-L197)).
- **MPI.** Starting a dynamically linked executable through `$(ESMF_INSTALL_LIBDIR)/preload.sh` adds every MPI call
  to the profile, without recompiling, if ESMF was built with `ESMF_TRACE_LIB_BUILD=ON`, the default
  ([L244-L276](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L244-L276)).
  ESMF notes that "large times spent inside MPI may indicate that communication between PETs is not tightly
  synchronized" ([L203-L208](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L203-L208)).
- **Tracing.** `ESMF_RUNTIME_TRACE=ON` records, with timestamps, the entry and exit of every component phase and
  region into a `traceout` directory: a `metadata` file and an `esmf_stream_XXXX` file for each traced PET, in the
  Common Trace Format. ESMF recommends `ESMF_RUNTIME_TRACE_PETLIST` above 100 PETs, always traces PET 0, and allows
  profiling and tracing together
  ([Trace_desc.tex L47-L108](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_desc.tex#L47-L108);
  [Trace_usage.tex L331-L387](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L331-L387)).
  [esmf-trace](esmf-trace.md) reads these traces.

The development branches of access-om3-configs have turned the summary on since November 2026, through
`ESMF_RUNTIME_PROFILE: "ON"` and `ESMF_RUNTIME_PROFILE_OUTPUT: "SUMMARY"` in the `env` of `config.yaml`, as it "has
negligible overhead and produces a single summary file per run"
([1907](https://github.com/ACCESS-NRI/access-om3-configs/issues/1907)). For example, `dev-MC_25km_jra_ryf` at
[f05e442](https://github.com/ACCESS-NRI/access-om3-configs/blob/f05e4424931e949c24a67f2b5c821f042f1b7981/config.yaml#L84-L85)
(2026-11-10) and `dev-MCW_100km_era_iaf` at
[e0bd280](https://github.com/ACCESS-NRI/access-om3-configs/blob/e0bd28050c8bf19670c7a6e694e7da05004680e2/config.yaml#L81-L82)
(2026-11-19). The issue measures no overhead.

[access-profiling](access-profiling.md) `v0.3` reads the summary in its ACCESS-OM3 application only
([om3.py L82](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/om3.py#L82),
[L230](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/om3.py#L230)),
which also runs the ACCESS-rOM3 configurations
([L683-L697](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/om3.py#L683-L697)):

- It adds `ESMF_RUNTIME_PROFILE: "on"` and `ESMF_RUNTIME_PROFILE_OUTPUT: "SUMMARY"` to the `env` of every study's
  `config.yaml`, quoted so that YAML does not read `on` as a boolean, and reads `ESMF_Profile.summary` from the top of
  the output directory as an optional log
  ([om3.py L79-L89](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/om3.py#L79-L89),
  [L222-L239](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/om3.py#L222-L239)).
  "Where both change the same setting, your control options win"
  ([experiments.md L81-L87](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/experiments.md?plain=1#L81-L87)).
- `ESMFSummaryProfilingParser` reads the eight columns as `pets`, `pes`, `count`, `tavg`, `tmin`, `pemin`, `tmax`
  and `pemax`, so its `tavg` is ESMF's `Mean`. It skips a line whose columns are not all numbers, so a region whose
  `Count` is `MULTIPLE` is left out
  ([esmf_parser.py L115-L133](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/esmf_parser.py#L115-L133);
  reported, with the merge below, as [access-profiling issue 137](https://github.com/ACCESS-NRI/access-profiling/issues/137)).
  After `v0.3`, `main` keeps such a region, with its count missing
  ([access-profiling](access-profiling.md#fixed-after-v03)).
- By default it merges a region found in several places of the tree: "The counts are added, the mean times are
  averaged using the counts as weights, and the smallest minimum and the largest maximum are kept";
  `hierarchical=True` keeps the tree
  ([log formats L109-L112](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L109-L112)).
  ESMF's `Mean` is a total per PET, so a weighted mean of it understates the region: 4 s over 100 calls and 8 s over
  300 merge to 7 s, not 12 s. After `v0.3`, `main` adds the `Mean`, `count`, `tmin` and `tmax` of the occurrences
  instead, the merged `tmin` and `tmax` being bounds on the extremes
  ([esmf_parser.py L36-L49](https://github.com/ACCESS-NRI/access-profiling/blob/1a9260b3f64d2df49d77769ee8b144a53f067993/src/access/profiling/esmf_parser.py#L36-L49)).
  A repeated region raises an error unless both occurrences have the same PETs and the same PEs, and as many PEs as
  PETs ([esmf_parser.py L166-L204](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/esmf_parser.py#L166-L204)). `main` drops the last condition
  ([esmf_parser.py L196-L205](https://github.com/ACCESS-NRI/access-profiling/blob/1a9260b3f64d2df49d77769ee8b144a53f067993/src/access/profiling/esmf_parser.py#L196-L205)).
- The summary covers the whole coupled model, so each `Region` of it needs its `component` before it is plotted
  against a component's cores
  ([ACCESS models L220-L222](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L220-L222)).
- For ACCESS-CM3 it reads the UM's timers, and "The logs that the ocean and the sea ice of ACCESS-CM3 write are not
  read" ([L267-L269](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L267-L269)).

## Use it for

- Timing a whole coupled run and each component's phases from one file. The four ACCESS-OM3 and ACCESS-rOM3 scaling
  studies of access-model-scaling at `ac39fbf` read `[ensemble] RunPhase1` for the full model, `[OCN] RunPhase1` and
  `[ICE] RunPhase1`, each as its `tmax`, the largest total over PETs: see their study pages, such as
  [dev-MC_100km_jra_ryf](../studies/access-model-scaling/ACCESS-OM3/dev-MC_100km_jra_ryf.md) and
  [panan4km_iceshelf](../studies/access-model-scaling/ACCESS-rOM3/panan4km_iceshelf.md), and
  [ACCESS-OM3](../models/access-om3.md).
- The regions that CMEPS, CICE6 and CDEPS mark, which the summary holds beside the phases: see
  [CMEPS](../components/cmeps.md#timers), [CICE](../components/cice.md#timers) and
  [CDEPS](../components/cdeps.md#timers).
- For the time of each call, or when each component runs, trace instead and read the traces with
  [esmf-trace](esmf-trace.md). See [reading timers](../methodology/reading-timers.md).

## Versions

- The ESMF version is the model build's, in the `spack.yaml` of its deployment (above). As of
  `cm3-run-27-07-2026-PI-control`, the ACCESS-CM3 build uses ESMF 8.7.0 ([ACCESS-CM3](../models/access-cm3.md);
  [spack.yaml L55-L57](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/e1fc2a885bfd0740b9ae2b7a5e41482077397023/spack.yaml#L55-L57)).
  The profiling documentation of `v8.7.0` and `v8.9.1` differs only in its copyright lines and makefile comments
  (compared with `git diff`).
- `ESMFSummaryProfilingParser` is in every tag of access-profiling, from
  [`v0.1`](https://github.com/ACCESS-NRI/access-profiling/blob/v0.1/src/access/profiling/esmf_parser.py).
  `v0.2` read the summary when a run had written one, but did not set the environment that writes it
  ([v0.2 access_models.py L613-L619](https://github.com/ACCESS-NRI/access-profiling/blob/v0.2/src/access/profiling/access_models.py#L613-L619));
  `v0.3` sets it in every ACCESS-OM3 study.

## Open questions

- No source read measures how much profiling or tracing slows these models. ESMF's documentation warns that eager
  flushing of traces "may have negative performance implications"
  ([Trace_usage.tex L389-L394](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L389-L394)).
- Whether `preload.sh` works with the ACCESS-OM3 builds on Gadi, and whether the ACCESS-CM3 suite turns profiling on,
  are not documented.
