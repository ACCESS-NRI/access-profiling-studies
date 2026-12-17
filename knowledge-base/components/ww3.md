---
summary: WAVEWATCH III waves in ACCESS-OM3's MCW configurations, on wav_ntasks ranks of their own, with sea points dealt out to ranks in turn
models: [ACCESS-OM3]
components: [WW3]
tags: [decomposition, time-stepping, coupling, timers]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@release-MCW_100km_era_iaf-1.0-beta
    model_version: access-om3/2026.05.004
---

# WW3

WAVEWATCH III (WW3) is a spectral wind-wave model ([README.md L1-L12](https://github.com/ACCESS-NRI/WW3/blob/2026.03.001/README.md?plain=1#L1-L12)).
In [ACCESS-OM3](../models/access-om3.md) it runs as the `WAV` component of the MCW configurations
(`WAV_model = ww3dev`), next to [MOM6](mom6.md), [CICE6](cice.md) and the [CDEPS](cdeps.md) data components,
under [CMEPS](cmeps.md) ([nuopc.runconfig L61-L71](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L61-L71);
[NUOPC-driver.md L1, L36-L37](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/NUOPC-driver.md?plain=1#L1-L37)).
With `wav_coupling_to_cice = .true.` it also exchanges fields with CICE6
([L125](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L125);
[MCW_100km.md L44](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/MCW_100km.md?plain=1#L44)).
The MC configurations, such as the 25 km release, run the stub `swav` instead
([nuopc.runconfig L66](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L66)).

## Source

- The fork is [ACCESS-NRI/WW3](https://github.com/ACCESS-NRI/WW3), of [NOAA-EMC/WW3](https://github.com/NOAA-EMC/WW3)
  ([package.py L14-L15](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.09.005/spack_repo/access/nri/packages/access_ww3/package.py#L14-L15)).
- As of `access-om3/2026.05.004` it is `access-ww3@2026.03.001` ([spack.yaml L39-L41](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.004/spack.yaml#L39-L41)),
  commit `0a23b2c358150b420919f47545ae81b76fa39a0f` in access-spack-packages 2026.09.005, the tag the environment names
  ([package.py L20](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.09.005/spack_repo/access/nri/packages/access_ww3/package.py#L20);
  [spack.yaml L108-L111](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.004/spack.yaml#L108-L111)).
  As of `access-om3/2026.05.002` it is `@2026.03.000` ([spack.yaml L34-L36](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.002/spack.yaml#L34-L36)).
- The build fixes WW3's switches, among them `CESMCOUPLED`, `DIST` and `MPI`, and adds `OMPG` only with
  `WW3_OPENMP` ([CMakeLists.txt L20-L33](https://github.com/ACCESS-NRI/WW3/blob/2026.03.001/CMakeLists.txt#L20-L33));
  the spack `openmp` variant defaults to off ([package.py L25](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.09.005/spack_repo/access/nri/packages/access_ww3/package.py#L25)).
  The ACCESS-OM3 documentation lists the physics switches of the MCW executable
  ([MCW_100km.md L74-L86](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/MCW_100km.md?plain=1#L74-L86)).

## Decomposition

As of `release-MCW_100km_era_iaf-1.0-beta`, WW3 runs on `wav_ntasks = 56` ranks from rank 152, apart from MOM6 (96
ranks from 56) and from the 56 ranks that DATM, the mediator, CICE6 and DROF share from rank 0, so the job asks for
208 cores ([nuopc.runconfig L29-L59](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L29-L59);
[config.yaml L25](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/config.yaml#L25)).
Its grid is 360 × 324 ([L263-L264](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L263-L264)).

- WW3 takes its number of ranks from its ESMF VM ([wav_comp_nuopc.F90 L518-L543](https://github.com/ACCESS-NRI/WW3/blob/2026.03.001/model/src/wav_comp_nuopc.F90#L518-L543)).
- With `DIST` and without PDLIB, the sea points are dealt out to the ranks in turn: local sea point `JSEA` of rank
  `IAPROC` is global sea point `IAPROC + (JSEA-1)*NAPROC` ([w3parall.F90 L1340-L1346](https://github.com/ACCESS-NRI/WW3/blob/2026.03.001/model/src/w3parall.F90#L1340-L1346)).
- The cap builds the ESMF mesh's distribution from each rank's sea points, and spreads the land points evenly over
  the ranks ([wav_comp_nuopc.F90 L738-L806](https://github.com/ACCESS-NRI/WW3/blob/2026.03.001/model/src/wav_comp_nuopc.F90#L738-L806)).

See [domain decomposition](../optimisation/domain-decomposition.md) and [coupled load balance](../optimisation/coupled-load-balance.md).

## Performance settings

- **Time steps.** WW3 has four time-step controls, set in `ww3_inparm` of `wav_in`: `dtcfl` (geographic
  propagation), `dtcfli` (spectral propagation), `dtmax` (overall step) and `dtmin` (source terms)
  ([NUOPC-driver.md L88-L102](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/NUOPC-driver.md?plain=1#L88-L102)).
  The cap reads them ([wav_comp_nuopc.F90 L1465-L1474](https://github.com/ACCESS-NRI/WW3/blob/2026.03.001/model/src/wav_comp_nuopc.F90#L1465-L1474))
  and they replace those of `WW3_PreProc/ww3_grid.nml` stored in `mod_def.ww3`
  ([MCW_100km.md L92](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/MCW_100km.md?plain=1#L92)).
  As of the MCW release they are `dtcfl = 600.`, `dtcfli = 600.`, `dtmax = 1800.` and `dtmin = 50.`
  ([wav_in L1-L7](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/wav_in#L1-L7)).
  The comments of `ww3_grid.nml` give WW3's own guidance for choosing them
  ([L44-L78](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/WW3_PreProc/ww3_grid.nml#L44-L78)).
- **Coupling.** WW3 exchanges fields every 1800 s, the step of the run sequence, where it runs after MOM6 and before
  CICE6 in the sequence ([nuopc.runseq L2-L31](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runseq#L2-L31)).
  The coupling interval is distinct from WW3's own steps
  ([NUOPC-driver.md L102](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/NUOPC-driver.md?plain=1#L102)).
- **Output.** Besides `pio_*` settings like the other components', `WAV_modelio` sets `history_n = 1` and
  `history_option = ndays` ([nuopc.runconfig L378-L391](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L378-L391));
  the cap sets its history alarm from these two attributes and `history_ymd`
  ([wav_comp_nuopc.F90 L1336-L1351](https://github.com/ACCESS-NRI/WW3/blob/2026.03.001/model/src/wav_comp_nuopc.F90#L1336-L1351)).

See [time stepping](../optimisation/time-stepping.md) and [I/O](../optimisation/io.md).

## Timers

- The cap marks no ESMF trace regions of its own (no `ESMF_TraceRegionEnter` in `wav_comp_nuopc.F90` at
  2026.03.001), so `ESMF_Profile.summary` has no WW3 regions beyond the component phases ESMF times, such as
  `[OCN] RunPhase1` for MOM6 ([log-formats.md L12](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L12)).
  WW3's is `[WAV] RunPhase1`: the [dev-MCW_100km_era_iaf](../studies/access-model-scaling/ACCESS-OM3/dev-MCW_100km_era_iaf.md)
  study, with `access-om3/2026.05.003`, plots that region as WW3
  ([cell 12](https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MCW_100km_era_iaf.ipynb)).
  See [ESMF profiling](../tools/esmf-profiling.md) and [CMEPS](cmeps.md#timers).
- The `WAV` attribute `RunTimeLog = true` asks WW3 to write `./log.ww3.timer`; it is off by default
  ([wav_comp_nuopc.F90 L108, L377-L385](https://github.com/ACCESS-NRI/WW3/blob/2026.03.001/model/src/wav_comp_nuopc.F90#L108-L385))
  and the MCW release does not set it. The ACCESS build defines `CESMCOUPLED`
  ([CMakeLists.txt L80-L82](https://github.com/ACCESS-NRI/WW3/blob/2026.03.001/CMakeLists.txt#L80-L82)), under which
  the routines that would write that file are stubs that do nothing
  ([wav_wrapper_mod.F90 L19-L41](https://github.com/ACCESS-NRI/WW3/blob/2026.03.001/model/src/wav_wrapper_mod.F90#L19-L41)).
  `ProfileMemory` turns on ESMF memory profiling
  ([L84, L308-L312](https://github.com/ACCESS-NRI/WW3/blob/2026.03.001/model/src/wav_comp_nuopc.F90#L84-L312)).
- access-profiling v0.3 has no parser for WW3's own logs
  ([log-formats.md L9-L18](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L9-L18)).

## Findings

- Through the index: [ACCESS-OM3](../INDEX.md#findings-access-om3).
- Study that times WW3: [dev-MCW_100km_era_iaf](../studies/access-model-scaling/ACCESS-OM3/dev-MCW_100km_era_iaf.md).

## Open questions

- No PIO module was found in WW3's source at 2026.03.001, so whether the PIO settings of `WAV_modelio` are used
  was not established.
- How WW3's run time depends on its number of ranks, given the round-robin sea points, was not checked in a source.
- No ACCESS-OM3 build checked here turns on WW3's OpenMP (`OMPG`).
