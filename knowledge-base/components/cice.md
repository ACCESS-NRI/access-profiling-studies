---
summary: CICE sea ice (CICE4, CICE5, CICE6), its grid cut into blocks dealt out to ranks; compiled in by CICE4 and CICE5 before 2026.10.000, read at run time by the rest
models: [ACCESS-OM2, ACCESS-OM3, ACCESS-rOM3, ACCESS-ESM1.5, ACCESS-ESM1.6, ACCESS-CM3]
components: [CICE4, CICE5, CICE6]
tags: [decomposition, layout, load-balance, halo-exchange, time-stepping, io, timers]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@release-MC_25km_jra_ryf-2.0-beta
    model_version: access-om3/2026.05.002
  - configuration: ACCESS-NRI/access-om3-configs@release-MCW_100km_era_iaf-1.0-beta
    model_version: access-om3/2026.05.004
  - configuration: ACCESS-NRI/access-om2-configs@release-1deg_jra55_ryf-4.1
    model_version: access-om2/2026.08.001
  - configuration: ACCESS-NRI/access-om2-configs@release-025deg_jra55_ryf-4.1
    model_version: access-om2/2026.08.001
  - configuration: ACCESS-NRI/access-om2-configs@release-01deg_jra55_ryf-4.1
    model_version: access-om2/2026.08.001
  - configuration: ACCESS-NRI/access-esm1.6-configs@release-piControl-2.1
    model_version: access-esm1p6/2026.04.002
  - configuration: ACCESS-NRI/access-esm1.5-configs@release-preindustrial+concentrations-2.0
    model_version: access-esm1p5/2024.12.1
---

# CICE

CICE is the sea-ice model of the ACCESS models. CICE6 runs as a NUOPC component in [ACCESS-OM3](../models/access-om3.md)
and [ACCESS-rOM3](../models/access-rom3.md), and access-profiling lists it in [ACCESS-CM3](../models/access-cm3.md)
([index.md L259](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L259)).
CICE5 runs in [ACCESS-OM2](../models/access-om2.md) and [ACCESS-ESM1.6](../models/access-esm1.6.md)
([README.md L2](https://github.com/ACCESS-NRI/cice5/blob/2026.07.000/README.md?plain=1#L2)), and CICE4 in
[ACCESS-ESM1.5](../models/access-esm1.5.md) ([index.md L102](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L102)).
All three cut the grid into blocks and deal the blocks out to MPI ranks.

## Source

| Version | Fork, and its upstream | Version in each model |
|---|---|---|
| CICE6 | [ACCESS-NRI/CICE](https://github.com/ACCESS-NRI/CICE), from [CICE-Consortium/CICE](https://github.com/CICE-Consortium/CICE) ([package.py L15-L16](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.06.000/spack_repo/access/nri/packages/access_cice/package.py#L15-L16)); fork tag `CICE6.6.3-1` has upstream [`CICE6.6.3`](https://github.com/CICE-Consortium/CICE/tree/c734c12bfb19632cd700cb06b22c3ea62b4adeae) in its history | `access-om3/2026.05.002`: `access-cice@CICE6.6.3-1 io_type=PIO` ([spack.yaml L22-L25](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.002/spack.yaml#L22-L25)), commit `1a6ffaaf34de370ed1d58205feb0fb7a5f63ff43` ([package.py L23](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.06.000/spack_repo/access/nri/packages/access_cice/package.py#L23)). `access-om3/2026.05.004`: `@CICE6.6.3-2` ([spack.yaml L27-L30](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.004/spack.yaml#L27-L30)), commit `2b267226f6c2a67a0e6bafcd4a1c0bd772850611` ([package.py L23](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.09.005/spack_repo/access/nri/packages/access_cice/package.py#L23)) |
| CICE5 | [ACCESS-NRI/cice5](https://github.com/ACCESS-NRI/cice5), forked from CICE-Consortium/CICE-svn-trunk ([README.md L2](https://github.com/ACCESS-NRI/cice5/blob/2026.07.000/README.md?plain=1#L2)) | `access-om2/2026.08.001`: `cice5@2026.07.000 io_type=PIO` ([spack.yaml L20-L23](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.001/spack.yaml#L20-L23)). `access-esm1p6/2026.04.002`: `cice5@2026.07.000` with its layout ([spack.yaml L30-L33](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L30-L33)). Commit `4c53bc72143eaa1b9c235d06de3b8ad80509f990` ([package.py L44](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.09.006/spack_repo/access/nri/packages/cice5/package.py#L44)) |
| CICE4 | [ACCESS-NRI/cice4](https://github.com/ACCESS-NRI/cice4) ([package.py L16](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.08.009/spack_repo/access/nri/packages/cice4/package.py#L16)) | `access-esm1p5/2024.12.1`: `cice4@git.access-esm1.5-2025.04.001=access-esm1.5` ([spack.yaml L16-L18](https://github.com/ACCESS-NRI/ACCESS-ESM1.5/blob/2024.12.1/spack.yaml#L16-L18)) |

## Decomposition

The `domain_nml` settings are the block size (`block_size_x`, `block_size_y`), the `distribution_type` that deals
blocks to ranks, the `processor_shape` of the `cartesian` type, the `distribution_wght` that weighs blocks and can
drop land blocks, and `max_blocks` per rank, `-1` meaning automatic
([ug_case_settings.rst L360-L403](https://github.com/CICE-Consortium/CICE/blob/CICE6.6.3/doc/source/user_guide/ug_case_settings.rst?plain=1#L360-L403);
[ug_implementation.rst L240-L250](https://github.com/CICE-Consortium/CICE/blob/CICE6.6.3/doc/source/user_guide/ug_implementation.rst?plain=1#L240-L250)).
The halo is one cell wide, hard-coded ([L206-L219](https://github.com/CICE-Consortium/CICE/blob/CICE6.6.3/doc/source/user_guide/ug_implementation.rst?plain=1#L206-L219)).
These are CICE6's documents. See [domain decomposition](../optimisation/domain-decomposition.md).

**CICE6** reads its grid and blocks from `ice_in` at run time. It runs on `ice_ntasks` ranks: the cap takes the
number of ranks from its ESMF VM, and its threads from `nthreads`
([ice_comp_nuopc.F90 L347-L361](https://github.com/ACCESS-NRI/CICE/blob/CICE6.6.3-1/cicecore/drivers/nuopc/cmeps/ice_comp_nuopc.F90#L347-L361)).
Its `openmp` variant defaults to off ([package.py L29](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.06.000/spack_repo/access/nri/packages/access_cice/package.py#L29)).
A reviewer advises against OpenMP: it "is buggy for MOM6 (crashes) and not performant for CICE6. Unsure about
CICE5/CICE4" (reviewer of this knowledge base, 2026-12-07, [comment](https://github.com/ACCESS-NRI/access-profiling-studies/pull/2#discussion_r4820265137)).
Changing the layout may need a new `max_blocks` ([Overview.md L55-L58](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/Overview.md?plain=1#L55-L58)).

| As of | Ranks (`ice_ntasks`, from rank 0) | Grid | Blocks | Distribution |
|---|---|---|---|---|
| `release-MC_25km_jra_ryf-2.0-beta` | 275, with ATM, CPL and ROF ([nuopc.runconfig L29-L55](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L29-L55)) | 1440 × 1152 | 30 × 27, `max_blocks = -1` | `roundrobin`, `latitude`, `square-ice`, all `maskhalo` on ([ice_in L70-L83](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/ice_in#L70-L83)) |
| `release-MCW_100km_era_iaf-1.0-beta` | 56 ([nuopc.runconfig L39-L42](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L39-L42)) | 360 × 324 | 15 × 20, `max_blocks = -1` | `roundrobin`, `slenderX1` ([ice_in L72-L83](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/ice_in#L72-L83)) |

access-profiling v0.3 notes that the 25 km release holds about 7.5 of its 30 × 27 blocks on each of its 275 ranks,
and its own presets aim at 5 to 8 blocks per rank
([om3.py L63-L69](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/om3.py#L63-L69)).

**CICE5**, up to `cice5@2026.07.000`, has its grid, block size and `max_blocks` compiled in, through the spack
variants `nxglob`, `nyglob`, `blckx`, `blcky` and `mxblcks`; the driver is `auscom` for ACCESS-OM2 and `access` for
ACCESS-ESM1.6
([package.py L59-L63, L98-L116](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.09.006/spack_repo/access/nri/packages/cice5/package.py#L59-L116);
[CMakeLists.txt L104-L109](https://github.com/ACCESS-NRI/cice5/blob/2026.07.000/CMakeLists.txt#L104-L109)).
The executable's name gives the driver, the grid and the block size
([L314](https://github.com/ACCESS-NRI/cice5/blob/2026.07.000/CMakeLists.txt#L314)). From `cice5@2026.10.000`, CICE5
reads them at run time, as CICE6 does: `nprocs`, the grid and the blocks are set in `domain_nml` of `cice_in.nml`,
and the executable is `cice_<driver>.exe`
([README.md L24-L49, L76-L81](https://github.com/ACCESS-NRI/cice5/blob/2026.10.000/README.md?plain=1#L24-L81)).
`max_blocks = -1` is then recommended, each task setting it to the blocks it owns; the `access` driver requires
`max_blocks == 1`, "exactly one block per task", and aborts at startup otherwise, while the `auscom` driver has no
such restriction ([L55-L74](https://github.com/ACCESS-NRI/cice5/blob/2026.10.000/README.md?plain=1#L55-L74)).
The README adds that the block sizes need not divide the grid, the decomposition being padded
([L52-L54](https://github.com/ACCESS-NRI/cice5/blob/2026.10.000/README.md?plain=1#L52-L54)), and a comment of the `access` driver says that blocks that overhang
are fine ([cpl_interface.F90 L198-L206](https://github.com/ACCESS-NRI/cice5/blob/2026.10.000/drivers/access/cpl_interface.F90#L198-L206)). That driver's coupling, though, gives each rank a box of
`nx_global/nprocsX` by `ny_global/nprocsY` points, in integer division ([L333-L337](https://github.com/ACCESS-NRI/cice5/blob/2026.10.000/drivers/access/cpl_interface.F90#L333-L337)): it is the
partition it gives OASIS ([L1491-L1496](https://github.com/ACCESS-NRI/cice5/blob/2026.10.000/drivers/access/cpl_interface.F90#L1491-L1496)), and the array it receives the fields of the atmosphere
and the ocean in ([L765, L814, L991](https://github.com/ACCESS-NRI/cice5/blob/2026.10.000/drivers/access/cpl_interface.F90#L765)). It then copies that box into the interior of the rank's block, of
`block_size_x` by `block_size_y` points ([L852-L853, L1024-L1025](https://github.com/ACCESS-NRI/cice5/blob/2026.10.000/drivers/access/cpl_interface.F90#L852-L853);
[ice_blocks.F90 L152-L155](https://github.com/ACCESS-NRI/cice5/blob/2026.10.000/source/ice_blocks.F90#L152-L155)). With one block per rank, the ranks laid out as
the blocks are, the box is smaller than the block whenever a block size does not divide the grid. A reviewer
reports: "For CICE5, max_blocks must be 1 (i.e., the block sizes must exactly divide the grid sizes) for ESM1.6,
and can be set to -1 for OM2" (reviewer of this knowledge base, 2026-12-07,
[comment](https://github.com/ACCESS-NRI/access-profiling-studies/pull/2#discussion_r4820118497); again on
2026-12-16, [comment](https://github.com/ACCESS-NRI/access-profiling-studies/pull/2#discussion_r4944915446)).
An open issue of cice5, opened on 2026-02-01, reports a related failure: with `cice5@2026.01.000` built with
`nxglob=360 nyglob=300 blckx=30 blcky=300 mxblcks=1`, ACCESS-ESM1.6's default then, setting `blckx=36` "(without
changing the runtime `nprocs`) fails for unknown reasons" ([issue 90](https://github.com/ACCESS-NRI/cice5/issues/90)).
That block size divides the grid, but makes 10 blocks for 12 ranks. With the 12 ranks and `slenderX1` of
`release-piControl-2.1` ([cice_in.nml L27-L29](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ice/cice_in.nml#L27-L29)),
the coupling above would give each rank a box 30 points wide, against blocks of 36. The code of the box is the same
at `2026.01.000` ([cpl_interface.F90 L316-L319](https://github.com/ACCESS-NRI/cice5/blob/2026.01.000/drivers/access/cpl_interface.F90#L316-L319)), and so is
`proc_decomposition`, which lays out the ranks ([ice_distribution.F90 L199-L333](https://github.com/ACCESS-NRI/cice5/blob/2026.01.000/source/ice_distribution.F90#L199-L333)).
`access-om2/2026.08.002` builds `cice5@2026.10.000`
([spack.yaml L20-L23](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.002/spack.yaml#L20-L23)), and
`access-esm1p6/2026.04.002` builds `cice5@2026.07.000` with `nxglob=360 nyglob=300 blckx=30 blcky=300 mxblcks=1`
([spack.yaml L30-L33](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L30-L33)).
In the layouts access-profiling v0.3 makes for ACCESS-ESM1.6, each rank holds one block spanning the whole y extent,
so CICE5 runs on a number of cores that divides 360 ([index.md L34-L37](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L34-L37)).

| As of | Ranks | Executable | `distribution_type`, `processor_shape` |
|---|---|---|---|
| `release-1deg_jra55_ryf-4.1` | 24 | `cice_auscom_360x300_15x300.exe` ([config.yaml L68-L76](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L68-L76)) | `cartesian`, `slenderX1` ([cice_in.nml L52-L60](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/ice/cice_in.nml#L52-L60)) |
| `release-025deg_jra55_ryf-4.1` | 361 | `cice_auscom_1440x1080_30x27.exe` ([config.yaml L65-L73](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/config.yaml#L65-L73)) | `roundrobin`, `square-ice` ([cice_in.nml L52-L60](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/ice/cice_in.nml#L52-L60)) |
| `release-01deg_jra55_ryf-4.1` | 722 | `cice_auscom_3600x2700_40x30.exe` ([config.yaml L66-L74](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/config.yaml#L66-L74)) | `sectrobin`, `square-ice` ([cice_in.nml L52-L60](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/ice/cice_in.nml#L52-L60)) |
| `release-piControl-2.1` (ESM1.6) | 12 | `cice_access_360x300_30x300.exe` ([config.yaml L85-L88](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L85-L88)) | `cartesian`, `slenderX1` ([cice_in.nml L26-L36](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ice/cice_in.nml#L26-L36)) |

**CICE4** has its grid, its blocks and its 12 ranks compiled into `cice_access_360x300_12x1_12p.exe`, so every
layout gives it 12 ranks ([index.md L106-L110](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L106-L110);
[config.yaml L89-L90](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/config.yaml#L89-L90)).

## Performance settings

- **Time step.** CICE6's `dt` is the driver's time step, which is the coupling step, and `dt` in `ice_in` has no
  effect ([ice_comp_nuopc.F90 L483-L506](https://github.com/ACCESS-NRI/CICE/blob/CICE6.6.3-1/cicecore/drivers/nuopc/cmeps/ice_comp_nuopc.F90#L483-L506);
  [NUOPC-driver.md L62-L65](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/NUOPC-driver.md?plain=1#L62-L65)):
  900 s in the 25 km release and 1800 s in the MCW release
  ([nuopc.runseq L2](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runseq#L2),
  [L2](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runseq#L2)). In ACCESS-OM2, CICE5's `dt` is
  replaced by libaccessom2's `ice_ocean_timestep`
  ([CICE_InitMod.F90 L144-L150](https://github.com/ACCESS-NRI/cice5/blob/2026.07.000/drivers/auscom/CICE_InitMod.F90#L144-L150);
  [ice_init.F90 L484-L486](https://github.com/ACCESS-NRI/cice5/blob/2026.07.000/source/ice_init.F90#L484-L486)):
  5400, 1350 and 300 s in the three releases
  ([accessom2.nml L10](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/accessom2.nml#L10),
  [L11](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/accessom2.nml#L11),
  [L13](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/accessom2.nml#L13);
  see [libaccessom2](libaccessom2.md)). The 0.1° release sets
  `ndtd = 2` and the others `ndtd = 1`, all with `ndte = 120` ([ndtd and ndte](../glossary.md#ndtd-and-ndte);
  [cice_in.nml L26, L103](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/ice/cice_in.nml#L26-L103)).
  ACCESS-ESM1.6 sets `dt = 3600` ([cice_in.nml L4](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ice/cice_in.nml#L4))
  and `dt_cice = 3600` ([input_ice.nml L9](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ice/input_ice.nml#L9)).
- **Blocks, as CICE6's guide puts it.** Blocks should probably not have fewer than about 8 to 10 cells each way, more
  square blocks cut communication, and 3 to 8 blocks per processor often give room for load balance
  ([ug_implementation.rst L660-L673](https://github.com/CICE-Consortium/CICE/blob/CICE6.6.3/doc/source/user_guide/ug_implementation.rst?plain=1#L660-L673)).
  The `maskhalo` options skip halo communication where there is no ice, and usually improve timings
  ([L803-L810](https://github.com/CICE-Consortium/CICE/blob/CICE6.6.3/doc/source/user_guide/ug_implementation.rst?plain=1#L803-L810)).
- **I/O.** CICE6 writes through [PIO](pio.md) with the `ICE_modelio` settings of `nuopc.runconfig` (one I/O task,
  box rearranger, `netcdf4p` as of the 25 km release, [L333-L343](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L333-L343);
  [pio.h L639](https://github.com/NCAR/ParallelIO/blob/39e558441197b0b98f69b989708b3df22a5d7438/src/clib/pio.h#L639)).
  ACCESS-OM2's CICE5 is built with PIO and writes `restart_format = 'pio'`
  ([cice_in.nml L35](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/ice/cice_in.nml#L35)).
  See [I/O](../optimisation/io.md), [coupled load balance](../optimisation/coupled-load-balance.md),
  [threading](../optimisation/threading.md) and [time stepping](../optimisation/time-stepping.md).

## Timers

CICE's timers are declared in `ice_timers.F90` and printed at the end of a run, with statistics over processes and
blocks. They overlap: Dynamics, Advection and Column do not overlap each other and hold most of the work
([ug_implementation.rst L1491-L1559](https://github.com/CICE-Consortium/CICE/blob/CICE6.6.3/doc/source/user_guide/ug_implementation.rst?plain=1#L1491-L1559)).
access-profiling reads them with `CICE5ProfilingParser`, which keeps only the statistics over processes
([log-formats.md L13, L23-L24](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L13-L24);
[cice5_parser.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/cice5_parser.py)).
In v0.3 it matches a timer name with `\w+`
([cice5_parser.py L64](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/cice5_parser.py#L64)),
so CICE5's `Cat Conv` timer, whose name has a space, is dropped; `main` reads it since pull request 142
([access-profiling](../tools/access-profiling.md#fixed-after-v03)).

- **CICE6** prints them into `log/ice.log` ([index.md L216](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L216);
  [ice_comp_nuopc.F90 L1284](https://github.com/ACCESS-NRI/CICE/blob/CICE6.6.3-1/cicecore/drivers/nuopc/cmeps/ice_comp_nuopc.F90#L1284)).
  The cap also times `cice_init_total`, `cice_run_total`, `cice_run_import` and `cice_run_export` (L385, L1092,
  L1209, L1238). An ACCESS3 build defines `CESMCOUPLED`
  ([CMakeLists.txt L83-L85](https://github.com/ACCESS-NRI/CICE/blob/CICE6.6.3-1/configuration/scripts/cmake/CMakeLists.txt#L83-L85)),
  so these calls go to the shared timing library ([cice_wrapper_mod.F90 L3-L4](https://github.com/ACCESS-NRI/CICE/blob/CICE6.6.3-1/cicecore/drivers/nuopc/cmeps/cice_wrapper_mod.F90#L3-L4)),
  which makes them ESMF trace regions (see [CMEPS](cmeps.md#timers)).
- **CICE5** writes them into `ice/ice_diag.d` ([index.md L50, L157](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L50)).
  Besides the standard timers, the `access` driver adds `Cpl_fromA`, `Cpl_toA`, `Cpl_fromO` and `Cpl_toO`, and the
  `auscom` driver `from_ocn`, `waiting_ocn`, `into_ocn`, `from_atm`, `waiting_atm`, `into_atm`, `ocn_halos`,
  `atm_halos` and `runoff_remap` ([ice_timers.F90 L176-L213](https://github.com/ACCESS-NRI/cice5/blob/2026.07.000/mpi/ice_timers.F90#L176-L213)).
  In ACCESS-OM2, CICE5 also has the libaccessom2 timers `ice_step`, `ocean_wait` and `coupling_step`
  ([CICE_RunMod.F90 L91-L97](https://github.com/ACCESS-NRI/cice5/blob/2026.07.000/drivers/auscom/CICE_RunMod.F90#L91-L97)),
  which [libaccessom2](libaccessom2.md#timers) turns on.
- **CICE4** writes `ice/ice_diag.d` in CICE5's format ([index.md L121](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L121)).

## Findings

- Through the index: [ACCESS-OM2](../INDEX.md#findings-access-om2), [ACCESS-OM3](../INDEX.md#findings-access-om3),
  [ACCESS-rOM3](../INDEX.md#findings-access-rom3), [ACCESS-ESM1.5](../INDEX.md#findings-access-esm15),
  [ACCESS-ESM1.6](../INDEX.md#findings-access-esm16), [ACCESS-CM3](../INDEX.md#findings-access-cm3).
- Studies that time CICE: [dev-MC_25km_jra_ryf](../studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md),
  [dev-MCW_100km_era_iaf](../studies/access-model-scaling/ACCESS-OM3/dev-MCW_100km_era_iaf.md) and
  [panan4km_iceshelf](../studies/access-model-scaling/ACCESS-rOM3/panan4km_iceshelf.md).
  [piControl-2.0](../studies/access-model-scaling/ACCESS-ESM1.6/piControl-2.0.md) varies CICE5's cores but times only
  the whole model.

## Open questions

- access-profiling v0.3 says ACCESS-ESM1.6's sea ice runs `cice_access.exe` and reads its blocks from
  `ice/cice_in.nml` ([index.md L39-L43](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L39-L43)),
  while `release-piControl-2.1` runs `cice_access_360x300_30x300.exe`
  ([access-profiling issue 140](https://github.com/ACCESS-NRI/access-profiling/issues/140)). After v0.3, its `main`
  says that no release up to `access-esm1p6/2026.04.002` installs `cice_access.exe`, and that the prereleases of
  ACCESS-ESM1.6 pull request 221 do ([ACCESS-ESM1.6](../models/access-esm1.6.md)).
- Whether CICE6's guidance on block sizes holds for the CICE4 and CICE5 forks was not checked; CICE4's source was
  not read.
- Whether ACCESS-ESM1.6 with `cice5@2026.10.000` aborts, or runs with wrong coupling fields, when a block size does
  not divide the grid was not tested: only its code was read ([above](#decomposition)), and the README and a comment
  of that code say such blocks are fine. The cause of the failure that cice5 issue 90 reports for a related case was
  not found either ([above](#decomposition)).
- No ACCESS build checked here turns on CICE's OpenMP, and no measurement of it in these configurations was found;
  a reviewer reports that it does not perform for CICE6 ([above](#decomposition)).
