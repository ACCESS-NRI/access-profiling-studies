---
summary: PIO (ParallelIO), the netCDF I/O library of CMEPS, CDEPS and CICE6 in ACCESS-OM3 and rOM3, and of CICE5 in ACCESS-OM2; I/O tasks, rearrangers, iotypes
models: [ACCESS-OM3, ACCESS-rOM3, ACCESS-OM2]
components: [PIO, CMEPS, CDEPS, CICE5, CICE6]
tags: [io]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@release-MC_25km_jra_ryf-2.0-beta
    model_version: access-om3/2026.05.002
  - configuration: ACCESS-NRI/access-om3-configs@release-MCW_100km_era_iaf-1.0-beta
    model_version: access-om3/2026.05.004
  - configuration: ACCESS-NRI/access-om3-configs@373e97c247de27489846a715889822d6ba160290
    branch: dev-MC_panan4km_jra_iaf+isf
    model_version: access-om3/2026.11.000
  - configuration: claireyung/access-om3-configs@b4372bea8f614b57a82e4cbcb427a2f71f2d39e6
    branch: access-rom3-panan4km-iceshelf
    model_version: access-om3/pr189-19
  - configuration: ACCESS-NRI/access-om2-configs@release-1deg_jra55_ryf-4.1
    model_version: access-om2/2026.08.001
  - configuration: ACCESS-NRI/access-om2-configs@release-025deg_jra55_ryf-4.1
    model_version: access-om2/2026.08.001
  - configuration: ACCESS-NRI/access-om2-configs@release-01deg_jra55_ryf-4.1
    model_version: access-om2/2026.08.001
---

# PIO

PIO gives a netCDF-like interface in which every process writes as if in parallel, while a set of I/O tasks does
the data access. In the intracomm mode the I/O tasks are a subset of the compute tasks; in the async mode they are
dedicated to I/O ([Introduction.txt L20-L28](https://github.com/NCAR/ParallelIO/blob/39e558441197b0b98f69b989708b3df22a5d7438/doc/source/Introduction.txt#L20-L28)).
In [ACCESS-OM3](../models/access-om3.md) and [ACCESS-rOM3](../models/access-rom3.md), the [CMEPS](cmeps.md) driver
sets up PIO for each component, and the mediator, the [CDEPS](cdeps.md) data components and [CICE6](cice.md) take
their component's I/O system from it
([med_io_mod.F90 L176-L177](https://github.com/ACCESS-NRI/CMEPS/blob/2ebe617317e07700df8a2e96f2f79165a83c5a5a/mediator/med_io_mod.F90#L176-L177);
[dshr_mod.F90 L288-L291](https://github.com/ACCESS-NRI/CDEPS/blob/6a21caa1d2b6a47a10c77e8017045fa231f5a2ad/dshr/dshr_mod.F90#L288-L291);
[CICE6 ice_pio.F90 L81-L83](https://github.com/ACCESS-NRI/CICE/blob/CICE6.6.3-1/cicecore/cicedyn/infrastructure/io/io_pio2/ice_pio.F90#L81-L83)).
[MOM6](mom6.md) writes through FMS instead. In [ACCESS-OM2](../models/access-om2.md), [CICE5](cice.md) writes
through PIO.

## Source

- Upstream is [NCAR/ParallelIO](https://github.com/NCAR/ParallelIO). As of `access-om3/2026.05.002`,
  `access-om3/2026.05.004` and `access-om2/2026.08.001` it is `parallelio@2.6.8`
  ([OM3 spack.yaml L58-L60](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.002/spack.yaml#L58-L60);
  [L63-L65](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.004/spack.yaml#L63-L65);
  [OM2 spack.yaml L41-L43](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.001/spack.yaml#L41-L43)), whose tag
  `pio2_6_8` is commit [`39e558441197b0b98f69b989708b3df22a5d7438`](https://github.com/NCAR/ParallelIO/tree/39e558441197b0b98f69b989708b3df22a5d7438).
  `access-om3/pr189-19` and `access-om3/2026.11.000` have it too
  ([spack.yaml L65-L67](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/1e97b1e14d0fc877efb0a34a7801ebae55056adb/spack.yaml#L65-L67);
  [L64-L66](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.11.000/spack.yaml#L64-L66)).
- In ACCESS-OM3, access3-share and `access-cice io_type=PIO` depend on it
  ([access3_share package.py L39-L43](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.06.000/spack_repo/access/nri/packages/access3_share/package.py#L39-L43);
  [access_cice L55](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.06.000/spack_repo/access/nri/packages/access_cice/package.py#L55)).
  In ACCESS-OM2, `cice5 io_type=PIO` depends on `parallelio~pnetcdf~timing~shared`
  ([cice5 package.py L84-L86](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.09.006/spack_repo/access/nri/packages/cice5/package.py#L84-L86);
  [OM2 spack.yaml L20-L23](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.001/spack.yaml#L20-L23)).

## Decomposition

PIO moves data from the compute tasks to the I/O tasks with one of two rearrangers
([pio.h L636-L643](https://github.com/NCAR/ParallelIO/blob/39e558441197b0b98f69b989708b3df22a5d7438/src/clib/pio.h#L636-L643);
[Decomp.txt L16-L34, L72-L83](https://github.com/NCAR/ParallelIO/blob/39e558441197b0b98f69b989708b3df22a5d7438/doc/source/Decomp.txt#L16-L83)):

- **Box (1)** arranges the data on the I/O tasks to suit the netCDF library. It is well balanced, but each compute
  task may send to several I/O tasks, and when every task is an I/O task it needs an all-to-all communication.
- **Subset (2)** ties each I/O task to its own subset of compute tasks, so that each compute task sends to one I/O
  task. The data on an I/O task may not be contiguous in the file, which can need more calls to the netCDF library.

## Performance settings

**ACCESS-OM3 and ACCESS-rOM3.** Each component's `<COMP>_modelio` section of `nuopc.runconfig` sets
`pio_numiotasks`, `pio_stride`, `pio_root`, `pio_rearranger` and `pio_typename`. If they are out of range, the
driver sets the stride to ESMF's `ssiLocalPetCount` (at most the component's PETs), the I/O tasks to the component's
PETs divided by the stride, and the root to 0 ([driver_pio_mod.F90 L304-L334, L366-L368](https://github.com/ACCESS-NRI/CMEPS/blob/2ebe617317e07700df8a2e96f2f79165a83c5a5a/cesm/nuopc_cap_share/driver_pio_mod.F90#L304-L368)).
It writes each component's PIO settings at the top of that component's log (L370-L371). `DRIVER_attributes` set the
rearrangers' communication, such as `pio_rearr_comm_type = p2p`
([nuopc.runconfig L7-L17](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L7-L17)).

PIO puts the I/O task `i`, from 0, of a component of `n` ranks on its rank `(pio_root + i × pio_stride) mod n`,
wrapping round, and refuses settings where `pio_numiotasks × pio_stride > n`
([pioc.c L1306, L1365](https://github.com/NCAR/ParallelIO/blob/39e558441197b0b98f69b989708b3df22a5d7438/src/clib/pioc.c#L1306-L1365); the driver passes `pio_root` as the base,
[driver_pio_mod.F90 L366-L368](https://github.com/ACCESS-NRI/CMEPS/blob/2ebe617317e07700df8a2e96f2f79165a83c5a5a/cesm/nuopc_cap_share/driver_pio_mod.F90#L366-L368)).
The check counts a whole stride after the last I/O task, so it refuses tasks that would fit: on 1092 ranks with a
stride of 104 and a root of 1, an 11th task would sit on rank 1041, but 11 × 104 = 1144 > 1092. An issue of
ParallelIO reports this and proposes `(num_iotasks - 1) * stride >= num_comptasks` as the check
([issue 1986](https://github.com/NCAR/ParallelIO/issues/1986#issuecomment-7175793451)); the issue and a linked pull
request were open on 2026-12-10. A reviewer puts it as: "only *full* nodes are accounted for" (reviewer of this
knowledge base, 2026-12-07, [comment](https://github.com/ACCESS-NRI/access-profiling-studies/pull/2#discussion_r4820718207)).
The ACCESS-OM3 documentation says to use `netcdf4p` for parallel I/O, not `netcdf4c` (deprecated) or `pnetcdf` (not
in the dependencies); `netcdf` uses one PE; and MOM6 ignores `OCN_modelio`, its I/O being set in `fms2_io_nml` of
`input.nml` ([Overview.md L59-L64](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/Overview.md?plain=1#L59-L64)).

| As of | MED | ATM | ICE | ROF | WAV |
|---|---|---|---|---|---|
| `release-MC_25km_jra_ryf-2.0-beta` ([L309-L367](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L309-L367)) | 4, subset | 1, box | 1, box | 1, subset | none |
| `release-MCW_100km_era_iaf-1.0-beta` ([L318-L391](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L318-L391)) | 4, subset | 1, box | 1, box | 1, subset | 1, box |
| rOM3 `dev-MC_panan4km_jra_iaf+isf` at `373e97c` ([L309-L366](https://github.com/ACCESS-NRI/access-om3-configs/blob/373e97c247de27489846a715889822d6ba160290/nuopc.runconfig#L309-L366)) | 10, box | 1, box | 10, box | 1, subset | none |

The table gives the I/O tasks and the rearranger. All of these use `netcdf4p` and `pio_root = 1`, and a stride of 1,
except the mediator and CICE6 of rOM3, whose stride of 104 puts one I/O task on each node of `normalsr`. That branch
moved its mediator to the box rearranger, and both to 10 I/O tasks, on 2026-11-26, for issue 1901 of
access-om3-configs
([0d695e4](https://github.com/ACCESS-NRI/access-om3-configs/commit/0d695e40ea71765bfc64607045aa93885d580f83),
[068e89e](https://github.com/ACCESS-NRI/access-om3-configs/commit/068e89e601e4f2350aa3a968403d46e8225fb32b)).
The fork that the [rOM3 study](../studies/access-model-scaling/ACCESS-rOM3/panan4km_iceshelf.md) ran gave its mediator
4 I/O tasks, subset, and CICE6 one, box, all with a stride of 1
([L310-L367](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/nuopc.runconfig#L310-L367);
[ACCESS-rOM3](../models/access-rom3.md#configurations-and-versions)). No configuration sets async I/O tasks
(`pio_asyncio_ntasks = 0`,
[L48-L50](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L48-L50);
[MCW L48-L50](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L48-L50);
[rOM3 L48-L50](https://github.com/ACCESS-NRI/access-om3-configs/blob/373e97c247de27489846a715889822d6ba160290/nuopc.runconfig#L48-L50)).

**ACCESS-OM2.** CICE5 fixes its own settings in the code: `netcdf4p`, a stride of 1, every CICE5 task an I/O task,
and the box rearranger ([ice_pio.F90 L36, L45-L56](https://github.com/ACCESS-NRI/cice5/blob/2026.07.000/io_pio/ice_pio.F90#L36-L56)).
The releases write its restarts with `restart_format = 'pio'`
([cice_in.nml L35](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/ice/cice_in.nml#L35);
[0.25° L35](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/ice/cice_in.nml#L35);
[0.1° L35](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/ice/cice_in.nml#L35)),
and pass `--mca io ompio --mca io_ompio_num_aggregators 1` to MPI
([config.yaml L91-L93](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L91-L93);
the 0.25° and 0.1° releases too:
[L89-L91](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/config.yaml#L89-L91),
[L90-L92](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/config.yaml#L90-L92)).

See [I/O](../optimisation/io.md).

## Timers

PIO writes no timers that access-profiling reads
([log-formats.md L9-L18](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L9-L18)),
and ACCESS-OM2 builds it with `~timing`. The time spent in I/O shows in the components' own timers: CICE's
`ReadWrite` (reading and writing files) and `History`
([ug_implementation.rst L1540-L1544](https://github.com/CICE-Consortium/CICE/blob/CICE6.6.3/doc/source/user_guide/ug_implementation.rst?plain=1#L1540-L1544);
[CICE5 ice_timers.F90 L187-L189](https://github.com/ACCESS-NRI/cice5/blob/2026.07.000/mpi/ice_timers.F90#L187-L189)),
and the CDEPS stream regions, such as `datm_strd_adv_readLBUB` (see [CDEPS](cdeps.md#timers)).
See [reading timers](../methodology/reading-timers.md).

## Findings

- Through the index: [ACCESS-OM3](../INDEX.md#findings-access-om3), [ACCESS-rOM3](../INDEX.md#findings-access-rom3),
  [ACCESS-OM2](../INDEX.md#findings-access-om2).

## Open questions

- Whether the PIO of the ACCESS-OM3 build has its timing turned on, and where it would write, was not checked.
- How the number of I/O tasks or the OMPIO aggregators change the run time was not found in a source for these
  configurations, beyond the 8 km and 25 km runs of the mediator's rearranger and CICE6's I/O tasks on
  [I/O](../optimisation/io.md).
- Whether WW3 uses the PIO settings of `WAV_modelio` was not established (see [WW3](ww3.md#open-questions)).
- `ESMF_Profile.summary` times the mediator's restart writes as `[MED] med_phases_restart_write`
  ([1901](https://github.com/ACCESS-NRI/access-om3-configs/issues/1901)); whether it times the history phase on its
  own was not checked.
