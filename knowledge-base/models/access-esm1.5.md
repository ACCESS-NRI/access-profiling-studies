---
summary: ACCESS-ESM1.5, the UM7, MOM5 and CICE4 coupled by OASIS3-MCT and run by Payu side by side; CICE4's 12 ranks are compiled into its executable.
models: [ACCESS-ESM1.5]
components: [UM, MOM5, CICE4, OASIS3-MCT]
obtained_with:
  - configuration: ACCESS-NRI/access-esm1.5-configs@release-preindustrial+concentrations-2.0
    model_version: access-esm1p5/2024.12.1
---

# ACCESS-ESM1.5

"The ACCESS Earth System Model (ACCESS-ESM) is a fully-coupled global climate model that includes atmoshpere, land,
ocean, sea ice, ocean biogeochemistry and land biogeochemistry components, linked together by a coupler", and
ACCESS-ESM1.5 "was developed by CSIRO" (Ziehn et al. 2020, https://doi.org/10.1071/ES19035)
([ACCESS-ESM1.5 README L5-L7](https://github.com/ACCESS-NRI/ACCESS-ESM1.5/blob/2024.12.1/README.md?plain=1#L5-L7)). Its
released configurations are branches of [access-esm1.5-configs](https://github.com/ACCESS-NRI/access-esm1.5-configs).
Its successor is [ACCESS-ESM1.6](access-esm1.6.md)
([ACCESS-ESM1.6 README L6](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/README.md?plain=1#L6)).

## Components and coupling

- As of `release-preindustrial+concentrations-2.0`, the submodels are the [UM](../components/um.md) atmosphere
  (`um_hg3.exe`), [MOM5](../components/mom5.md) (`fms_ACCESS-CM.x`), CICE4 (`cice_access_360x300_12x1_12p.exe`) and
  an [OASIS3-MCT](../components/oasis3-mct.md) coupler slot with no cores
  ([config.yaml L34-L100](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/config.yaml#L34-L100)),
  whose coupling is set in `coupler/namcouple`
  ([namcouple L1-L2](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/coupler/namcouple#L1-L2)).
  The UM is version 7.3 (`VN: '7.3'`,
  [um_env.yaml L18](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/atmosphere/um_env.yaml#L18)),
  and its land surface is configured in `atmosphere/cable.nml`
  ([cable.nml L1-L4](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/atmosphere/cable.nml#L1-L4)).
- The build `access-esm1p5/2024.12.1` requires git versions of mom5, cice4, um7, gcom4 and oasis3-mct marked
  `=access-esm1.5` (um7 `@git.2024.10.17=access-esm1.5`), Open MPI 4.0.2, and `%intel@19.0.3.199` for all packages
  ([spack.yaml L6-L46](https://github.com/ACCESS-NRI/ACCESS-ESM1.5/blob/2024.12.1/spack.yaml#L6-L46)).
- CICE4's "grid, blocks and rank count are compiled into its executable":
  `cice_access_360x300_12x1_12p.exe` divides the ocean's 360 × 300 grid into 12 blocks of 30 × 300, one per rank,
  and runs on no other number of ranks
  ([esm15.py L10-L14, L45-L50](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/esm15.py#L10-L50)).
  See [CICE](../components/cice.md).

## How it runs

Payu starts the submodels as one `mpirun` command, one program per submodel that has an executable
([payu 1.4.0 experiment.py L652-L722](https://github.com/payu-org/payu/blob/1.4.0/payu/experiment.py#L652-L722);
[MPMD](../glossary.md#mpmd)), and the components run side by side, each on cores of its own
([payu_configuration.py L6-L19](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/payu_configuration.py#L6-L19)).
As of `release-preindustrial+concentrations-2.0`, the UM has 240 cores, MOM5 180 and CICE4 12, on the `normal`
queue ([config.yaml L20, L37, L70, L89](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/config.yaml#L20-L100)).
These 432 cores are "9 of them exactly" of 48-core nodes; "on the 104-core nodes of Gadi's Sapphire Rapids queue
the same counts leave 88 of 520 idle"
([esm15.py L52-L58](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/esm15.py#L52-L58);
[Gadi](../platforms/gadi.md)). How to share cores between the components is the subject of
[coupled load balance](../optimisation/coupled-load-balance.md).

## Configurations and versions

- Configurations are branches `release-<config>` and `dev-<config>` of access-esm1.5-configs, and releases are tags
  `release-<config>-<tag>`, whose `MAJOR.MINOR` version records reproducibility: a major version breaks
  reproducibility with earlier tags, a minor one does not
  ([README L58-L64](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/bc330c3cbca4b1fe5306f0d883c745a6790b9b4b/README.md?plain=1#L58-L64)).
  access-profiling v0.3 describes two releases, `release-preindustrial+concentrations-2.0` and
  `release-historical+concentrations-2.0`, with the same grids, components and core counts
  ([esm15.py L6-L8](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/esm15.py#L6-L8);
  [access-profiling docs L95-L104](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L95-L104)).
- **How versions are written**: `model_version` is the `access-esm1p5/<version>` module that `config.yaml` loads
  under `modules: load:` from `/g/data/vk83/modules`, `access-esm1p5/2024.12.1` at
  `release-preindustrial+concentrations-2.0`
  ([config.yaml L24-L29](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/config.yaml#L24-L29)).
  Each version is a tag of [ACCESS-NRI/ACCESS-ESM1.5](https://github.com/ACCESS-NRI/ACCESS-ESM1.5), whose `spack.yaml`
  pins the components. A study that loads another module through its control options is written with the module
  it loaded.

## Where the layout is set

As of `release-preindustrial+concentrations-2.0` (`access-esm1p5/2024.12.1`):

| Component | File | Keys |
|---|---|---|
| UM ranks | `config.yaml`, submodel `atmosphere` | `ncpus: 240` ([L35-L38](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/config.yaml#L35-L38)) |
| UM decomposition | `atmosphere/um_env.yaml` | `UM_ATM_NPROCX: '16'`, `UM_ATM_NPROCY: '15'`, `UM_NPES: '240'` ([L12-L15](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/atmosphere/um_env.yaml#L12-L15)) |
| MOM5 ranks | `config.yaml`, submodel `ocean` | `ncpus: 180` ([L68-L71](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/config.yaml#L68-L71)) |
| MOM5 decomposition | `ocean/input.nml`, `&ocean_model_nml` | `layout = 18,10` ([L202-L203](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/ocean/input.nml#L202-L203)) |
| CICE4 | `config.yaml`, submodel `ice`; `ice/cice_in.nml`, `&domain_nml` | `ncpus: 12`, `exe: cice_access_360x300_12x1_12p.exe` ([L87-L90](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/config.yaml#L87-L90)); `nprocs = 12`, `processor_shape = 'slenderX1'`, `distribution_type = 'cartesian'` ([L42-L49](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/ice/cice_in.nml#L42-L49)); the executable fixes the grid, blocks and rank count ([esm15.py L10-L12](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/esm15.py#L10-L12)) |
| OASIS3-MCT | `config.yaml`, submodel `coupler` | `ncpus: 0` ([L98-L100](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/config.yaml#L98-L100)) |
| Whole job | `config.yaml` | `queue: normal` ([L20](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/config.yaml#L20)) |

The UM's process grid gives its ranks: 16 × 15 = 240. MOM5's gives 18 × 10 = 180; unlike ACCESS-OM2
([release-1deg_jra55_ryf-4.1 config.yaml L57](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L57)),
the ocean's inputs have no processor mask table
([config.yaml L68-L86](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/config.yaml#L68-L86)). See
[domain decomposition](../optimisation/domain-decomposition.md).

## Profiling

- [access-profiling](../tools/access-profiling.md) v0.3 has the presets `ESM15_PREINDUSTRIAL` and
  `ESM15_HISTORICAL`, run by `PayuManager`. A generated layout writes the cores of each submodel and `ncpureq` in
  `config.yaml`, and the decompositions of the UM and MOM5 in `atmosphere/um_env.yaml` and `ocean/input.nml`;
  "Every layout therefore gives it [CICE4] 12 ranks", and an allocation strategy that does not allow the sea ice 12
  cores finds no layout
  ([access-profiling docs L95-L114](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L95-L114)).
  The UM's layouts have an even number of processes along x, and the subdomains of the UM and MOM5 are at most four
  times longer than wide
  ([L34-L37](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L34-L37),
  [L106](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L106)).
- It reads the UM's timers and total walltime from `atmosphere/<UM_STDOUT_FILE>0`, MOM5's FMS timers from
  `access.out`, CICE4's `ice/ice_diag.d` with the CICE5 parser, and Payu's job file
  ([L116-L122](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L116-L122)).
  `UM_STDOUT_FILE` is `atm.fort6.pe` in the release
  ([um_env.yaml L17](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/atmosphere/um_env.yaml#L17)).
- access-model-scaling at `ac39fbf` has no ACCESS-ESM1.5 study.

## Findings

See [ACCESS-ESM1.5 findings](../INDEX.md#findings-access-esm15).

## Open questions

- No profiling study of ACCESS-ESM1.5 is in the knowledge base. How the run time divides between the UM, MOM5 and
  CICE4, and whether 12 CICE4 ranks hold the other components back, is not documented here.
- Whether the release keeps 432 cores when run on Sapphire Rapids nodes, where 88 of 520 would be idle, is not
  documented.
