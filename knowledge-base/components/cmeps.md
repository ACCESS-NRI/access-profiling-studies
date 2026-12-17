---
summary: CMEPS, the NUOPC mediator and driver of ACCESS-OM3 and ACCESS-rOM3, which places each component on its ranks and runs the coupling sequence
models: [ACCESS-OM3, ACCESS-rOM3]
components: [CMEPS, ESMF]
tags: [coupling, layout, process-placement, load-balance, io, timers]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@release-MC_25km_jra_ryf-2.0-beta
    model_version: access-om3/2026.05.002
  - configuration: ACCESS-NRI/access-om3-configs@release-MCW_100km_era_iaf-1.0-beta
    model_version: access-om3/2026.05.004
  - configuration: claireyung/access-om3-configs@b4372bea8f614b57a82e4cbcb427a2f71f2d39e6
    branch: access-rom3-panan4km-iceshelf
    model_version: access-om3/pr189-19
---

# CMEPS

CMEPS is the mediator of [ACCESS-OM3](../models/access-om3.md) and [ACCESS-rOM3](../models/access-rom3.md)
(`MED_model = cesm`), and its CESM driver runs the coupled model
([25 km nuopc.runconfig L1-L3, L57-L66](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L1-L66);
[rOM3 L57-L66](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/nuopc.runconfig#L57-L66);
[Access3BinInstall.cmake L103-L119](https://github.com/ACCESS-NRI/access3-share/blob/5eaac41f7cd4ea5f6a2aa9c5639da9a490f309ce/cmake/Access3BinInstall.cmake#L103-L119)).
The executable is defined in CMEPS
([access3 package.py L31-L35](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.06.000/spack_repo/access/nri/packages/access3/package.py#L31-L35)).
The driver places each component on its ranks and sets up [PIO](pio.md) for each
([esm.F90 L954-L1040](https://github.com/ACCESS-NRI/CMEPS/blob/2ebe617317e07700df8a2e96f2f79165a83c5a5a/cesm/driver/esm.F90#L954-L1040);
[ensemble_driver.F90 L440-L447](https://github.com/ACCESS-NRI/CMEPS/blob/2ebe617317e07700df8a2e96f2f79165a83c5a5a/cesm/driver/ensemble_driver.F90#L440-L447)).
`nuopc.runseq` sets the coupling step, the order of the components, and the mediator's phases between them, such as
`med_phases_aofluxes_run`, `med_phases_history_write` and `med_phases_restart_write`
([nuopc.runseq L2-L32](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runseq#L2-L32)).

## Source

- The fork is [ACCESS-NRI/CMEPS](https://github.com/ACCESS-NRI/CMEPS), the submodule `CMEPS/CMEPS` of
  [ACCESS-NRI/access3-share](https://github.com/ACCESS-NRI/access3-share)
  ([.gitmodules](https://github.com/ACCESS-NRI/access3-share/blob/5eaac41f7cd4ea5f6a2aa9c5639da9a490f309ce/.gitmodules)).
  The ACCESS-OM3 documentation links the upstream ESCOMP/CMEPS
  ([NUOPC-driver.md L56](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/NUOPC-driver.md?plain=1#L56)).
- `access-om3/2026.05.002` and `access-om3/2026.05.004` both pin `access3@2026.03.002` and
  `access3-share@2026.03.002` ([spack.yaml L16-L41](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.002/spack.yaml#L16-L41);
  [L21-L46](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.004/spack.yaml#L21-L46)), which build access3-share
  commit `5eaac41f7cd4ea5f6a2aa9c5639da9a490f309ce`
  ([package.py L19-L27, L44-L47](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.06.000/spack_repo/access/nri/packages/access3/package.py#L19-L47)).
  Its CMEPS submodule is at [`2ebe617317e07700df8a2e96f2f79165a83c5a5a`](https://github.com/ACCESS-NRI/CMEPS/tree/2ebe617317e07700df8a2e96f2f79165a83c5a5a).
  For another release, read its `spack.yaml` and the access3 package of the access-spack-packages tag it uses
  (named in `config/versions.json` for 2026.05.002, in `spack.yaml` for 2026.05.004).
- `access-om3/pr189-19`, a pre-release build, pins the same access3 and access3-share with the same
  access-spack-packages `2026.06.000` as `2026.05.002`, so it has the same CMEPS
  ([spack.yaml L16-L46](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/1e97b1e14d0fc877efb0a34a7801ebae55056adb/spack.yaml#L16-L46);
  [versions.json](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/1e97b1e14d0fc877efb0a34a7801ebae55056adb/config/versions.json)).

## Decomposition

For each component, the driver reads `<comp>_ntasks`, `<comp>_nthreads`, `<comp>_rootpe` and `<comp>_pestride`
from `PELAYOUT_attributes` (`cpl_*` for the mediator). It stops if `ntasks` or `rootpe` is out of range, if
`rootpe + ntasks` exceeds the job's PETs, or if the stride is below 1 or runs past them, and it passes `nthreads` to
NUOPC as the maximum PEs per PET
([esm.F90 L954-L999](https://github.com/ACCESS-NRI/CMEPS/blob/2ebe617317e07700df8a2e96f2f79165a83c5a5a/cesm/driver/esm.F90#L954-L999)).
Without ESMF-aware threading, a component's PETs are `rootpe`, `rootpe + stride`, …
([L1018-L1028](https://github.com/ACCESS-NRI/CMEPS/blob/2ebe617317e07700df8a2e96f2f79165a83c5a5a/cesm/driver/esm.F90#L1018-L1028)),
without wrapping round, unlike the I/O tasks that PIO places on a component's ranks ([PIO](pio.md#performance-settings)).
All three configurations use one thread and a stride of 1:

| As of | ATM, CPL, ICE, ROF | OCN | WAV |
|---|---|---|---|
| `release-MC_25km_jra_ryf-2.0-beta` | 275 each, from rank 0 | 2429, from 275 | none ([L29-L55](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L29-L55)) |
| `release-MCW_100km_era_iaf-1.0-beta` | 56 each, from rank 0 | 96, from 56 | 56, from 152 ([L29-L59](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L29-L59)) |
| rOM3 `b4372be` | 1092 each, from rank 0 | 3818, from 1092 | none ([L29-L55](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/nuopc.runconfig#L29-L55)) |

The ACCESS-OM3 documentation says that CICE and MOM run in parallel when they are on different processors and in
subsequent lines of `nuopc.runseq`, since these steps do not depend on each other; putting all the ocean steps
before all the sea-ice steps is very slow and for testing only
([Overview.md L95-L97](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/Overview.md?plain=1#L95-L97)).
In tests of sea-ice drag for `MC_25km_jra_iaf`, a run of "consecutive ice then ocean (rather than concurrent)"
"does probably give the best results so far", but "isn't a feasible permanent choice due to the performance impact
of running ice&ocean consecutively"; the comment gives no timings
([access-om3-configs issue 1883](https://github.com/ACCESS-NRI/access-om3-configs/issues/1883#issuecomment-6843454060)).
See [coupled load balance](../optimisation/coupled-load-balance.md) and [process placement](../optimisation/process-placement.md).

## Performance settings

- **Coupling step.** The run sequence is a single loop, whose time step is the coupling step. CMEPS uses the
  `<comp>_cpl_dt` of `CLOCK_attributes` only to set the driver's time step as their minimum; the documentation's
  author thinks they are unused, since the outer loop sets the driver clock, and notes that changing them seems to
  have no effect ([NUOPC-driver.md L54-L60](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/NUOPC-driver.md?plain=1#L54-L60)).
  The step is 900 s as of the 25 km release ([nuopc.runseq L2](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runseq#L2)),
  1800 s as of the MCW release ([L2](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runseq#L2))
  and 150 s as of rOM3 `b4372be` ([L2](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/nuopc.runseq#L2)).
- **Mapping.** Every exchange in the three run sequences uses `remapMethod=redist`
  ([25 km L9-L26](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runseq#L9-L26);
  [MCW L9-L31](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runseq#L9-L31);
  [rOM3 L8-L25](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/nuopc.runseq#L8-L25)).
  The other methods, and what strict bit-for-bit reproducibility also needs, are listed in
  [Overview.md L52](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/Overview.md?plain=1#L52).
- **I/O.** The mediator has 4 PIO I/O tasks, the subset rearranger and `netcdf4p` in all three configurations
  ([25 km L309-L319](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L309-L319);
  [MCW L318-L328](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L318-L328);
  [rOM3 L310-L320](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/nuopc.runconfig#L310-L320)).
  See [PIO](pio.md) and [I/O](../optimisation/io.md).

## Timers

- **ESMF's summary.** With `ESMF_RUNTIME_PROFILE=on` and `ESMF_RUNTIME_PROFILE_OUTPUT=SUMMARY`, ESMF writes
  `ESMF_Profile.summary` ([index.md L217](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L217)).
  None of the eight release tags of access-om3-configs, up to `release-MCW_100km_era_iaf-1.0-beta`, sets these
  variables, while `dev-MC_25km_jra_ryf` sets both at `745782c`
  ([config.yaml L83-L84](https://github.com/ACCESS-NRI/access-om3-configs/blob/745782c702f21b9be1887f31bb6113068d30c35e/config.yaml#L83-L84));
  access-profiling sets them in the `env` of every ACCESS-OM3 study's
  control ([om3.py L84-L89, L232-L239](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/om3.py#L84-L239)).
  `ESMFSummaryProfilingParser` reads the summary. Its regions include the components' phases, such as
  `[OCN] RunPhase1` and `[ICE] RunPhase1`, the connectors', such as `[MED-TO-OCN] RunPhase1`, and the trace regions
  nested in them, such as `cice_run_total`
  ([log-formats.md L12, L43-L51](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L12-L51)).
  The parser merges a region found in several places of the call tree unless `hierarchical=True` (L109-L112).
  The ACCESS-rOM3 study reads `[ensemble] RunPhase1` as the whole model's time stepping
  ([panan4km_iceshelf](../studies/access-model-scaling/ACCESS-rOM3/panan4km_iceshelf.md)).
  See [ESMF profiling](../tools/esmf-profiling.md) and [esmf-trace](../tools/esmf-trace.md).
- **CMEPS's own timers.** access3-share builds its timing library with `NUOPC_INTERFACE`
  ([share/CMakeLists.txt L92-L95](https://github.com/ACCESS-NRI/access3-share/blob/5eaac41f7cd4ea5f6a2aa9c5639da9a490f309ce/share/CMakeLists.txt#L92-L95)),
  which turns each `t_startf`/`t_stopf` into an ESMF trace region; `t_prf` then writes no timing files
  ([perf_mod.F90 L17-L20, L1164-L1167](https://github.com/ACCESS-NRI/access3-share/blob/5eaac41f7cd4ea5f6a2aa9c5639da9a490f309ce/share/timing/perf_mod.F90#L17-L1167)).
  The driver reads `prof_inparm` from `drv_in` ([ensemble_driver.F90 L174](https://github.com/ACCESS-NRI/CMEPS/blob/2ebe617317e07700df8a2e96f2f79165a83c5a5a/cesm/driver/ensemble_driver.F90#L174)),
  and regions nested deeper than `profile_depth_limit` are not timed
  ([perf_mod.F90 L718-L725, L1577-L1586](https://github.com/ACCESS-NRI/access3-share/blob/5eaac41f7cd4ea5f6a2aa9c5639da9a490f309ce/share/timing/perf_mod.F90#L718-L1586)).
  All three configurations set it to 4 ([drv_in L10-L23](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/drv_in#L10-L23);
  [MCW L10-L23](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/drv_in#L10-L23);
  [rOM3 L10-L23](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/drv_in#L10-L23)).
  The CICE6 cap uses the same library ([CICE](cice.md#timers)); CDEPS marks ESMF trace regions directly
  ([CDEPS](cdeps.md#timers)).
- **The mediator's log.** `med_phases_profile`, the last phase of the run sequence, writes a line into `med.log` every
  model day and at the end of the run: the model date, the wall-clock time, the average and latest seconds per model
  day, and a rate in years per day
  ([med_phases_profile_mod.F90 L96-L97, L140-L190](https://github.com/ACCESS-NRI/CMEPS/blob/2ebe617317e07700df8a2e96f2f79165a83c5a5a/mediator/med_phases_profile_mod.F90#L96-L190)).
  access-profiling v0.3 has no parser for it ([log-formats.md L9-L18](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L9-L18)).

See [reading timers](../methodology/reading-timers.md).

## Findings

- Through the index: [ACCESS-OM3](../INDEX.md#findings-access-om3), [ACCESS-rOM3](../INDEX.md#findings-access-rom3).
- Studies with ESMF profiles: [dev-MC_25km_jra_ryf](../studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md),
  [dev-MC_100km_jra_ryf](../studies/access-model-scaling/ACCESS-OM3/dev-MC_100km_jra_ryf.md),
  [dev-MCW_100km_era_iaf](../studies/access-model-scaling/ACCESS-OM3/dev-MCW_100km_era_iaf.md) and
  [panan4km_iceshelf](../studies/access-model-scaling/ACCESS-rOM3/panan4km_iceshelf.md).

## Open questions

- What `Profiling = 0` in `ALLCOMP_attributes` controls, and whether anything is written to `timing_dir = ./timing`
  ([nuopc.runconfig L22, L67](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L22-L67)),
  was not checked.
- Whether ACCESS-CM3 uses CMEPS was not checked: no ACCESS-CM3 configuration was read.
- How the mediator's run time depends on `cpl_ntasks`, and whether it gains from ranks of its own, was not found in
  a source.
