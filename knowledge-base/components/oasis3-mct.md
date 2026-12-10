---
summary: OASIS3-MCT, the coupling library linked into the components of ACCESS-OM2, ESM1.5 and ESM1.6; namcouple sets its coupling periods and timers
models: [ACCESS-OM2, ACCESS-ESM1.5, ACCESS-ESM1.6]
components: [OASIS3-MCT]
tags: [coupling, load-balance, timers]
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

# OASIS3-MCT

OASIS3-MCT is a coupling library linked into the component models. It remaps fields in parallel on the source or
target processes, and exchanges them directly between the components' processes through MPI
([UG0 L26-L37](https://github.com/ACCESS-NRI/oasis3-mct/blob/5.2/doc/UG0_Stepbystep_overview.tex#L26-L37)).
It couples the [UM](um.md), [CICE](cice.md) and [MOM5](mom5.md) in [ACCESS-ESM1.5](../models/access-esm1.5.md) and
[ACCESS-ESM1.6](../models/access-esm1.6.md)
([ESM1.5 coupler/namcouple L28-L49](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/coupler/namcouple#L28-L49);
[ESM1.6 config.yaml L38-L98](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L38-L98)),
and the YATM data atmosphere, CICE5 and MOM5 in
[ACCESS-OM2](../models/access-om2.md), where [libaccessom2](libaccessom2.md) wraps it
([libaccessom2 README L4-L12](https://github.com/ACCESS-NRI/libaccessom2/blob/2026.08.000/README.md?plain=1#L4-L12)).
The configuration file is `namcouple`.

## Source

- The fork is [ACCESS-NRI/oasis3-mct](https://github.com/ACCESS-NRI/oasis3-mct), of
  [cerfacs/oasis3-mct](https://gitlab.com/cerfacs/oasis3-mct)
  ([package.py L13-L33](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.09.006/spack_repo/access/nri/packages/oasis3_mct/package.py#L13-L33)).
- The version built into each model is in its `spack.yaml`:

| Model version | Spec | Commit | User guide |
|---|---|---|---|
| `access-om2/2026.08.001` | `@2025.03.001` ([spack.yaml L30-L32](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.001/spack.yaml#L30-L32)) | `48a76126fc00932e50af19617f3dba7a154717c6` ([package.py L29-L33](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.09.006/spack_repo/access/nri/packages/oasis3_mct/package.py#L29-L33)) | OASIS3-MCT_2.0 ([L19](https://github.com/ACCESS-NRI/oasis3-mct/blob/48a76126fc00932e50af19617f3dba7a154717c6/doc/oasis3mct_UserGuide.tex#L19)) |
| `access-esm1p6/2026.04.002` | `@5.2` ([spack.yaml L25-L28](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L25-L28)) | `fadc2145cfbd89261aa418e8dd4f754ba273735e` ([package.py L22](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.08.009/spack_repo/access/nri/packages/oasis3_mct/package.py#L22)) | OASIS3-MCT_5.2 ([L19](https://github.com/ACCESS-NRI/oasis3-mct/blob/fadc2145cfbd89261aa418e8dd4f754ba273735e/doc/oasis3mct_UserGuide.tex#L19)) |
| `access-esm1p5/2024.12.1` | `@git.access-esm1.5_2024.05.24=access-esm1.5` ([spack.yaml L26-L28](https://github.com/ACCESS-NRI/ACCESS-ESM1.5/blob/2024.12.1/spack.yaml#L26-L28)) | [`797bd2712d0dc133772c49ae6afbf10943ce3ded`](https://github.com/ACCESS-NRI/oasis3-mct/tree/797bd2712d0dc133772c49ae6afbf10943ce3ded), the fork's tag `access-esm1.5_2024.05.24` | OASIS3-MCT_2.0 ([L19](https://github.com/ACCESS-NRI/oasis3-mct/blob/797bd2712d0dc133772c49ae6afbf10943ce3ded/doc/oasis3mct_UserGuide.tex#L19)) |

The access-spack-packages tags are those the environments name: 2026.09.006 for ACCESS-OM2
([spack.yaml L72-L75](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.001/spack.yaml#L72-L75)) and 2026.08.009
for ACCESS-ESM1.6 ([L91-L94](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L91-L94)).

## Decomposition

OASIS3-MCT has no processes of its own: payu's `coupler` submodel, `oasis`, has `ncpus: 0`
([ESM1.6 config.yaml L96-L98](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L96-L98);
[ESM1.5 L98-L100](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/config.yaml#L98-L100)).
Each component declares its own partition to OASIS3-MCT with `oasis_def_partition` or `prism_def_partition_proto`
([UG2 L283-L299](https://github.com/ACCESS-NRI/oasis3-mct/blob/5.2/doc/UG2_Model_interfacing.tex#L283-L299)), so the
decomposition is that of the components: see [MOM5](mom5.md#decomposition), [CICE](cice.md#decomposition) and
[UM](um.md#decomposition).

## Performance settings

- **Coupling periods.** The fourth entry of a field's first line in `namcouple` is its coupling period in seconds
  ([UG3 L374-L375](https://github.com/ACCESS-NRI/oasis3-mct/blob/5.2/doc/UG3_Namcouple_generation.tex#L374-L375)).
  As of the ESM1.6 and ESM1.5 releases, the atmosphere and the sea ice exchange fields every 10800 s, and the sea
  ice and the ocean every 3600 s
  ([ESM1.6 coupler/namcouple L194-L797](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/coupler/namcouple#L194-L797);
  [ESM1.5 coupler/namcouple](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/coupler/namcouple)).
  CICE's `input_ice.nml` gives the same intervals
  ([ESM1.6 L6-L9](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ice/input_ice.nml#L6-L9);
  [ESM1.5 L8-L10](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/ice/input_ice.nml#L8-L10)).
- In the ACCESS-OM2 releases, every field has `-1` as its period
  ([namcouple](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/namcouple);
  [0.1° namcouple](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/namcouple)), and the
  MOM–CICE coupling interval is `ice_ocean_timestep` in `accessom2.nml` (see [libaccessom2](libaccessom2.md#performance-settings)).
- See [coupled load balance](../optimisation/coupled-load-balance.md).

## Timers

`$NLOGPRT` in `namcouple` sets what OASIS3-MCT writes.

- **OASIS3-MCT 5.2** (ACCESS-ESM1.6) reads three numbers: (i) the debug verbosity, (ii) the timing statistics,
  written to `<comp_name>.timers_xxxx`, and (iii) the load-balancing analysis
  ([UG3 L169-L220](https://github.com/ACCESS-NRI/oasis3-mct/blob/5.2/doc/UG3_Namcouple_generation.tex#L169-L220)).
  The second number, `TIMER_Debug`, is 0 for none, 1 for one file from process 0 with the minimum and maximum over
  processes, and 2 or 3 for a file from every process. The timers include `total`, `oasis_enddef` (setting up the
  exchanges and reading the remapping weights), `grcv_00x` (receiving field x, including any waiting linked to
  unbalance of components), `pmap_00x`/`gmap_00x` (remapping) and `psnd_00x` (sending)
  ([UG6 L205-L281](https://github.com/ACCESS-NRI/oasis3-mct/blob/5.2/doc/UG6_Compilation_running.tex#L205-L281)).
  Setting the third number to 1 writes a timeline of all coupling events, `timeline_XXX_component.nc`, for each
  component, and a summary in `load_balancing_info.txt`
  ([UG6 L283-L294](https://github.com/ACCESS-NRI/oasis3-mct/blob/5.2/doc/UG6_Compilation_running.tex#L283-L294)).
  As of `release-piControl-2.1`, `$NLOGPRT` is `0 0 0`
  ([coupler/namcouple L75-L132](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/coupler/namcouple#L75-L132)).
- **OASIS3-MCT 2.0** (ACCESS-OM2, ACCESS-ESM1.5) reads two numbers, the debug level and `TIMER_Debug`, with the same
  values for the second ([UG3 L176-L216](https://github.com/ACCESS-NRI/oasis3-mct/blob/48a76126fc00932e50af19617f3dba7a154717c6/doc/UG3_Namcouple_generation.tex#L176-L216)),
  and has a different set of timers, among them `total after init`, `grcv_00x` and `psnd_00x`
  ([UG6 L136-L203](https://github.com/ACCESS-NRI/oasis3-mct/blob/48a76126fc00932e50af19617f3dba7a154717c6/doc/UG6_Compilation_running.tex#L136-L203)).
  The ACCESS-OM2 and ACCESS-ESM1.5 releases set a single `0`
  ([OM2 namcouple L58-L62](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/namcouple#L58-L62);
  [0.1° L58-L62](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/namcouple#L58-L62);
  [ESM1.5 coupler/namcouple L74-L78](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/coupler/namcouple#L74-L78)).
- access-profiling v0.3 has no parser for these files
  ([log-formats.md L9-L18](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L9-L18)).
  It does read MOM5's FMS clocks, among them `oasis_recv` and `oasis_send` (see [MOM5](mom5.md#timers)).

See [reading timers](../methodology/reading-timers.md).

## Findings

- Through the index: [ACCESS-OM2](../INDEX.md#findings-access-om2), [ACCESS-ESM1.5](../INDEX.md#findings-access-esm15),
  [ACCESS-ESM1.6](../INDEX.md#findings-access-esm16).
- Study: [piControl-2.0](../studies/access-model-scaling/ACCESS-ESM1.6/piControl-2.0.md).

## Open questions

- What a coupling period of `-1` means to OASIS3-MCT 2.0, as in the ACCESS-OM2 releases, was not checked in its
  documentation.
- What the timers or the load-balancing analysis cost in run time was not found in a source.
- The ACCESS-NRI changes in the fork's tags, relative to the upstream versions, were not reviewed.
