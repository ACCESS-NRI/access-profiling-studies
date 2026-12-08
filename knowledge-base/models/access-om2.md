---
summary: ACCESS-OM2, MOM5, CICE5 and the serial YATM coupled by OASIS3-MCT via libaccessom2, run by Payu as three executables on their own cores.
models: [ACCESS-OM2]
components: [MOM5, CICE5, OASIS3-MCT, libaccessom2, FMS]
obtained_with:
  - configuration: ACCESS-NRI/access-om2-configs@release-1deg_jra55_ryf-4.1
    model_version: access-om2/2026.08.001
---

# ACCESS-OM2

ACCESS-OM2 "is a global coupled ocean - sea ice model developed by COSIMA". It "consists of the MOM 5 ocean model,
CICE 5 sea ice model, and a file-based atmosphere called YATM coupled together using OASIS3-MCT v2.0"
([ACCESS-OM2 README L5-L7](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.001/README.md?plain=1#L5-L7)). Its
released configurations, at one, a quarter and a tenth of a degree, are branches of
[access-om2-configs](https://github.com/ACCESS-NRI/access-om2-configs)
([README L32-L49](https://github.com/ACCESS-NRI/access-om2-configs/blob/65ea6478a8bca022f6bcb4c39a0b9b22b093061c/README.md?plain=1#L32-L49)),
and the [ACCESS-NRI/ACCESS-OM2](https://github.com/ACCESS-NRI/ACCESS-OM2) repository builds the model
([README L17-L23](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.001/README.md?plain=1#L17-L23)).

## Components and coupling

- [MOM5](../components/mom5.md), [CICE5](../components/cice.md) and YATM, the data atmosphere, exchange fields
  through [OASIS3-MCT](../components/oasis3-mct.md), "built into both [MOM5 and CICE5] as libaccessom2"; YATM is
  serial, and there is no coupler submodel
  ([om2.py L11-L13](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/om2.py#L11-L13)).
  See [libaccessom2](../components/libaccessom2.md).
- The build `access-om2/2026.08.001` has cice5 2026.07.000, mom5 2026.02.002, libaccessom2 2026.08.000 and
  oasis3-mct 2025.03.001
  ([spack.yaml L20-L32](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.001/spack.yaml#L20-L32)).
- As of `release-1deg_jra55_ryf-4.1`, `ice_ocean_timestep = 5400` in `accessom2.nml` sets "the MOM baroclinic
  timestep, CICE thermodynamic timestep and MOM-CICE coupling interval, in seconds"
  ([accessom2.nml L4-L10](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/accessom2.nml#L4-L10)).

## How it runs

Each component is a submodel of `config.yaml` with its own executable and its own cores
([config.yaml L38-L76](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L38-L76)).
Payu starts them as one `mpirun` command, one program per submodel separated by ` : `
([payu 1.4.0 experiment.py L652-L722](https://github.com/payu-org/payu/blob/1.4.0/payu/experiment.py#L652-L722)),
so the three run at the same time, side by side ([MPMD](../glossary.md#mpmd);
[payu_configuration.py L15-L19](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/payu_configuration.py#L15-L19)).
As of `release-1deg_jra55_ryf-4.1`, YATM has 1 core, MOM5 216 and CICE5 24, on the `normal` queue with a node size
of 48 ([config.yaml L10](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L10),
[L45, L64, L76](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L38-L76),
[L103-L104](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L103-L104);
[Gadi](../platforms/gadi.md)). How to share cores between MOM5 and CICE5 is the subject of
[coupled load balance](../optimisation/coupled-load-balance.md).

## Configurations and versions

- Configurations are branches `release-<config>` and `dev-<config>` of access-om2-configs, and releases are tags
  `release-<config>-<tag>`, whose `MAJOR.MINOR` version records reproducibility: a major version breaks
  reproducibility with earlier tags, a minor one does not
  ([README L92-L98](https://github.com/ACCESS-NRI/access-om2-configs/blob/65ea6478a8bca022f6bcb4c39a0b9b22b093061c/README.md?plain=1#L92-L98)).
  access-profiling v0.3 lists 18 released configurations: `1deg`, `025deg` and `01deg`, each `jra55_ryf` or
  `jra55_iaf`, plain (`-4.1`), `_bgc` (`-3.0`) or `+wombatlite` (`-3.0`)
  ([access-profiling docs L162-L186](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L162-L186)).
- **How versions are written**: `model_version` is the `access-om2/<version>` module that `config.yaml` loads under
  `modules: load:` from `/g/data/vk83/modules`, `access-om2/2026.08.001` at `release-1deg_jra55_ryf-4.1`
  ([config.yaml L21-L27](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L21-L27)).
  Each version is a tag of ACCESS-NRI/ACCESS-OM2
  ([README L37-L47](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.001/README.md?plain=1#L37-L47)).
- A study of a `-4.1` or `_bgc` release must override the module: their CICE5 executables are compiled for their
  layout, and a generated layout needs `cice_auscom.exe`, "the CICE5 of `access-om2/2026.08.002` and later, which
  reads its grid when it runs"; such a study loads that module through its control options, and `model_version` is
  then the module it loaded
  ([access-profiling docs L145-L152](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L145-L152)).
  At `release-1deg_jra55_ryf-4.1`, CICE5 runs `cice_auscom_360x300_15x300.exe`
  ([config.yaml L68](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L68)).

## Where the layout is set

As of `release-1deg_jra55_ryf-4.1` (`access-om2/2026.08.001`):

| Component | File | Keys |
|---|---|---|
| YATM | `config.yaml`, submodel `atmosphere` | `ncpus: 1` ([L39-L45](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L39-L45)) |
| MOM5 ranks | `config.yaml`, submodel `ocean` | `ncpus: 216`, with the mask table `processor_masks/global.1deg/216.16x15/2020.05.30/ocean_mask_table` among its inputs ([L47-L64](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L47-L64)) |
| MOM5 decomposition | `ocean/input.nml`, `&ocean_model_nml` | `layout = 16, 15`, `io_layout = 4, 3` ([L228-L239](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/ocean/input.nml#L228-L239)) |
| CICE5 ranks | `config.yaml`, submodel `ice` | `ncpus: 24`, `exe: cice_auscom_360x300_15x300.exe` ([L66-L76](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L66-L76)) |
| CICE5 decomposition | `ice/cice_in.nml`, `&domain_nml` | `nprocs = 24`, `distribution_type = 'cartesian'`, `processor_shape = 'slenderX1'` ([L51-L61](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/ice/cice_in.nml#L51-L61)) |
| Whole job | `config.yaml` | `queue: normal` ([L10](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L10)); `platform: nodesize: 48` ([L103-L104](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L103-L104)) |

MOM5 "runs on a masked layout": its 16 × 15 process grid less the 24 land-only ranks of the mask table gives its 216
cores
([om2.py L13-L15](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/om2.py#L13-L15),
[L220-L230](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/om2.py#L220-L230)).
No setting in a `-4.1` release states the grid its CICE5 is compiled for; "only the name of the executable and the
paths of the inputs hint at" it
([om2.py L21-L22](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/om2.py#L21-L22)).
See [domain decomposition](../optimisation/domain-decomposition.md).

## Profiling

- [access-profiling](../tools/access-profiling.md) v0.3 has the presets `OM2_1DEG`, `OM2_025DEG` and `OM2_01DEG`,
  run by `PayuManager`, with a control for each released configuration
  ([access-profiling docs L124-L186](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L124-L186)).
  A generated layout writes the submodels' cores and `ncpureq` in `config.yaml`, MOM5's process grid in
  `ocean/input.nml`, and CICE5's ranks, grid and blocks in `ice/cice_in.nml`. It runs without a mask, so a study
  removes the mask table from the ocean's inputs
  ([L141-L152](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L141-L152);
  [payu.md](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/payu.md)).
- It reads MOM5's FMS timers from `access-om2.out`, CICE5's from `ice/ice_diag.d`, and Payu's job file. "YATM
  writes no timers that this package reads"
  ([L154-L160](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L154-L160)).
- access-model-scaling at `ac39fbf` has no ACCESS-OM2 study.

## Findings

See [ACCESS-OM2 findings](../INDEX.md#findings-access-om2).

## Open questions

- No profiling study of ACCESS-OM2 is in the knowledge base: how the time of a coupling step divides between
  MOM5, CICE5 and YATM at each resolution is not documented here.
- How the layouts of the quarter- and tenth-degree releases are set (`roundrobin` and `sectrobin` CICE5 blocks,
  according to access-profiling,
  [L135-L139](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L135-L139))
  was not checked against their configurations for this page.
