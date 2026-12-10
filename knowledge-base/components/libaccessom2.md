---
summary: libaccessom2, the library linked into every ACCESS-OM2 component, with the YATM data atmosphere, the shared ice_ocean_timestep and optional simple timers
models: [ACCESS-OM2]
components: [libaccessom2]
tags: [coupling, time-stepping, timers]
obtained_with:
  - configuration: ACCESS-NRI/access-om2-configs@release-1deg_jra55_ryf-4.1
    model_version: access-om2/2026.08.001
  - configuration: ACCESS-NRI/access-om2-configs@release-025deg_jra55_ryf-4.1
    model_version: access-om2/2026.08.001
  - configuration: ACCESS-NRI/access-om2-configs@release-01deg_jra55_ryf-4.1
    model_version: access-om2/2026.08.001
---

# libaccessom2

libaccessom2 is a library linked into all the components of [ACCESS-OM2](../models/access-om2.md): YATM,
[CICE5](cice.md) and [MOM5](mom5.md). It gives them a simplified interface to [OASIS3-MCT](oasis3-mct.md), date
handling, logging and simple performance timers, keeps their configuration in step, and reads the common
configuration file, `accessom2.nml`
([README.md L4-L12](https://github.com/ACCESS-NRI/libaccessom2/blob/2026.08.000/README.md?plain=1#L4-L12)).
The same repository holds YATM, the data atmosphere, which keeps track of the model time, reads the atmospheric
forcing and delivers it to the other components through OASIS3-MCT
([L44-L46](https://github.com/ACCESS-NRI/libaccessom2/blob/2026.08.000/README.md?plain=1#L44-L46)).

## Source

- The repository is [ACCESS-NRI/libaccessom2](https://github.com/ACCESS-NRI/libaccessom2)
  ([package.py L11-L15](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.09.006/spack_repo/access/nri/packages/libaccessom2/package.py#L11-L15)).
- As of `access-om2/2026.08.001` it is `libaccessom2@2026.08.000`
  ([spack.yaml L27-L29](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.001/spack.yaml#L27-L29)), commit
  `83b27fe9317650d340d8544b56994b93b4826296` in access-spack-packages 2026.09.006, the tag the environment names
  ([package.py L20-L24](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.09.006/spack_repo/access/nri/packages/libaccessom2/package.py#L20-L24);
  [spack.yaml L72-L75](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.001/spack.yaml#L72-L75)).

## Decomposition

YATM is a single process, which is why it regrids the river runoff itself
([README.md L56-L58](https://github.com/ACCESS-NRI/libaccessom2/blob/2026.08.000/README.md?plain=1#L56-L58)). The three
releases give it `ncpus: 1`
([1° config.yaml L39-L45](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L39-L45);
[0.25° L36-L42](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/config.yaml#L36-L42);
[0.1° L37-L43](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/config.yaml#L37-L43)),
and access-profiling gives it one core in every layout
([index.md L135](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L135)).
MOM5 and CICE5 are decomposed on their own: see [MOM5](mom5.md#decomposition) and [CICE](cice.md#decomposition).

## Performance settings

- **`ice_ocean_timestep`** in `accessom2_nml` sets MOM5's baroclinic time step, CICE's thermodynamic time step and
  the MOM–CICE coupling interval, in seconds
  ([accessom2.nml L4-L5](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/accessom2.nml#L4-L5)).
  Its default is 300 s ([accessom2.F90 L158-L161](https://github.com/ACCESS-NRI/libaccessom2/blob/2026.08.000/libcouple/src/accessom2.F90#L158-L161)).

| As of | `ice_ocean_timestep` | What the comments say | `restart_period` |
|---|---|---|---|
| `release-1deg_jra55_ryf-4.1` | 5400 s | usually stable, including the spin-up from rest ([L6-L10](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/accessom2.nml#L6-L10)) | 5 years ([L19](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/accessom2.nml#L19)) |
| `release-025deg_jra55_ryf-4.1` | 1350 s | should be stable from rest; 1800 s could be tried after a year or two ([L6-L11](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/accessom2.nml#L6-L11)) | 2 years ([L20](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/accessom2.nml#L20)) |
| `release-01deg_jra55_ryf-4.1` | 300 s | stable from rest but very slow; after the first few months, increase to 450 s, then 540 s (or 600 s) for throughput, decreasing it occasionally if unstable ([L6-L13](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/accessom2.nml#L6-L13)) | 3 months ([L22](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/accessom2.nml#L22)) |

The comments also say the step is normally a factor of the 3-hour JRA55-do forcing period, 10800 s.
See [time stepping](../optimisation/time-stepping.md).

## Timers

- **Turning them on.** `enable_simple_timers` in `accessom2_nml` is `.false.` by default
  ([accessom2.F90 L121-L125, L158-L161](https://github.com/ACCESS-NRI/libaccessom2/blob/2026.08.000/libcouple/src/accessom2.F90#L121-L161)),
  and none of the three releases sets it
  ([accessom2.nml L1-L11](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/accessom2.nml#L1-L11);
  [0.25° L1-L12](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/accessom2.nml#L1-L12);
  [0.1° L1-L14](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/accessom2.nml#L1-L14)).
- **Where they are written.** Each timer writes its minimum, maximum, mean, variance and count as `INFO` messages
  ([simple_timer.F90 L118-L142](https://github.com/ACCESS-NRI/libaccessom2/blob/2026.08.000/libutil/src/simple_timer.F90#L118-L142)),
  at the end of the run in YATM and CICE5
  ([atm.F90 L208-L215](https://github.com/ACCESS-NRI/libaccessom2/blob/2026.08.000/atm/src/atm.F90#L208-L215);
  [CICE_RunMod.F90 L258-L260](https://github.com/ACCESS-NRI/cice5/blob/2026.07.000/drivers/auscom/CICE_RunMod.F90#L258-L260)),
  into `log/<model>.pe<NNNNN>.log` ([logger.F90 L61-L66](https://github.com/ACCESS-NRI/libaccessom2/blob/2026.08.000/libutil/src/logger.F90#L61-L66);
  [accessom2.F90 L232-L233](https://github.com/ACCESS-NRI/libaccessom2/blob/2026.08.000/libcouple/src/accessom2.F90#L232-L233)).
  The logger writes a message only at or above `log_level`, which defaults to `ERROR`, so the timers need
  `log_level` `INFO` or `DEBUG` ([logger.F90 L39-L53, L82](https://github.com/ACCESS-NRI/libaccessom2/blob/2026.08.000/libutil/src/logger.F90#L39-L82)).
  The releases set `DEBUG` ([accessom2.nml L2](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/accessom2.nml#L2);
  [0.25° L2](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/accessom2.nml#L2);
  [0.1° L2](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/accessom2.nml#L2)).
- **Which regions.** YATM (`matmxx`) times `field_read`, `ice_wait`, `init_runoff`, `remap_runoff`, `coupler_put`,
  `init_model`, `init_oasis` and `parse_forcing_fields`
  ([atm.F90 L56, L59-L75](https://github.com/ACCESS-NRI/libaccessom2/blob/2026.08.000/atm/src/atm.F90#L56-L75)).
  CICE5 times `ice_step`, `ocean_wait` and `coupling_step`
  ([CICE_RunMod.F90 L91-L97](https://github.com/ACCESS-NRI/cice5/blob/2026.07.000/drivers/auscom/CICE_RunMod.F90#L91-L97)).
- **Reading them.** access-profiling v0.3 has no parser for them
  ([log-formats.md L9-L18](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L9-L18)):
  "YATM writes no timers that this package reads"
  ([index.md L160](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L160)).
  For ACCESS-OM2 it reads MOM5's FMS clocks and CICE5's own timers
  instead ([index.md L154-L160](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L154-L160)).

See [reading timers](../methodology/reading-timers.md).

## Findings

- Through the index: [ACCESS-OM2](../INDEX.md#findings-access-om2).

## Open questions

- What `log_level = 'DEBUG'` costs in run time, compared with the default `ERROR`, was not found in a source.
- What the time YATM spends in `ice_wait` says about the balance of the components was not found in a source.
