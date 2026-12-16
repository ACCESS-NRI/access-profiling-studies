---
summary: The UM atmosphere (UM7 in ACCESS-ESM1.5 and ESM1.6, UM13 in AM3 and rAM3), split over an x-by-y grid of processes with one subdomain each
models: [ACCESS-ESM1.5, ACCESS-ESM1.6, ACCESS-AM3, ACCESS-rAM3, ACCESS-CM3]
components: [UM]
tags: [decomposition, layout, time-stepping, coupling, timers]
obtained_with:
  - configuration: ACCESS-NRI/access-esm1.6-configs@release-piControl-2.1
    model_version: access-esm1p6/2026.04.002
  - configuration: ACCESS-NRI/access-esm1.5-configs@release-preindustrial+concentrations-2.0
    model_version: access-esm1p5/2024.12.1
---

# UM

The Unified Model (UM) is the atmosphere of the ACCESS models that have one. [ACCESS-ESM1.5](../models/access-esm1.5.md)
and [ACCESS-ESM1.6](../models/access-esm1.6.md) run UM 7.3 under payu, coupled to [MOM5](mom5.md) and [CICE](cice.md)
through [OASIS3-MCT](oasis3-mct.md) ([um_env.yaml L18](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/atmosphere/um_env.yaml#L18);
ESM1.5 [L18](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/atmosphere/um_env.yaml#L18);
[spack.yaml L24-L28](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L24-L28);
[spack.yaml L26-L28](https://github.com/ACCESS-NRI/ACCESS-ESM1.5/blob/2024.12.1/spack.yaml#L26-L28)).
[ACCESS-AM3](../models/access-am3.md), [ACCESS-rAM3](../models/access-ram3.md) and [ACCESS-CM3](../models/access-cm3.md)
run the UM from Rose/Cylc suites ([index.md L252-L265](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L252-L265)),
UM 13 in ACCESS-AM3 and ACCESS-rAM3 ([spack.yaml L20-L22](https://github.com/ACCESS-NRI/ACCESS-AM3/blob/2026.08.002/spack.yaml#L20-L22);
[spack.yaml L10-L13](https://github.com/ACCESS-NRI/ACCESS-rAM3/blob/2025.08.000/spack.yaml#L10-L13)).
The configurations of ACCESS-AM3 (`access-am3-configs`) are private and were not available for this page, so its
settings are not given here.

## Source

- **UM7.** Spack builds it from [ACCESS-NRI/UM7](https://github.com/ACCESS-NRI/UM7)
  ([package.py L20-L21](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.08.009/spack_repo/access/nri/packages/um7/package.py#L20-L21)),
  which is private and could not be cloned for this page. As of `access-esm1p6/2026.04.002` it is
  `um7@2026.04.002` with `gcom4@2025.08.000` ([spack.yaml L34-L36, L56-L58](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L34-L58));
  as of `access-esm1p5/2024.12.1`, `um7@git.2024.10.17=access-esm1.5`
  ([spack.yaml L19-L21](https://github.com/ACCESS-NRI/ACCESS-ESM1.5/blob/2024.12.1/spack.yaml#L19-L21)).
  The executable is `um_hg3.exe` ([config.yaml L39-L42](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L39-L42)).
- **UM13.** As of `access-am3/2026.08.002`, ACCESS-AM3 builds `um@13.8` with `model="vn13p8-am"`, the JULES, UM and
  UKCA references it names, `+cable` and `gcom@8.4`, from the spack scope `ukmo-restricted-scope`
  ([spack.yaml L12, L19-L28, L50-L52](https://github.com/ACCESS-NRI/ACCESS-AM3/blob/2026.08.002/spack.yaml#L12-L52);
  [package.py L13-L25](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.07.013/spack_repo/access/nri/packages/um/package.py#L13-L25)).

## Decomposition

The UM divides its horizontal grid over a two-dimensional grid of processes, one subdomain per rank
([components.py L79-L83](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/components.py#L79-L83)).
In the payu configurations, `atmosphere/um_env.yaml` gives the process grid, and `UM_NPES` and the atmosphere's
`ncpus` in `config.yaml` its product.

| As of | `UM_ATM_NPROCX` × `UM_ATM_NPROCY` | `UM_NPES`, `ncpus` |
|---|---|---|
| `release-piControl-2.1` (ESM1.6) | 16 × 16 ([um_env.yaml L12-L15](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/atmosphere/um_env.yaml#L12-L15)) | 256 ([config.yaml L41](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L41)) |
| `release-preindustrial+concentrations-2.0` (ESM1.5) | 16 × 15 ([um_env.yaml L12-L15](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/atmosphere/um_env.yaml#L12-L15)) | 240 ([config.yaml L37](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/config.yaml#L37)) |

- The grid is N96, 192 × 144, in both ([index.md L30, L102](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L30)).
  ACCESS-ESM1.6 runs one thread per rank ([index.md L34](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L34)).
- ACCESS-ESM1.6's `NLST_MPP` sets `extended_halo_size_EW=4`, `extended_halo_size_NS=5` and `gcom_coll_limit=64`
  ([namelists L235-L239](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/atmosphere/namelists#L235-L239)).
- access-profiling v0.3 states that the UM requires an even number of processes along x, and gives every UM layout
  it searches that, with subdomains at most four times longer than wide
  ([components.py L34-L50, L82](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/components.py#L34-L82)).
- In the suites, access-profiling v0.3 sets the layout through `MAIN_ATM_PROCX` and `MAIN_ATM_PROCY`, threads
  through `MAIN_OMPTHR_ATM` and the I/O server through `MAIN_IOS_NPROC` (ACCESS-AM3); through
  `rg01_rs01_m01_nproc` and `rg01_rs02_m01_nproc`, one per nest (ACCESS-rAM3); and through `ATM_NPROCX`,
  `ATM_NPROCY` and `FLUME_IOS_NPROC` (ACCESS-CM3) ([index.md L261-L265](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L261-L265)).

See [domain decomposition](../optimisation/domain-decomposition.md), [threading](../optimisation/threading.md) and
[process placement](../optimisation/process-placement.md).

## Performance settings

As of `release-piControl-2.1` (the ESM1.5 release has the same values, except segment sizes of 80:
[L581, L645, L647](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/atmosphere/namelists#L581-L647)):

- **Time step.** `STEPS_PER_PERIODim=48` in a period of `SECS_PER_PERIODim=86400` s
  ([namelists L208-L209](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/atmosphere/namelists#L208-L209);
  ESM1.5 [L209-L210](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/atmosphere/namelists#L209-L210)).
- **Radiation and segments.** `A_SW_RADSTEP=6` and `A_LW_RADSTEP=6`
  ([L252-L253](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/atmosphere/namelists#L252-L253));
  `A_CONVECT_SEG_SIZE=20` ([L578](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/atmosphere/namelists#L578)),
  `A_SW_SEG_SIZE=20` and `A_LW_SEG_SIZE=20` ([L642-L644](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/atmosphere/namelists#L642-L644)).
  A reviewer recalls that the "segment sizes were an important optimisation" (reviewer of this knowledge base,
  2026-12-07, [comment](https://github.com/ACCESS-NRI/access-profiling-studies/pull/2#discussion_r4821030622)).
  The reviewer's source is [issue 233](https://github.com/ACCESS-NRI/access-esm1.6-configs/issues/233) of access-esm1.6-configs, open from 2025-10-15 to 2025-12-04, which
  compared sizes from 8 to 128 in runs of ACCESS-ESM1.6's pre-industrial and AMIP configurations of the time; it
  names no model version, module or queue. In the AMIP configuration on 208 cores, with all three sizes at 20,
  the best of three runs did 25.0 simulated years a day, against 21.7 with 80
  ([comment](https://github.com/ACCESS-NRI/access-esm1.6-configs/issues/233#issuecomment-3539521814)). With 24, `AP2 Convection` took 265.60 s instead of 423.85 s, and
  `AP1 Radiation` 187.47 s instead of 239.21 s ([comment](https://github.com/ACCESS-NRI/access-esm1.6-configs/issues/233#issuecomment-3539528015)). In the pre-industrial
  configuration on 416 cores, the sizes alone moved the throughput by at most 0.1 of a year a day, from 21.3 with 80
  ([comment](https://github.com/ACCESS-NRI/access-esm1.6-configs/issues/233#issuecomment-3408569946)). The configurations took sizes of 20, together with a layout on 5
  nodes, in commit [`8e8e868`](https://github.com/ACCESS-NRI/access-esm1.6-configs/commit/8e8e868cc33c8ea6bb8f33c15b75c466f58aa605)
  of 2025-11-19, which `release-piControl-1.0` and later contain ([comment](https://github.com/ACCESS-NRI/access-esm1.6-configs/issues/233#issuecomment-3614280004)).
  The UM source and documentation were not available, so this page does not say what they change.
- **Coupling.** The atmosphere and the sea ice exchange fields every 10800 s
  ([input_ice.nml L8](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ice/input_ice.nml#L8);
  [namcouple L194](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/coupler/namcouple#L194)).
  See [coupled load balance](../optimisation/coupled-load-balance.md) and [time stepping](../optimisation/time-stepping.md).

## Timers

- Both releases set `LTIMER=.TRUE.` and `L_IO_TIMER=.TRUE.` in `&NLSTCALL`
  ([namelists L82-L96](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/atmosphere/namelists#L82-L96);
  ESM1.5 [L95-L96](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/atmosphere/namelists#L95-L96)).
  A reviewer says that "LTIMER adds in the timers, and a final section with timings just before UM finishes
  completely" (reviewer of this knowledge base, 2026-12-07, [comment](https://github.com/ACCESS-NRI/access-profiling-studies/pull/2#discussion_r4821337306)).
  The UM writes an inclusive timer summary into the standard output of rank 0
  ([log-formats.md L14](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L14)).
  In a payu run that file is `atmosphere/<UM_STDOUT_FILE>0`, here `atm.fort6.pe0`
  ([index.md L47](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L47);
  [um_env.yaml L17](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/atmosphere/um_env.yaml#L17)).
- access-profiling reads the inclusive timers with `UMProfilingParser`, whose regions are named like
  `AS3 Atmos_Phys2` (UM7) and `U_MODEL_4A` (UM13), and the maximum elapsed wallclock time with
  `UMTotalRuntimeParser` ([log-formats.md L14-L15](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L14-L15);
  [um_parser.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/um_parser.py)).
  For the suites it reads each task's log into `<task>_cycle<cycle>_UM_regions` and `<task>_cycle<cycle>_UM_total`
  ([index.md L267-L268](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L267-L268)).
  See [reading timers](../methodology/reading-timers.md).

## Findings

- Through the index: [ACCESS-ESM1.5](../INDEX.md#findings-access-esm15), [ACCESS-ESM1.6](../INDEX.md#findings-access-esm16),
  [ACCESS-AM3](../INDEX.md#findings-access-am3), [ACCESS-rAM3](../INDEX.md#findings-access-ram3),
  [ACCESS-CM3](../INDEX.md#findings-access-cm3).
- Studies that time the UM: [n96e](../studies/access-model-scaling/ACCESS-AM3/release-n96e-3.0/nci_access_am3.md),
  [n512e](../studies/access-model-scaling/ACCESS-AM3/release-n512e-1.0/nci_access_am3.md) and
  [u-by395](../studies/access-model-scaling/ACCESS-rAM3/u-by395/nci_access_ram3.md).
  [piControl-2.0](../studies/access-model-scaling/ACCESS-ESM1.6/piControl-2.0.md) varies UM7's layout but times only
  the whole model.

## Open questions

- The even number of processes along x comes from access-profiling; it was not checked against the UM's source or
  documentation, which were not available.
- What `NLST_MPP`, `UM_SECTOR_SIZE` and the radiation steps do to the run time was not checked.
- The runs of issue 233 on the segment sizes ([above](#performance-settings)) are not packaged as a study, and the
  issue does not give the model version they ran.
- That `LTIMER` is what turns the timer summary on, which a reviewer says ([above](#timers)), and what `L_IO_TIMER`
  adds, were not checked in the UM source.
- The layouts, threads and I/O server of the ACCESS-AM3, ACCESS-rAM3 and ACCESS-CM3 suites were not read:
  `access-am3-configs` is private, and the other suites were not available here.
- Which UM version does ACCESS-CM3 run? No public source read here states it.
