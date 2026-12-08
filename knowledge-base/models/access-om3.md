---
summary: ACCESS-OM3, MOM6 and CICE6 (and WW3 in MCW) in one NUOPC executable, the ocean beside shared cores; 2026.05 studies find CICE6 limits scaling.
models: [ACCESS-OM3]
components: [MOM6, CICE6, WW3, CMEPS, CDEPS, ESMF, PIO, FMS]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@release-MC_25km_jra_ryf-2.0-beta
    model_version: access-om3/2026.05.002
  - configuration: ACCESS-NRI/access-om3-configs@release-MCW_100km_era_iaf-1.0-beta
    model_version: access-om3/2026.05.004
  - configuration: ACCESS-NRI/access-om3-configs@ddc25812cdfbc9cd0e52c95afbb7ab78cc630fed
    branch: dev-MC_100km_jra_ryf
    model_version: access-om3/2026.11.000
---

# ACCESS-OM3

ACCESS-OM3 is "the third generation of the ACCESS global ocean - sea ice model", and "the first ACCESS model that
couples model components using CMEPS", on top of NUOPC
([docs index.md L7](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/index.md?plain=1#L7)).
Its configurations are documented at access-om3-configs.access-hive.org.au, built from the `documentation/` of
access-om3-configs ([README L6](https://github.com/ACCESS-NRI/access-om3-configs/blob/648a5d039c7d9b95dc263136f607c6b901ce4532/README.md?plain=1#L6);
[.readthedocs.yaml L20-L22](https://github.com/ACCESS-NRI/access-om3-configs/blob/648a5d039c7d9b95dc263136f607c6b901ce4532/.readthedocs.yaml#L20-L22)).
Regional configurations of the same model are described on [ACCESS-rOM3](access-rom3.md).

## Components and coupling

- "ACCESS-OM3 is a single executable, consisting of the NUOPC driver (the main program) and several model
  components, each wrapped in a NUOPC cap; the caps are coupled through the CMEPS mediator via NUOPC connectors"
  ([Architecture.md L2](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/Architecture.md?plain=1#L2)).
  The components are [MOM6](../components/mom6.md), [CICE6](../components/cice.md), the DATM data atmosphere and
  DROF data runoff from [CDEPS](../components/cdeps.md), and [WW3](../components/ww3.md) in the MCW
  configurations, all coupled through the [CMEPS](../components/cmeps.md) mediator
  ([Architecture.md L14-L24](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/Architecture.md?plain=1#L14-L24)).
- As of `release-MC_25km_jra_ryf-2.0-beta`, `component_list` is `MED ATM ICE OCN ROF`, with `datm`, `cice`, `mom`,
  `drof` and a stub wave model, `swav`
  ([nuopc.runconfig L57-L66](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L57-L66);
  [Overview.md L35](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/Overview.md?plain=1#L35)).
  `nuopc.runseq` is a single loop that runs the components in its order, with the coupling time step, 900 s, at its
  start ([nuopc.runseq L1-L34](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runseq#L1-L34);
  [NUOPC-driver.md L54](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/NUOPC-driver.md?plain=1#L54)).
- As of `release-MCW_100km_era_iaf-1.0-beta`, `component_list` adds `WAV`, run by `ww3dev`
  ([nuopc.runconfig L61-L70](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L61-L70)),
  and the coupling time step is 1800 s
  ([nuopc.runseq L2](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runseq#L2);
  [MCW_100km.md L154](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/MCW_100km.md?plain=1#L154)).
- The build `access-om3/2026.05.002` has access3 2026.03.002 with the executables `MOM6`, `MOM6-CICE6` and
  `MOM6-CICE6-WW3`, CICE6.6.3-1, access-mom6 2026.05.001, access-ww3 2026.03.000, ESMF 8.9.1, ParallelIO 2.6.8,
  FMS 2025.03 and Open MPI 4.1.7; access3, CICE6, MOM6, ESMF and FMS are compiled with `-march=sapphirerapids`
  ([spack.yaml L16-L79](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.002/spack.yaml#L16-L79)).

## How it runs

All components run in one program. `PELAYOUT_attributes` in `nuopc.runconfig` gives each component its ranks
(`<realm>_ntasks`), its first rank (`_rootpe`) and its threads (`_nthreads`)
([CMEPS namelist_definition_drv.xml L2915-L2950](https://github.com/ACCESS-NRI/CMEPS/blob/606eb397d4e66f8fa3417e7e8fd2b2b4b3c222b4/cime_config/namelist_definition_drv.xml#L2915-L2950)).
The mediator (`cpl`), the data
atmosphere (`atm`), the sea ice (`ice`) and the data runoff (`rof`) "take turns on the same cores", which
access-profiling calls `shared`; the ocean (`ocn`) runs next to them on cores of its own, and so do the waves (`wav`)
([access-profiling docs L199-L203](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L199-L203)).
The configuration documentation says: "Normally we specify CICE and MOM to run in subsequent lines in
`nuopc.runseq`, and as long as they are on different processors, they run in parallel as these steps do not depend
on each other"
([Overview.md L96](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/Overview.md?plain=1#L96)).

As of `release-MC_25km_jra_ryf-2.0-beta`, the shared range is ranks 0 to 274 and the ocean starts at rank 275 with
2429 ranks, one thread each
([nuopc.runconfig L29-L55](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L29-L55)),
so `config.yaml` asks for 275 + 2429 = 2704 cores of `normalsr`
([config.yaml L25-L26](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/config.yaml#L25-L26)),
26 nodes of 104 cores ([access-profiling docs L197](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L197);
[Gadi](../platforms/gadi.md)). As of `release-MCW_100km_era_iaf-1.0-beta`, 56 shared ranks, 96 ocean ranks from
rank 56 and 56 wave ranks from rank 152 fill 208 cores
([nuopc.runconfig L29-L58](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L29-L58);
[config.yaml L25](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/config.yaml#L25)).
How to balance the two sides is the subject of [coupled load balance](../optimisation/coupled-load-balance.md).

## Configurations and versions

- Configurations are branches of
  [ACCESS-NRI/access-om3-configs](https://github.com/ACCESS-NRI/access-om3-configs), most named
  `{dev|release}-{MODEL_COMPONENTS}_{nominal_resolution}km_{forcing_data}_{forcing_method}[+{modifier}]`, where `M`
  is MOM6, `C` CICE6 and `W` WW3, so `MC_` configurations run MOM6 and CICE6 and `MCW_` ones add WW3
  ([docs index.md L40-L65](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/index.md?plain=1#L40-L65)).
  `main` holds no configuration
  ([README L3-L4](https://github.com/ACCESS-NRI/access-om3-configs/blob/648a5d039c7d9b95dc263136f607c6b901ce4532/README.md?plain=1#L3-L4)).
- A configuration changes on its `dev-*` branch. A pull request from `dev-*` to `release-*` must update the
  version, which creates a tag; a bitwise reproducibility check decides between a minor and a major version
  ([CONTRIBUTING.md L7-L19](https://github.com/ACCESS-NRI/access-om3-configs/blob/648a5d039c7d9b95dc263136f607c6b901ce4532/CONTRIBUTING.md?plain=1#L7-L19)).
  Release tags are `release-<config>-<version>`, such as `release-MC_25km_jra_ryf-2.0-beta` (commit `78ca12c`) and
  `release-MCW_100km_era_iaf-1.0-beta` (commit `614cd60`, tagged on 2026-11-10).
- **How versions are written.** `model_version` is the `access-om3/<version>` module that `config.yaml` loads under
  `modules: load:`, from `/g/data/vk83/modules`: `access-om3/2026.05.002` at `release-MC_25km_jra_ryf-2.0-beta`
  ([config.yaml L17-L23](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/config.yaml#L17-L23))
  and `access-om3/2026.05.004` at `release-MCW_100km_era_iaf-1.0-beta`
  ([config.yaml L17-L22](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/config.yaml#L17-L22)).
  Each version is a tag of [ACCESS-NRI/ACCESS-OM3](https://github.com/ACCESS-NRI/ACCESS-OM3), whose `spack.yaml`
  gives the component versions
  ([README L15](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.002/README.md?plain=1#L15),
  [L47-L61](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.002/README.md?plain=1#L47-L61)).
  A `dev-*` branch moves: `dev-MC_100km_jra_ryf` loaded `access-om3/2026.05.004` at `7d4166c`
  ([config.yaml L18-L22](https://github.com/ACCESS-NRI/access-om3-configs/blob/7d4166c9e812306edf10a9bfe843739916c3e0e1/config.yaml#L18-L22))
  and `access-om3/2026.11.000` at `ddc2581`
  ([config.yaml L18-L22](https://github.com/ACCESS-NRI/access-om3-configs/blob/ddc25812cdfbc9cd0e52c95afbb7ab78cc630fed/config.yaml#L18-L22)),
  so a page cites the commit and the branch that contains it.
- A study may load another module through its control options. The 25 km scaling study loads
  `access-om3/2026.05.004`, which its control's `config.yaml` also loads
  ([study](../studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md)). Prerelease builds come from
  `/g/data/vk83/prerelease/modules`
  ([Overview.md L21](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/Overview.md?plain=1#L21)),
  as `access-om3/pr189-19` in the [ACCESS-rOM3](access-rom3.md) study.

## Where the layout is set

As of `release-MC_25km_jra_ryf-2.0-beta` (`access-om3/2026.05.002`), except the last row:

| Component | File | Keys |
|---|---|---|
| Whole job | `config.yaml` | `ncpus: 2704`, `queue: normalsr` ([L25-L26](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/config.yaml#L25-L26)) |
| Mediator, data atmosphere, CICE6, data runoff | `nuopc.runconfig`, `PELAYOUT_attributes` | `cpl_`, `atm_`, `ice_` and `rof_` `ntasks = 275`, `rootpe = 0`, `nthreads = 1`, `pestride = 1` ([L29-L55](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L29-L55)) |
| MOM6 ranks | `nuopc.runconfig`, `PELAYOUT_attributes` | `ocn_ntasks = 2429`, `ocn_rootpe = 275`, `ocn_nthreads = 1` ([L44-L47](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L44-L47)) |
| MOM6 decomposition | `MOM_input` | `MASKTABLE = "./auxiliary_input/mask_table.1027.72x48"` ([L20](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/MOM_input#L20)), `LAYOUT = 72, 48` ([L33](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/MOM_input#L33)), `IO_LAYOUT = 9, 6` ([L35](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/MOM_input#L35)) |
| CICE6 decomposition | `ice_in`, `&domain_nml` | `block_size_x = 30`, `block_size_y = 27`, `distribution_type = "roundrobin"`, `max_blocks = -1`, `processor_shape = "square-ice"` ([L70-L83](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/ice_in#L70-L83)) |
| PIO asynchronous I/O tasks | `nuopc.runconfig`, `PELAYOUT_attributes` | `pio_asyncio_ntasks = 0` ([L48](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L48)) |
| WW3, as of `release-MCW_100km_era_iaf-1.0-beta` | `nuopc.runconfig`, `PELAYOUT_attributes` | `wav_ntasks = 56`, `wav_nthreads = 1`, `wav_rootpe = 152` ([L55-L58](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runconfig#L55-L58)); its `MOM_input` sets `AUTO_MASKTABLE = True` and no `LAYOUT` ([L22](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/MOM_input#L22)) |

The 72 × 48 `LAYOUT` less the 1027 blocks of the mask table gives the 2429 ocean ranks
([om3.py L576-L586](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/om3.py#L576-L586)).
The configuration documentation also lists `max_blocks` in `ice_in`, and `mem: 192GB` in `config.yaml` for runs on
less than a full node
([Overview.md L55-L58](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/Overview.md?plain=1#L55-L58)).
See [domain decomposition](../optimisation/domain-decomposition.md) and [MOM6](../components/mom6.md).

## Profiling

- [access-profiling](../tools/access-profiling.md) v0.3 has the presets `OM3_MC_25KM`, `OM3_MC_100KM`,
  `OM3_MCW_100KM`, `OM3_MC_8KM`, `OM3_MC_PANAN4KM` and `OM3_MC_PANAN4KM_ISF`, run by `PayuManager`, with a
  control for each released configuration and each configuration under development, at its `dev-*` branch
  ([access-profiling docs L188-L250](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L188-L250)).
  A generated layout writes `ncpus`, the `PELAYOUT_attributes` and the `ice_in` block size, and leaves MOM6's
  decomposition to MOM6 through `AUTO_MASKTABLE`, removing `LAYOUT`, `IO_LAYOUT` and `MASKTABLE`
  ([L205-L211](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L205-L211)).
- It reads MOM6's FMS clocks from `<model>.out`, CICE6's timers from `log/ice.log`, ESMF's `ESMF_Profile.summary`
  and Payu's job file
  ([L213-L222](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L213-L222)).
  The application turns the ESMF summary on in the `env` of every study's `config.yaml`
  ([om3.py L232-L239](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/om3.py#L232-L239));
  the release's `config.yaml` does not
  ([config.yaml](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/config.yaml)).
  See [ESMF profiling](../tools/esmf-profiling.md) and, for a timeline of the coupled run,
  [esmf-trace](../tools/esmf-trace.md).
- The scaling studies rank layouts by `[ensemble] RunPhase1` of the ESMF summary and plot `[OCN] RunPhase1`,
  `[ICE] RunPhase1` and, with waves, `[WAV] RunPhase1`:
  [MC_25km_jra_ryf](../studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md),
  [MC_100km_jra_ryf](../studies/access-model-scaling/ACCESS-OM3/dev-MC_100km_jra_ryf.md) and
  [MCW_100km_era_iaf](../studies/access-model-scaling/ACCESS-OM3/dev-MCW_100km_era_iaf.md), all on `dev-*` commits
  with `access-om3/2026.05.003` or `2026.05.004`. Each notebook's own summary finds that CICE6 scales worse than
  MOM6 and limits the model's scaling; in MCW, WW3 also lags behind MOM6 (see each study page).

## Findings

See [ACCESS-OM3 findings](../INDEX.md#findings-access-om3), drawn from the studies above.

## Open questions

- access-profiling v0.3 says "Every release so far is the 25 km configuration", and its `OM3_MCW_100KM` control is
  the `dev-MCW_100km_era_iaf` branch
  ([L224-L240](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L224-L240)),
  but `release-MCW_100km_era_iaf-1.0-beta` was tagged on 2026-11-10. Does the preset describe the release?
- `dev-MC_25km_jra_ryf` at `745782c` (2026-11-30) has 274 shared and 2430 ocean ranks
  ([nuopc.runconfig L29-L55](https://github.com/ACCESS-NRI/access-om3-configs/blob/745782c702f21b9be1887f31bb6113068d30c35e/nuopc.runconfig#L29-L55))
  and `mask_table.1026.72x48`
  ([MOM_input L22](https://github.com/ACCESS-NRI/access-om3-configs/blob/745782c702f21b9be1887f31bb6113068d30c35e/MOM_input#L22)),
  where the release has 275, 2429 and `mask_table.1027.72x48`. The change came with
  [`c2636c0`](https://github.com/ACCESS-NRI/access-om3-configs/commit/c2636c0726eaaff6e2024c06bd0826facc752eb1)
  (2026-09-15), a cherry-pick of a commit titled "Update ocean mask table using the updated masktable generation
  workflow". What it does to performance is not documented.
- What `Profiling = 0` in `ALLCOMP_attributes` controls
  ([nuopc.runconfig L67](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L67))
  is not stated in the sources read.
- Which side of a coupling step waits for the other, the shared range or the ocean, is not measured: the studies'
  per-component times leave out the communication between components.
- How WW3 divides its grid over `wav_ntasks`, and which files set it, is not documented here.
