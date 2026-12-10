---
summary: MOM6, the ocean of ACCESS-OM3, split into a LAYOUT of blocks over ocn_ntasks ranks, with land-only blocks dropped by a mask table
models: [ACCESS-OM3, ACCESS-rOM3, ACCESS-CM3]
components: [MOM6, FMS]
tags: [decomposition, layout, io, time-stepping, timers]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@release-MC_25km_jra_ryf-2.0-beta
    model_version: access-om3/2026.05.002
  - configuration: ACCESS-NRI/access-om3-configs@release-MCW_100km_era_iaf-1.0-beta
    model_version: access-om3/2026.05.004
---

# MOM6

MOM6 is the ocean model of [ACCESS-OM3](../models/access-om3.md). It runs under the NUOPC driver of
[CMEPS](cmeps.md), next to [CICE6](cice.md), the [CDEPS](cdeps.md) data atmosphere and runoff, and in the MCW
configurations [WW3](ww3.md) ([nuopc.runconfig L61-L71](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L61-L71);
[NUOPC-driver.md L1, L36-L37](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/NUOPC-driver.md?plain=1#L1-L37)).
[ACCESS-rOM3](../models/access-rom3.md) runs MOM6 and CICE6 the same way
([panan4km_iceshelf notebook](https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-rOM3/panan4km_iceshelf.ipynb)),
and access-profiling lists MOM6 as a component of [ACCESS-CM3](../models/access-cm3.md)
([index.md L259](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L259)).

## Source

- The fork is [ACCESS-NRI/MOM6](https://github.com/ACCESS-NRI/MOM6). Its README is MOM6's own, and points developers
  to NOAA-GFDL/MOM6 ([README.md L18-L21](https://github.com/ACCESS-NRI/MOM6/blob/2026.05.001/README.md?plain=1#L18-L21)).
- The `spack.yaml` of [ACCESS-OM3](https://github.com/ACCESS-NRI/ACCESS-OM3) pins `access-mom6`. As of
  `access-om3/2026.05.002` it is `@2026.05.001 +mom6_solo` ([spack.yaml L28-L31](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.002/spack.yaml#L28-L31)),
  which access-spack-packages 2026.06.000 (named in [config/versions.json](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.002/config/versions.json))
  maps to commit `4dfe73f8e483500dcc576b2a343317e1b0fc9ef2` ([package.py L27](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.06.000/spack_repo/access/nri/packages/access_mom6/package.py#L27)).
  As of `access-om3/2026.05.004` it is `@2026.05.003` ([spack.yaml L33-L35](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.004/spack.yaml#L33-L35)),
  commit `d11a149ccba676d524312328f7eb62560a156dc3` in access-spack-packages 2026.09.005
  ([package.py L30](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.09.005/spack_repo/access/nri/packages/access_mom6/package.py#L30)).
- As of `access-om3/2026.05.002` and `2026.05.004`, MOM6 is built with `fms@2025.03`
  ([spack.yaml L71-L73](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.002/spack.yaml#L71-L73);
  [L76-L78](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.004/spack.yaml#L76-L78)).
  Its `openmp` variant defaults to off ([package.py L38](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.06.000/spack_repo/access/nri/packages/access_mom6/package.py#L38)),
  and the ACCESS-OM3 `spack.yaml` does not turn it on. A reviewer reports that "OpenMP in MOM6 is both buggy and
  non-performant" (reviewer of this knowledge base, 2026-12-07, [comment](https://github.com/ACCESS-NRI/access-profiling-studies/pull/2#discussion_r4820968158)).

## Decomposition

MOM6 runs on the `ocn_ntasks` ranks that CMEPS gives it, from `ocn_rootpe` on (see [CMEPS](cmeps.md)). It splits
its horizontal grid into `LAYOUT` = i, j blocks, one per rank. `LAYOUT = 0, 0`, the default, lets MOM6 choose
([MOM_domains.F90 L357-L359](https://github.com/ACCESS-NRI/MOM6/blob/2026.05.001/src/framework/MOM_domains.F90#L357-L359)).
Without a mask table, i × j must equal the number of ranks, or MOM6 stops
([L391-L400](https://github.com/ACCESS-NRI/MOM6/blob/2026.05.001/src/framework/MOM_domains.F90#L391-L400)).

- `MASKTABLE` names a file of land-only blocks to drop. Its first line is their number, its second the layout,
  which must match the model's, then one line per block
  ([L316-L323](https://github.com/ACCESS-NRI/MOM6/blob/2026.05.001/src/framework/MOM_domains.F90#L316-L323)).
- `AUTO_MASKTABLE = True` makes MOM6 work out a layout and a mask table from its number of ranks at run time. It is
  read only when `TOPO_CONFIG = "file"` and memory is dynamic
  ([L309-L345](https://github.com/ACCESS-NRI/MOM6/blob/2026.05.001/src/framework/MOM_domains.F90#L309-L345)).
  A `LAYOUT` that differs from the generated one is then a fatal error
  ([L381-L388](https://github.com/ACCESS-NRI/MOM6/blob/2026.05.001/src/framework/MOM_domains.F90#L381-L388)).
  The generator skips layouts whose blocks are more than 4 times longer than wide, does not mask blocks along the
  tripolar stitch, and stops if it cannot drop any land block
  ([L516](https://github.com/ACCESS-NRI/MOM6/blob/2026.05.001/src/framework/MOM_domains.F90#L516),
  [L584-L621](https://github.com/ACCESS-NRI/MOM6/blob/2026.05.001/src/framework/MOM_domains.F90#L584-L621)).
  In MOM6 `2026.11.000`, which `access-om3/2026.11.000` builds
  ([spack.yaml L34-L36](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.11.000/spack.yaml#L34-L36)), it keeps the
  limit on the shape of blocks and the stitch, but goes on with an unmasked layout, with a warning, when it cannot
  drop any land block, and accepts a domain without land
  ([MOM_domains.F90 L623-L631, L656-L658, L687-L696](https://github.com/ACCESS-NRI/MOM6/blob/2026.11.000/src/framework/MOM_domains.F90#L623-L696)).

| | As of `release-MC_25km_jra_ryf-2.0-beta` | As of `release-MCW_100km_era_iaf-1.0-beta` |
|---|---|---|
| Grid | 1440 × 1152, tripolar ([MOM_input L114-L120](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/MOM_input#L114-L120)) | 360 × 324, tripolar ([MOM_input L106-L112](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/MOM_input#L106-L112)) |
| `ocn_ntasks`, `ocn_rootpe` | 2429, 275 ([nuopc.runconfig L44-L47](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L44-L47)) | 96, 56 ([nuopc.runconfig L44-L47](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L44-L47)) |
| Layout | `LAYOUT = 72, 48` and `MASKTABLE = "./auxiliary_input/mask_table.1027.72x48"` ([MOM_input L20-L33](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/MOM_input#L20-L33)); the table drops 1027 blocks of 72 × 48 ([L1-L2](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/auxiliary_input/mask_table.1027.72x48#L1-L2)), leaving 2429 | `AUTO_MASKTABLE = True` ([MOM_input L22](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/MOM_input#L22)) |
| I/O layout | `IO_LAYOUT = 9, 6` ([MOM_input L35](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/MOM_input#L35)) | not set; under `AUTO_MASKTABLE` it is the layout divided by `AUTO_IO_LAYOUT_FAC`, whose default 0 gives 1, 1 ([MOM_domains.F90 L425-L441](https://github.com/ACCESS-NRI/MOM6/blob/2026.05.001/src/framework/MOM_domains.F90#L425-L441)) |
| Threads | `ocn_nthreads = 1` | `ocn_nthreads = 1` |

access-profiling v0.3 runs MOM6 under `AUTO_MASKTABLE` in the layouts it generates, because the pinned layout of
the 25 km release only runs on its own number of ranks
([components.py L167-L205](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/components.py#L167-L205)).
See [domain decomposition](../optimisation/domain-decomposition.md) and [threading](../optimisation/threading.md).

## Performance settings

- **Time steps.** MOM6 has five; the ACCESS-OM3 documentation explains `DTBT`, `DT` and `DT_THERM`
  ([NUOPC-driver.md L67-L86](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/NUOPC-driver.md?plain=1#L67-L86)).
  A negative `DTBT` is a fraction of the stability limit (L79). `DT_THERM` can exceed the coupling step only with
  `DIABATIC_FIRST = False` (L83), and should not be three times the coupling step (L85-L86).
  - As of `release-MC_25km_jra_ryf-2.0-beta`: `DT = 900.0`, `DT_THERM = 7200.0`, `THERMO_SPANS_COUPLING = True`
    ([MOM_input L52-L61](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/MOM_input#L52-L61)),
    `DTBT = -0.9` ([L546](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/MOM_input#L546)),
    and a coupling step of 900 s ([nuopc.runseq L2](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runseq#L2)).
  - As of `release-MCW_100km_era_iaf-1.0-beta`: `DT = 1800.0`, `DT_THERM = 7200.0`
    ([MOM_input L38-L42](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/MOM_input#L38-L42)),
    and a coupling step of 1800 s ([nuopc.runseq L2](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runseq#L2)).
- **I/O.** MOM6 writes through FMS and ignores `OCN_modelio`; its settings are in `fms2_io_nml`
  ([Overview.md L64](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/Overview.md?plain=1#L64)).
  Both releases set `netcdf_default_format = "netcdf4"` and `deflate_level = 4`
  ([input.nml L26-L31](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/input.nml#L26-L31)),
  and `PARALLEL_RESTARTFILES = True`, which groups the ranks that write the same restart file by the I/O layout
  ([MOM_input L204-L207](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/MOM_input#L204-L207)).
  See [I/O](../optimisation/io.md) and [time stepping](../optimisation/time-stepping.md).

## Timers

- MOM6 keeps FMS clocks and prints their summary to its standard output, which an ACCESS-OM3 run saves as
  `<model>.out` and access-profiling reads with `FMSProfilingParser(has_hits=True)`
  ([index.md L215](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L215);
  [fms_parser.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/fms_parser.py)).
  See the [log formats](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md)
  page, which notes that FMS cuts clock names to 32 characters (L105-L106).
- How many clocks are kept is set by `clock_grain` in `fms_nml`, and `clock_flags = 'SYNC'` gives accurate load
  balance of the clocked code but distorts outer clocks ([fms.F90 L213-L225](https://github.com/NOAA-GFDL/FMS/blob/2025.03/fms/fms.F90#L213-L225)).
  Both releases set `clock_grain = 'ROUTINE'` and `clock_flags = 'NONE'`
  ([input.nml L8-L10](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/input.nml#L8-L10)).
- `AUTO_MASKTABLE` adds the clock `(Ocean gen_auto_mask_table)`
  ([MOM_domains.F90 L326](https://github.com/ACCESS-NRI/MOM6/blob/2026.05.001/src/framework/MOM_domains.F90#L326)).
- ESMF also times MOM6's phases, such as `[OCN] RunPhase1`, in `ESMF_Profile.summary` when ESMF profiling is on
  ([log-formats.md L12](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L12);
  [index.md L217](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L217)).
  See [ESMF profiling](../tools/esmf-profiling.md) and [reading timers](../methodology/reading-timers.md).

## Findings

- Through the index: [ACCESS-OM3](../INDEX.md#findings-access-om3), [ACCESS-rOM3](../INDEX.md#findings-access-rom3),
  [ACCESS-CM3](../INDEX.md#findings-access-cm3).
- Studies that time MOM6: [dev-MC_25km_jra_ryf](../studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md),
  [dev-MC_100km_jra_ryf](../studies/access-model-scaling/ACCESS-OM3/dev-MC_100km_jra_ryf.md),
  [dev-MCW_100km_era_iaf](../studies/access-model-scaling/ACCESS-OM3/dev-MCW_100km_era_iaf.md) and
  [panan4km_iceshelf](../studies/access-model-scaling/ACCESS-rOM3/panan4km_iceshelf.md).

## Open questions

- No ACCESS-OM3 build checked here turns on MOM6's OpenMP, and no measurement of it in these configurations was
  found; a reviewer reports that it is buggy and does not perform ([Source](#source)).
- Whether `AUTO_MASKTABLE` on 2429 ranks finds the same layout as the pinned 72 × 48 table was not checked.
- How `IO_LAYOUT` and `PARALLEL_RESTARTFILES` change the time spent writing restarts was not measured.
- The MOM6 settings of ACCESS-CM3 and ACCESS-rOM3 were not read: no ACCESS-CM3 configuration was available, and the
  rOM3 configuration was not checked for this page.
