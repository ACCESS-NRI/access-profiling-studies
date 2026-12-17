---
summary: MOM5, the ocean of ACCESS-OM2, ACCESS-ESM1.5 and ACCESS-ESM1.6, split into an x-by-y layout of subdomains, with land-only ones dropped by a mask table
models: [ACCESS-OM2, ACCESS-ESM1.5, ACCESS-ESM1.6]
components: [MOM5, FMS]
tags: [decomposition, layout, io, time-stepping, timers]
obtained_with:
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

# MOM5

MOM5 is the ocean model of [ACCESS-OM2](../models/access-om2.md), where it runs next to [CICE5](cice.md) and the YATM
data atmosphere of [libaccessom2](libaccessom2.md), and of [ACCESS-ESM1.5](../models/access-esm1.5.md) and
[ACCESS-ESM1.6](../models/access-esm1.6.md), where it runs next to the [UM](um.md) and CICE
([index.md L30, L102, L131](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L30);
[CMakeLists.txt L110](https://github.com/ACCESS-NRI/libaccessom2/blob/2026.08.000/CMakeLists.txt#L110)).
Its components are separate executables, coupled through [OASIS3-MCT](oasis3-mct.md)
([README.md L6-L9](https://github.com/ACCESS-NRI/libaccessom2/blob/2026.08.000/README.md?plain=1#L6-L9);
[spack.yaml L24-L28](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L24-L28);
[spack.yaml L26-L28](https://github.com/ACCESS-NRI/ACCESS-ESM1.5/blob/2024.12.1/spack.yaml#L26-L28)).

## Source

- The fork is [ACCESS-NRI/mom5](https://github.com/ACCESS-NRI/mom5)
  ([package.py L15](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.09.006/spack_repo/access/nri/packages/mom5/package.py#L15)).
  Its README points to the MOM documentation at mom-ocean.github.io
  ([README](https://github.com/ACCESS-NRI/mom5/blob/2026.02.002/README)).
- Each model's `spack.yaml` pins it. As of `access-om2/2026.08.001`: `mom5@2026.02.002`
  ([spack.yaml L24-L26](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.001/spack.yaml#L24-L26)), commit
  `19a9ef084d6ab447d0c1b336b086a450b16ba94d` ([package.py L23-L27](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.09.006/spack_repo/access/nri/packages/mom5/package.py#L23-L27)).
  As of `access-esm1p6/2026.04.002`: `mom5@2026.02.001` ([spack.yaml L41-L43](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L41-L43)),
  commit `56261d353c3803e075408ed8421e8c7bf1802887` ([package.py L23-L27](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.08.009/spack_repo/access/nri/packages/mom5/package.py#L23-L27)).
  As of `access-esm1p5/2024.12.1`: `mom5@git.access-esm1.5-2025.03.002=access-esm1.5`
  ([spack.yaml L13-L15](https://github.com/ACCESS-NRI/ACCESS-ESM1.5/blob/2024.12.1/spack.yaml#L13-L15)).
- As of `access-om2/2026.08.001` and `access-esm1p6/2026.04.002`, both build it with `access-fms@2025.08.001`, the
  ACCESS-NRI fork of FMS ([spack.yaml L47-L49](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.001/spack.yaml#L47-L49);
  [spack.yaml L46-L48](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L46-L48);
  [package.py L19-L20](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.09.006/spack_repo/access/nri/packages/access_fms/package.py#L19-L20)).
- The executables are `mom5_access_om` (ACCESS-OM2), `mom5_access_cm` (ACCESS-ESM1.6) and `fms_ACCESS-CM.x`
  (ACCESS-ESM1.5) ([config.yaml L49](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L49);
  [config.yaml L68](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L68);
  [config.yaml L71](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/config.yaml#L71)).

## Decomposition

MOM5 splits its horizontal grid into `layout` = x, y subdomains, set in `ocean_model_nml` of `ocean/input.nml`
([ocean_model.F90 L29-L31](https://github.com/ACCESS-NRI/mom5/blob/2026.02.002/src/mom5/ocean_core/ocean_model.F90#L29-L31)).
A mask table drops subdomains that hold only land. Its default name is `INPUT/ocean_mask_table`; its first line is the
number of subdomains dropped, its second the layout, which `layout` must equal, then one line per subdomain
([L189-L211](https://github.com/ACCESS-NRI/mom5/blob/2026.02.002/src/mom5/ocean_core/ocean_model.F90#L189-L211)).
ACCESS-OM2 links that file from a directory named after the ranks and the layout, such as `216.16x15`.

| As of | Ranks | `layout` | `io_layout` | Mask table |
|---|---|---|---|---|
| `release-1deg_jra55_ryf-4.1` | 216 | 16, 15 | 4, 3 ([input.nml L234-L235](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/ocean/input.nml#L234-L235)) | `216.16x15` ([config.yaml L57-L64](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L57-L64)) |
| `release-025deg_jra55_ryf-4.1` | 1456 | 48, 40 | 6, 5 ([input.nml L218-L219](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/ocean/input.nml#L218-L219)) | `1456.48x40` ([config.yaml L54-L61](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/config.yaml#L54-L61)) |
| `release-01deg_jra55_ryf-4.1` | 4358 | 80, 75 | 5, 5 ([input.nml L220-L221](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/ocean/input.nml#L220-L221)) | `4358.80x75` ([config.yaml L55-L62](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/config.yaml#L55-L62)) |
| `release-piControl-2.1` (ESM1.6) | 240 ([config.yaml L65-L68](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L65-L68)) | 16, 15 | 1, 1 ([input.nml L206-L207](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ocean/input.nml#L206-L207)) | none |
| `release-preindustrial+concentrations-2.0` (ESM1.5) | 180 ([config.yaml L70](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/config.yaml#L70)) | 18, 10 ([input.nml L203](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/ocean/input.nml#L203)) | not set | none |

In ACCESS-ESM1.6 each component runs one thread per rank
([index.md L34](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L34)).
access-profiling v0.3 only searches MOM5 and UM layouts
whose subdomains are at most four times longer than wide, a loose bound of its own
([components.py L34-L40](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/components.py#L34-L40)).
See [domain decomposition](../optimisation/domain-decomposition.md).

## Performance settings

- **Time step.** In ACCESS-OM2, libaccessom2's `ice_ocean_timestep` sets MOM5's baroclinic time step, CICE's
  thermodynamic time step and their coupling interval ([accessom2.nml L4-L13](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/accessom2.nml#L4-L13);
  [ocean_solo.F90 L259](https://github.com/ACCESS-NRI/mom5/blob/2026.02.002/src/access/accessom_coupler/ocean_solo.F90#L259)).
  It is 5400, 1350 and 300 s in the 1°, 0.25° and 0.1° releases
  ([accessom2.nml L10](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/accessom2.nml#L10),
  [L11](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/accessom2.nml#L11),
  [L13](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/accessom2.nml#L13);
  see [libaccessom2](libaccessom2.md)).
  ACCESS-ESM1.6 sets `dt_ocean = 3600` and `dt_cpld = 3600`
  ([input.nml L210, L674](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ocean/input.nml#L210-L674)),
  and ACCESS-ESM1.5 `dt_ocean = 3600` ([input.nml L206](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/ocean/input.nml#L206)).
- **I/O layout.** When both entries of `io_layout` are positive, MOM5 writes each restart and diagnostic file in
  pieces with numbered suffixes (`.0000`, `.0001`, …). An entry of 0, the default, takes the computational layout,
  except that restarts go to a single file when `fms_io_nml`'s `fileset_write` is `'single'`
  ([ocean_model.F90 L33-L45](https://github.com/ACCESS-NRI/mom5/blob/2026.02.002/src/mom5/ocean_core/ocean_model.F90#L33-L45)).
  `threading_write` is `'multi'` in the 0.1° release and `'single'` in the others and in ACCESS-ESM1.6
  ([input.nml L34](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/ocean/input.nml#L34);
  [input.nml L34](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/ocean/input.nml#L34);
  [input.nml L33](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/ocean/input.nml#L33);
  [input.nml L7](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ocean/input.nml#L7)).
  Payu collates the pieces of the 0.1° release with `mppnccombine-fast`
  ([config.yaml L84](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/config.yaml#L84)).
  See [I/O](../optimisation/io.md) and [time stepping](../optimisation/time-stepping.md).

## Timers

- MOM5 keeps FMS clocks (`mpp_clock`) and prints their summary to its standard output, which payu saves as
  `access-om2.out` (ACCESS-OM2), `access.out` (ACCESS-ESM1.5) or `<model>.out` (ACCESS-ESM1.6); access-profiling reads
  it with `FMSProfilingParser(has_hits=False)` ([index.md L49, L120, L156](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L49);
  [fms_parser.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/fms_parser.py)).
  The [log formats](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md)
  page shows the format and notes that FMS cuts clock names to 32 characters (L105-L106).
- `clock_grain` in `fms_nml` sets how many clocks are kept. It is `'LOOP'` in the 1° and 0.25° releases, ACCESS-ESM1.6
  and ACCESS-ESM1.5, and `'ROUTINE'` in the 0.1° release
  ([input.nml L38](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/ocean/input.nml#L38);
  [input.nml L37](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/ocean/input.nml#L37);
  [input.nml L38](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/ocean/input.nml#L38);
  [input.nml L13](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ocean/input.nml#L13);
  [input.nml L12](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/ocean/input.nml#L12)).
  The ACCESS-NRI fork of FMS lists the grain values
  ([fms.F90 L244-L254](https://github.com/ACCESS-NRI/FMS/blob/mom5-2025.08.001/fms/fms.F90#L244-L254)).
- The ACCESS-OM2 driver adds the clocks `Initialization`, `Main Loop` and `Termination`
  ([ocean_solo.F90 L195-L197](https://github.com/ACCESS-NRI/mom5/blob/2026.02.002/src/access/accessom_coupler/ocean_solo.F90#L195-L197)),
  and both coupled drivers add `oasis_recv` and `oasis_send`, synchronised (`MPP_CLOCK_SYNC`), with `oasis_recv1`
  and `oasis_send1` ([mom_oasis3_interface.F90 L526-L529](https://github.com/ACCESS-NRI/mom5/blob/2026.02.002/src/access/accessom_coupler/mom_oasis3_interface.F90#L526-L529);
  for ACCESS-ESM1.6, [L484-L487](https://github.com/ACCESS-NRI/mom5/blob/2026.02.001/src/access/accesscm_coupler/mom_oasis3_interface.F90#L484-L487)).
  See [reading timers](../methodology/reading-timers.md) and [coupled load balance](../optimisation/coupled-load-balance.md).

## Findings

- Through the index: [ACCESS-OM2](../INDEX.md#findings-access-om2), [ACCESS-ESM1.5](../INDEX.md#findings-access-esm15),
  [ACCESS-ESM1.6](../INDEX.md#findings-access-esm16).
- Study that varies MOM5's layout but times only the whole model: [piControl-2.0](../studies/access-model-scaling/ACCESS-ESM1.6/piControl-2.0.md).

## Open questions

- What the `oasis_recv` clock holds (waiting for the other components, or only the exchange) was not checked in the
  source of the coupler interface.
- How `io_layout` and `threading_write` change the time MOM5 spends writing was not measured.
