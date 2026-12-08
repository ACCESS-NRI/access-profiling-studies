---
summary: ACCESS-ESM1.6, the UM7, MOM5 and CICE5 coupled by OASIS3-MCT and run by Payu side by side; release-piControl-2.1 runs on 5 Sapphire Rapids nodes.
models: [ACCESS-ESM1.6]
components: [UM, CABLE, MOM5, CICE5, OASIS3-MCT, WOMBATlite]
obtained_with:
  - configuration: ACCESS-NRI/access-esm1.6-configs@release-piControl-2.1
    model_version: access-esm1p6/2026.04.002
  - configuration: ACCESS-NRI/access-esm1.6-configs@release-piControl-2.0
    model_version: access-esm1p6/2026.04.002
---

# ACCESS-ESM1.6

"ACCESS-ESM1.6 is an update to ACCESS-ESM1.5, developed for CMIP7 fast tracks"
([ACCESS-ESM1.6 README L6](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/README.md?plain=1#L6)). Like
[ACCESS-ESM1.5](access-esm1.5.md), it couples an atmosphere and land model, an ocean and a sea ice through OASIS3-MCT.
Its released configurations are branches of
[access-esm1.6-configs](https://github.com/ACCESS-NRI/access-esm1.6-configs), and
[ACCESS-NRI/ACCESS-ESM1.6](https://github.com/ACCESS-NRI/ACCESS-ESM1.6) builds the model.

## Components and coupling

- As of `release-piControl-2.1`, the submodels are the [UM](../components/um.md) atmosphere (`um_hg3.exe`),
  [MOM5](../components/mom5.md) (`mom5_access_cm`), [CICE5](../components/cice.md)
  (`cice_access_360x300_30x300.exe`) and an [OASIS3-MCT](../components/oasis3-mct.md) coupler slot with no cores
  ([config.yaml L36-L98](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L36-L98)).
  The UM is version 7.3 (`VN: '7.3'`,
  [um_env.yaml L18](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/atmosphere/um_env.yaml#L18)).
- The build `access-esm1p6/2026.04.002` has oasis3-mct 5.2, cice5 2026.07.000 compiled for a 360 × 300 grid in
  blocks of 30 × 300 (`nxglob=360 nyglob=300 blckx=30 blcky=300 mxblcks=1`), um7 2026.04.002, CABLE 2025.11.000 as a
  library, mom5 2026.02.001, access-generic-tracers 2025.09.000 and Open MPI 5.0.8
  ([spack.yaml L25-L62](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L25-L62)).
  MOM5 is built "with access-generic-tracers (wombatlite) as a library"
  ([spack.yaml L8](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L8)), and the release
  turns WOMBATlite on (`do_generic_WOMBATlite = .true.`,
  [input.nml L520-L522](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ocean/input.nml#L520-L522)).

## How it runs

Payu starts the submodels as one `mpirun` command, one program per submodel that has an executable
([payu 1.4.0 experiment.py L652-L722](https://github.com/payu-org/payu/blob/1.4.0/payu/experiment.py#L652-L722);
[MPMD](../glossary.md#mpmd)). "The three components run at the same time, each on its own cores, with one thread per
rank"
([access-profiling docs L34](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L34)).
As of `release-piControl-2.1`, the UM has 256 cores, MOM5 240 and CICE5 12, on the `normalsr` queue with a node size
of 104 ([config.yaml L20-L25, L41, L67, L87](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L20-L98)),
"on 5 nodes of 104 cores"
([access-profiling docs L32](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L32);
[Gadi](../platforms/gadi.md)). The scaling study describes the components as running concurrently, "with the
atmosphere and ice cores responsible for exchanging data"
([notebook, cell 13](https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-ESM1.6/piControl-2.0.ipynb);
[piControl-2.0 study](../studies/access-model-scaling/ACCESS-ESM1.6/piControl-2.0.md)). How to share cores
between them is the subject of [coupled load balance](../optimisation/coupled-load-balance.md).

## Configurations and versions

- Configurations are branches `release-<config>` and `dev-<config>` of access-esm1.6-configs, and releases are tags
  `release-<config>-<tag>`, whose `MAJOR.MINOR` version records reproducibility: a major version breaks
  reproducibility with earlier tags, a minor one does not
  ([README L21-L27](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/2138b71d3cbd124cf3c313343815e7a79e1e177c/README.md?plain=1#L21-L27)).
  access-profiling v0.3 lists 18 released configurations, from `release-piControl-2.1` to
  `release-esm-scen7-vl-1.0`, with "the same grids, the same components and the same numbers of cores as the
  pre-industrial control", except `amip`, which runs the atmosphere alone, on 208 cores for `release-amip-1.0`
  ([access-profiling docs L53-L93](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L53-L93)).
  `release-piControl-2.0` (tagged on 2026-08-28) and `release-piControl-2.1` (2026-09-17) have the same
  `config.yaml`, `um_env.yaml`, `input.nml` and `cice_in.nml`
  ([comparison](https://github.com/ACCESS-NRI/access-esm1.6-configs/compare/release-piControl-2.0...release-piControl-2.1)).
- **How versions are written**: `model_version` is the `access-esm1p6/<version>` module that `config.yaml` loads
  under `modules: load:` from `/g/data/vk83/modules`, `access-esm1p6/2026.04.002` at both tags
  ([config.yaml L28-L33](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L28-L33)).
  Each version is a tag of ACCESS-NRI/ACCESS-ESM1.6, whose `spack.yaml` pins the components.
- A study may load another module through its control options, and is then written with the module it loaded. The
  piControl-2.0 scaling study loads the prerelease `access-esm1p6/pr221-2` from `/g/data/vk83/prerelease/modules`
  instead of the release's module ([study](../studies/access-model-scaling/ACCESS-ESM1.6/piControl-2.0.md)).

## Where the layout is set

As of `release-piControl-2.1` (`access-esm1p6/2026.04.002`); `release-piControl-2.0` is the same:

| Component | File | Keys |
|---|---|---|
| UM ranks | `config.yaml`, submodel `atmosphere` | `ncpus: 256` ([L39-L42](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L39-L42)) |
| UM decomposition | `atmosphere/um_env.yaml` | `UM_ATM_NPROCX: '16'`, `UM_ATM_NPROCY: '16'`, `UM_NPES: '256'` ([L12-L15](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/atmosphere/um_env.yaml#L12-L15)) |
| MOM5 ranks | `config.yaml`, submodel `ocean` | `ncpus: 240` ([L65-L68](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L65-L68)) |
| MOM5 decomposition | `ocean/input.nml`, `&ocean_model_nml` | `layout = 16,15`, `io_layout = 1,1` ([L205-L207](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ocean/input.nml#L205-L207)) |
| CICE5 | `config.yaml`, submodel `ice`; `ice/cice_in.nml`, `&domain_nml` | `ncpus: 12`, `exe: cice_access_360x300_30x300.exe` ([L85-L88](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L85-L88)); `nprocs = 12`, `processor_shape = 'slenderX1'`, `distribution_type = 'cartesian'` ([L26-L29](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ice/cice_in.nml#L26-L29)) |
| OASIS3-MCT | `config.yaml`, submodel `coupler` | `ncpus: 0` ([L96-L98](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L96-L98)) |
| Whole job | `config.yaml` | `queue: normalsr`, `platform: nodesize: 104` ([L20-L26](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L20-L26)); MPI flag `--mca mpi_yield_when_idle true` ([L139-L141](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L139-L141)) |

The process grids give the ranks: 16 × 16 = 256 for the UM and 16 × 15 = 240 for MOM5. See
[domain decomposition](../optimisation/domain-decomposition.md).

## Profiling

- [access-profiling](../tools/access-profiling.md) v0.3 has the preset `ESM16_PI_CONTROL`, with
  `release-piControl-2.1` as its control, a control for each other release, and the preset `ESM16_AMIP`; all are run
  by `PayuManager`
  ([access-profiling docs L23-L93](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L23-L93)).
- Layouts give the UM an even number of processes along x, keep the subdomains of the UM and MOM5 at most four times
  longer than wide, and give each CICE5 rank one block spanning the whole y extent, so the CICE5 rank count divides
  360. A layout writes the submodels' cores and `ncpureq` in `config.yaml`, and the decompositions in
  `atmosphere/um_env.yaml`, `ocean/input.nml` and `ice/cice_in.nml`; the sea ice then runs `cice_access.exe`,
  which reads its grid, blocks and ranks from `ice/cice_in.nml`
  ([L34-L43](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L34-L43);
  [esm16.py L119-L123](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/esm16.py#L119-L123)).
  No release up to `access-esm1p6/2026.04.002` installs `cice_access.exe`. That release builds CICE5 `2026.07.000`
  with the grid and blocks compiled in, and that CICE5 puts them in the executable's name
  ([spack.yaml L30-L33](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L30-L33);
  [CMakeLists.txt L314](https://github.com/ACCESS-NRI/cice5/blob/2026.07.000/CMakeLists.txt#L314)). CICE5 names it `cice_${CICE_DRIVER}.exe` from
  commit `345d1fb` on, which the head of ACCESS-ESM1.6 pull request 221 builds, and `2026.10.000` keeps that name
  ([spack.yaml L30-L32](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/61013e921c1c3c566dff05655aba6823e62c8878/spack.yaml#L30-L32);
  [CMakeLists.txt L365](https://github.com/ACCESS-NRI/cice5/blob/345d1fba9ab4b7c01aa556f310094c7831e931f3/CMakeLists.txt#L365);
  [L332](https://github.com/ACCESS-NRI/cice5/blob/2026.10.000/CMakeLists.txt#L332)). So a run with a layout of a release stops before the model starts,
  and a study of a release with layouts loads a prerelease of that pull request, `access-esm1p6/pr221-<n>`, as
  access-profiling's `main` says after v0.3
  ([esm16.py L17-L31](https://github.com/ACCESS-NRI/access-profiling/blob/1a9260b3f64d2df49d77769ee8b144a53f067993/src/access/profiling/models/esm16.py#L17-L31)).
- It reads the UM's timers and total walltime from `atmosphere/<UM_STDOUT_FILE>0`, MOM5's FMS timers from the
  model's standard output, CICE5's from `ice/ice_diag.d`, and Payu's job file
  ([L45-L51](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L45-L51)).
- The scaling study of `release-piControl-2.0`, from 1 to 8 nodes, ranks layouts by Payu's model run time:
  [piControl-2.0](../studies/access-model-scaling/ACCESS-ESM1.6/piControl-2.0.md).

## Findings

See [ACCESS-ESM1.6 findings](../INDEX.md#findings-access-esm16).

## Open questions

- When a release will install `cice_access.exe`, the runtime-grid CICE5 that access-profiling's layouts run.
  ACCESS-ESM1.6 pull request 221, whose prereleases build it, is still open. The scaling study loads
  `access-esm1p6/pr221-2` (see its page).
- What limits the scaling beyond 5 nodes is not measured: the study shows only whole-model times.
