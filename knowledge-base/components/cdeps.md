---
summary: CDEPS data components DATM and DROF, which read the atmospheric and runoff forcing of ACCESS-OM3 and ACCESS-rOM3 from files onto the model's mesh
models: [ACCESS-OM3, ACCESS-rOM3]
components: [CDEPS, ESMF, PIO]
tags: [io, coupling, decomposition, timers]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@release-MC_25km_jra_ryf-2.0-beta
    model_version: access-om3/2026.05.002
  - configuration: ACCESS-NRI/access-om3-configs@release-MCW_100km_era_iaf-1.0-beta
    model_version: access-om3/2026.05.004
  - configuration: claireyung/access-om3-configs@b4372bea8f614b57a82e4cbcb427a2f71f2d39e6
    branch: access-rom3-panan4km-iceshelf
    model_version: access-om3/pr189-19
---

# CDEPS

The CDEPS data components stand in for the atmosphere and the runoff of [ACCESS-OM3](../models/access-om3.md) and
[ACCESS-rOM3](../models/access-rom3.md): `ATM_model = datm` and `ROF_model = drof`
([25 km nuopc.runconfig L57-L66](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L57-L66);
[rOM3 L57-L66](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/nuopc.runconfig#L57-L66)).
They read forcing from files ("streams"), interpolate it in time, map it onto the model's mesh and pass it to the
[CMEPS](cmeps.md) mediator
([introduction.rst L10-L26, L39-L47](https://github.com/ACCESS-NRI/CDEPS/blob/6a21caa1d2b6a47a10c77e8017045fa231f5a2ad/doc/source/introduction.rst?plain=1#L10-L47)).
The access3 build replaces any component that a configuration leaves out with a CDEPS
data component ([package.py L49-L60](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.06.000/spack_repo/access/nri/packages/access3/package.py#L49-L60)).

## Source

- The fork is [ACCESS-NRI/CDEPS](https://github.com/ACCESS-NRI/CDEPS), the submodule `CDEPS/CDEPS` of
  [ACCESS-NRI/access3-share](https://github.com/ACCESS-NRI/access3-share)
  ([.gitmodules](https://github.com/ACCESS-NRI/access3-share/blob/5eaac41f7cd4ea5f6a2aa9c5639da9a490f309ce/.gitmodules)).
  The ACCESS-OM3 documentation links the upstream ESCOMP/CDEPS
  ([NUOPC-driver.md L36-L37](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/NUOPC-driver.md?plain=1#L36-L37)).
- As of `access-om3/2026.05.002` and `access-om3/2026.05.004`, access3-share is at 2026.03.002, commit
  `5eaac41f7cd4ea5f6a2aa9c5639da9a490f309ce` (see [CMEPS](cmeps.md#source) for how to find it), and its CDEPS
  submodule at [`6a21caa1d2b6a47a10c77e8017045fa231f5a2ad`](https://github.com/ACCESS-NRI/CDEPS/tree/6a21caa1d2b6a47a10c77e8017045fa231f5a2ad).
  `access-om3/pr189-19` has the same access3-share (see [CMEPS](cmeps.md#source)).
- access3-share defines `CESMCOUPLED` for all its libraries, CDEPS among them
  ([CMakeLists.txt L73-L75](https://github.com/ACCESS-NRI/access3-share/blob/5eaac41f7cd4ea5f6a2aa9c5639da9a490f309ce/CMakeLists.txt#L73-L75);
  [Access3LibInstall.cmake L16-L22](https://github.com/ACCESS-NRI/access3-share/blob/5eaac41f7cd4ea5f6a2aa9c5639da9a490f309ce/cmake/Access3LibInstall.cmake#L16-L22)).

## Decomposition

DATM and DROF run on the ranks that `atm_*` and `rof_*` give them in `PELAYOUT_attributes`, shared with the mediator
and CICE6: 275 each from rank 0 as of the 25 km release, 56 as of the MCW release, and 1092 as of rOM3 `b4372be`
([25 km L29-L55](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L29-L55);
[MCW L29-L59](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L29-L59);
[rOM3 L29-L55](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/nuopc.runconfig#L29-L55)).
Each reads its model mesh from `model_meshfile`
([dshr_mod.F90 L346-L348](https://github.com/ACCESS-NRI/CDEPS/blob/6a21caa1d2b6a47a10c77e8017045fa231f5a2ad/dshr/dshr_mod.F90#L346-L348)).
All three give DATM and DROF the ACCESS-OM3 mesh of their resolution without a mask: 1440 × 1152
(`access-om3-25km-nomask-ESMFmesh.nc`) as of the 25 km release, 360 × 324 as of the MCW release, and 4320 × 1442 as
of rOM3 `b4372be`
([datm_in L10-L13](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/datm_in#L10-L13);
[drof_in L3-L6](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/drof_in#L3-L6);
[MCW datm_in L10-L13](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/datm_in#L10-L13);
[MCW drof_in L3-L6](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/drof_in#L3-L6);
[rOM3 datm_in L10-L13](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/datm_in#L10-L13);
[rOM3 drof_in L3-L6](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/drof_in#L3-L6)).
See [process placement](../optimisation/process-placement.md).

## Performance settings

- **Streams.** As of the 25 km release, DATM reads 9 JRA55do streams, all with `readmode` `single` and `taxmode`
  `cycle`. Four are mapped with `consf` and five with `patch`, and all are interpolated linearly in time except
  the shortwave, with `coszen` ([datm.streams.xml](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/datm.streams.xml)).
  DROF reads 2 streams (`FRIVER`, `LICALVF`), mapped with `consd`
  ([drof.streams.xml](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/drof.streams.xml)).
  As of the MCW release, DATM reads 12 ERA5 streams with `taxmode` `extend`
  ([datm.streams.xml](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/datm.streams.xml)).
  As of rOM3 `b4372be`, DATM reads 9 streams, with `taxmode` `extend` or `limit`, and DROF one
  ([datm.streams.xml](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/datm.streams.xml);
  [drof.streams.xml](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/drof.streams.xml)).
  The ACCESS-OM3 documentation lists the stream settings that choose the mapping and the time interpolation
  ([Overview.md L49-L54](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/Overview.md?plain=1#L49-L54)).
- **I/O.** With `CESMCOUPLED`, the streams are read through the PIO system the driver sets up for the component
  ([dshr_mod.F90 L287-L294](https://github.com/ACCESS-NRI/CDEPS/blob/6a21caa1d2b6a47a10c77e8017045fa231f5a2ad/dshr/dshr_mod.F90#L287-L294)).
  So `ATM_modelio` and `ROF_modelio` apply: in all three configurations, 1 I/O task each with `netcdf4p`, and the
  box rearranger (1) for DATM and the subset rearranger (2) for DROF
  ([25 km L321-L331, L357-L367](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L321-L367);
  [MCW L330-L340, L366-L376](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L330-L376);
  [rOM3 L322-L367](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/nuopc.runconfig#L322-L367)).
  See [PIO](pio.md) and [I/O](../optimisation/io.md).
- **Restarts.** ACCESS-OM3 uses the CDEPS restarts only for performance: they are not needed to restart exactly,
  but they reduce the start-up cost of reading the time axis of the input data
  ([NUOPC-driver.md L44](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/NUOPC-driver.md?plain=1#L44)).
  Both releases set `skip_restart_read = .false.`
  ([datm_in L14-L15](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/datm_in#L14-L15);
  [drof_in L7-L8](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/drof_in#L7-L8);
  [MCW datm_in L14-L15](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/datm_in#L14-L15);
  [MCW drof_in L7-L8](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/drof_in#L7-L8)).

## Timers

DATM and DROF mark ESMF trace regions directly, so their regions are in `ESMF_Profile.summary` when ESMF profiling
is on (see [CMEPS](cmeps.md#timers)), nested under the component's phase, as `cice_run_total` is under
`[ICE] RunPhase1` ([log-formats.md L43-L51](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L43-L51);
[Trace_usage.tex L72-L84](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L72-L84)).

- DATM: `datm_strdata_init` (mesh and streams at start-up), `datm_run`, `DATM_RUN`, `datm_strdata_advance` and
  `datm_datamode` ([atm_comp_nuopc.F90 L452-L464, L577-L581, L626-L788](https://github.com/ACCESS-NRI/CDEPS/blob/6a21caa1d2b6a47a10c77e8017045fa231f5a2ad/datm/atm_comp_nuopc.F90#L452-L788)).
- DROF: `drof_strdata_init`, `DROF_RUN`, `drof_strdata_advance` and `drof_datamode`
  ([rof_comp_nuopc.F90 L289-L301, L400-L472](https://github.com/ACCESS-NRI/CDEPS/blob/6a21caa1d2b6a47a10c77e8017045fa231f5a2ad/drof/rof_comp_nuopc.F90#L289-L472)).
- Inside the advance, the streams' own regions start with `datm_strd_adv_` or `drof_strd_adv_`, such as `_total`,
  `_readLBUB` (finding and reading the time slices around the model time) and `_tint` (time interpolation)
  ([dshr_strdata_mod.F90 L1023, L1054, L1096-L1100, L1308](https://github.com/ACCESS-NRI/CDEPS/blob/6a21caa1d2b6a47a10c77e8017045fa231f5a2ad/streams/dshr_strdata_mod.F90#L1023-L1308)).

See [ESMF profiling](../tools/esmf-profiling.md) and [reading timers](../methodology/reading-timers.md).

## Findings

- Through the index: [ACCESS-OM3](../INDEX.md#findings-access-om3), [ACCESS-rOM3](../INDEX.md#findings-access-rom3).
- Studies of the configurations that use them: [dev-MC_25km_jra_ryf](../studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md),
  [dev-MC_100km_jra_ryf](../studies/access-model-scaling/ACCESS-OM3/dev-MC_100km_jra_ryf.md),
  [dev-MCW_100km_era_iaf](../studies/access-model-scaling/ACCESS-OM3/dev-MCW_100km_era_iaf.md) and
  [panan4km_iceshelf](../studies/access-model-scaling/ACCESS-rOM3/panan4km_iceshelf.md).

## Open questions

- How ESMF spreads the elements of a mesh read from a file over the component's PETs was not checked in ESMF's
  documentation.
- How long DATM and DROF take, and whether their I/O tasks or rearrangers matter to the run time, was not found in
  a source.
- Whether the CDEPS restarts are written and read in the releases' runs was not checked.
