---
summary: ACCESS-rOM3, regional ACCESS-OM3 (MOM6 and CICE6 in one NUOPC executable); its pan-Antarctic 4 km configurations are dev branches with no release yet.
models: [ACCESS-rOM3]
components: [MOM6, CICE6, CMEPS, CDEPS, ESMF]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@f1dd5ace283c82fbecba1d2eba1296052d3091ca
    branch: dev-MC_panan4km_jra_ryf
    model_version: access-om3/2026.11.000
  - configuration: ACCESS-NRI/access-om3-configs@373e97c247de27489846a715889822d6ba160290
    branch: dev-MC_panan4km_jra_iaf+isf
    model_version: access-om3/2026.11.000
  - configuration: claireyung/access-om3-configs@b4372bea8f614b57a82e4cbcb427a2f71f2d39e6
    branch: access-rom3-panan4km-iceshelf
    model_version: access-om3/pr189-19
---

# ACCESS-rOM3

ACCESS-rOM3 is the regional form of [ACCESS-OM3](access-om3.md): "There are ACCESS-OM3 global and regional
configurations (ACCESS-OM3 and ACCESS-rOM3) that are under active development at ACCESS-NRI and within the
communities we collaborate with"
([Add-Supported-Config.md L4](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/contributing/Add-Supported-Config.md?plain=1#L4)).
No repository of its own was found: its configurations are branches of access-om3-configs, and run the
ACCESS-OM3 executable. The configurations described here are the pan-Antarctic ones at 4 km, with and without ice
shelves.

## Components and coupling

As in ACCESS-OM3, [MOM6](../components/mom6.md) and [CICE6](../components/cice.md) are coupled through the
[CMEPS](../components/cmeps.md) mediator to a [CDEPS](../components/cdeps.md) data atmosphere and data runoff, in
one NUOPC executable. As of `dev-MC_panan4km_jra_ryf` at `f1dd5ac`, the executable is `access-om3-MOM6-CICE6`
([config.yaml L31-L32](https://github.com/ACCESS-NRI/access-om3-configs/blob/f1dd5ace283c82fbecba1d2eba1296052d3091ca/config.yaml#L31-L32))
and `component_list` is `MED ATM ICE OCN ROF`
([nuopc.runconfig L57](https://github.com/ACCESS-NRI/access-om3-configs/blob/f1dd5ace283c82fbecba1d2eba1296052d3091ca/nuopc.runconfig#L57)).
The grid is 4320 × 1442 and CICE6 has an open north-south boundary, where the global 25 km configuration has a
tripole one
([ice_in L70-L83](https://github.com/ACCESS-NRI/access-om3-configs/blob/f1dd5ace283c82fbecba1d2eba1296052d3091ca/ice_in#L70-L83);
[25 km ice_in L79](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/ice_in#L79)).
The ice-shelf configuration turns on `ICE_SHELF` in MOM6
([MOM_input L105](https://github.com/ACCESS-NRI/access-om3-configs/blob/373e97c247de27489846a715889822d6ba160290/MOM_input#L105)).

## How it runs

As in [ACCESS-OM3](access-om3.md#how-it-runs): the mediator, the data atmosphere, CICE6 and the data runoff take
turns on a shared range of cores, and MOM6 runs beside them on cores of its own. As of `dev-MC_panan4km_jra_ryf` at
`f1dd5ac`, the shared range is 256 ranks from rank 0 and MOM6 has 1408 ranks from rank 256, one thread each
([nuopc.runconfig L29-L54](https://github.com/ACCESS-NRI/access-om3-configs/blob/f1dd5ace283c82fbecba1d2eba1296052d3091ca/nuopc.runconfig#L29-L54)),
and `config.yaml` asks for 1664 cores of `normalsr`
([L25-L26](https://github.com/ACCESS-NRI/access-om3-configs/blob/f1dd5ace283c82fbecba1d2eba1296052d3091ca/config.yaml#L25-L26)),
16 nodes of 104 cores
([om3.py L683-L696](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/om3.py#L683-L696)).

The ice-shelf configurations ask for 4992 cores, but give 1092 ranks to the shared range and 3818 to MOM6, 4910 in
all: as of `dev-MC_panan4km_jra_iaf+isf` at `373e97c`
([config.yaml L26](https://github.com/ACCESS-NRI/access-om3-configs/blob/373e97c247de27489846a715889822d6ba160290/config.yaml#L26);
[nuopc.runconfig L29-L54](https://github.com/ACCESS-NRI/access-om3-configs/blob/373e97c247de27489846a715889822d6ba160290/nuopc.runconfig#L29-L54))
and in the fork the study ran
([config.yaml L22-L24](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/config.yaml#L22-L24);
[nuopc.runconfig L29-L54](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/nuopc.runconfig#L29-L54)).
The fork labels this the "Expensive/fast layout", and keeps a commented-out "Slow/cheaper layout" of 2990 cores
with a MOM6 `LAYOUT` of 84,49
([config.yaml L16-L22](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/config.yaml#L16-L22);
[MOM_input L733-L742](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/MOM_input#L733-L742)).

## Configurations and versions

- The regional configurations are branches of
  [ACCESS-NRI/access-om3-configs](https://github.com/ACCESS-NRI/access-om3-configs), following its naming
  scheme, with a word for the location before the resolution, such as `panan4km`
  ([docs index.md L43-L61](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/index.md?plain=1#L43-L61)).
  As of `docs-2026.11.000`, the documentation lists `dev-MC_panan4km_jra_ryf` and `dev-MC_panan4km_jra_ryf+isf`
  ([L95-L98](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/index.md?plain=1#L95-L98)).
  The second was archived on 2026-11-26 as the tag `archive-MC_panan4km_jra_ryf+isf` (commit
  [`45cc74d`](https://github.com/ACCESS-NRI/access-om3-configs/commit/45cc74d375c110af5232d4ff9fac40d5df306f1b)),
  "now replaced with dev-MC_panan4km_jra_iaf+isf". Neither has a `release-*` branch or tag, so a page cites a
  commit and the `dev-*` branch that contains it.
- **How versions are written**: as for ACCESS-OM3, the `access-om3/<version>` module that `config.yaml` loads under
  `modules: load:`. Both ACCESS-NRI branches load `access-om3/2026.11.000`
  ([f1dd5ac config.yaml L17-L23](https://github.com/ACCESS-NRI/access-om3-configs/blob/f1dd5ace283c82fbecba1d2eba1296052d3091ca/config.yaml#L17-L23);
  [373e97c config.yaml L17-L23](https://github.com/ACCESS-NRI/access-om3-configs/blob/373e97c247de27489846a715889822d6ba160290/config.yaml#L17-L23)).
  The fork that the scaling study ran loads the prerelease `access-om3/pr189-19` from
  `/g/data/vk83/prerelease/modules`
  ([config.yaml L82-L89](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/config.yaml#L82-L89)),
  and the study does not change it ([study](../studies/access-model-scaling/ACCESS-rOM3/panan4km_iceshelf.md)).
  A reviewer believes the fork's work "has now been merged into the panan+isf branch", and says that using the fork
  "is highly discouraged" (reviewer of this knowledge base, 2026-12-07, [comment](https://github.com/ACCESS-NRI/access-profiling-studies/pull/2#discussion_r4820978914)). Its commit
  `b4372be` is not in the history of `dev-MC_panan4km_jra_iaf+isf`, up to
  [`0b229f8`](https://github.com/ACCESS-NRI/access-om3-configs/commit/0b229f81980af208a380f19b69ca7655c4438088) of
  2026-12-07, which has the same layout of ranks and other PIO settings ([PIO](../components/pio.md#performance-settings)).

## Where the layout is set

As of `dev-MC_panan4km_jra_ryf` at `f1dd5ac` (`access-om3/2026.11.000`):

| Component | File | Keys |
|---|---|---|
| Whole job | `config.yaml` | `ncpus: 1664`, `queue: normalsr` ([L25-L26](https://github.com/ACCESS-NRI/access-om3-configs/blob/f1dd5ace283c82fbecba1d2eba1296052d3091ca/config.yaml#L25-L26)) |
| Mediator, data atmosphere, CICE6, data runoff | `nuopc.runconfig`, `PELAYOUT_attributes` | `cpl_`, `atm_`, `ice_` and `rof_` `ntasks = 256`, `rootpe = 0`, `nthreads = 1` ([L29-L54](https://github.com/ACCESS-NRI/access-om3-configs/blob/f1dd5ace283c82fbecba1d2eba1296052d3091ca/nuopc.runconfig#L29-L54)) |
| MOM6 ranks | `nuopc.runconfig`, `PELAYOUT_attributes` | `ocn_ntasks = 1408`, `ocn_rootpe = 256` ([L44-L47](https://github.com/ACCESS-NRI/access-om3-configs/blob/f1dd5ace283c82fbecba1d2eba1296052d3091ca/nuopc.runconfig#L44-L47)) |
| MOM6 decomposition | `MOM_input` | `MASKTABLE = "./auxiliary_input/mask_table.1042.70x35"` ([L22](https://github.com/ACCESS-NRI/access-om3-configs/blob/f1dd5ace283c82fbecba1d2eba1296052d3091ca/MOM_input#L22)), `LAYOUT = 70, 35` ([L35](https://github.com/ACCESS-NRI/access-om3-configs/blob/f1dd5ace283c82fbecba1d2eba1296052d3091ca/MOM_input#L35)), `IO_LAYOUT = 7, 5` ([L37](https://github.com/ACCESS-NRI/access-om3-configs/blob/f1dd5ace283c82fbecba1d2eba1296052d3091ca/MOM_input#L37)) |
| CICE6 decomposition | `ice_in`, `&domain_nml` | `block_size_x = 60`, `block_size_y = 54`, `distribution_type = "sectrobin"`, `max_blocks = -1`, `processor_shape = "square-ice"` ([L70-L83](https://github.com/ACCESS-NRI/access-om3-configs/blob/f1dd5ace283c82fbecba1d2eba1296052d3091ca/ice_in#L70-L83)) |

As of `dev-MC_panan4km_jra_iaf+isf` at `373e97c`, the same keys hold `ncpus: 4992`, 1092 shared ranks, 3818 MOM6
ranks from rank 1092, `mask_table.2232.110x55`, `LAYOUT = 110, 55`, `IO_LAYOUT = 10, 5`, and CICE6 blocks of
48 × 36, distributed sectrobin
([config.yaml L26](https://github.com/ACCESS-NRI/access-om3-configs/blob/373e97c247de27489846a715889822d6ba160290/config.yaml#L26);
[nuopc.runconfig L29-L54](https://github.com/ACCESS-NRI/access-om3-configs/blob/373e97c247de27489846a715889822d6ba160290/nuopc.runconfig#L29-L54);
[MOM_input L22-L37](https://github.com/ACCESS-NRI/access-om3-configs/blob/373e97c247de27489846a715889822d6ba160290/MOM_input#L22-L37);
[ice_in L71-L82](https://github.com/ACCESS-NRI/access-om3-configs/blob/373e97c247de27489846a715889822d6ba160290/ice_in#L71-L82)).
In both, the `LAYOUT` less the blocks of the mask table gives the MOM6 ranks (70 × 35 − 1042 = 1408;
110 × 55 − 2232 = 3818), as in ACCESS-OM3.

## Profiling

- [access-profiling](../tools/access-profiling.md) v0.3 profiles these configurations as ACCESS-OM3 ones, with the
  presets `OM3_MC_PANAN4KM` and `OM3_MC_PANAN4KM_ISF` and the same logs and ESMF summary
  ([access-profiling docs L188-L240](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L188-L240)).
  Their controls are the branches `dev-MC_panan4km_jra_ryf` and `dev-MC_panan4km_jra_ryf+isf`; the second preset
  records 364 shared and 2626 MOM6 cores, a `LAYOUT` of 84 × 49, and a control that "asks for 2990 cores, which is
  not a whole number of 104-core nodes"
  ([om3.py L683-L712](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/om3.py#L683-L712)).
- The scaling study of the ice-shelf configuration ran the fork at `b4372be` from 5 to 60 nodes, letting MOM6 choose
  its decomposition (`AUTO_MASKTABLE`):
  [panan4km_iceshelf](../studies/access-model-scaling/ACCESS-rOM3/panan4km_iceshelf.md).

## Findings

See [ACCESS-rOM3 findings](../INDEX.md#findings-access-rom3).

## Open questions

- access-profiling v0.3 (a commit of 2026-12-02) still names `dev-MC_panan4km_jra_ryf+isf` as the control of
  `OM3_MC_PANAN4KM_ISF`, a branch archived on 2026-11-26. Its replacement, `dev-MC_panan4km_jra_iaf+isf`, at
  `373e97c` runs 1092 and 3818 ranks on 4992 cores, not the preset's 364 and 2626.
- What the 82 cores that the ice-shelf configurations request beyond their 4910 ranks do is not documented.
- The contributing guide says regional branch names "should start with `dev-rM`"
  ([Add-Supported-Config.md L58](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/contributing/Add-Supported-Config.md?plain=1#L58)),
  but the pan-Antarctic branches start with `dev-MC_`. Other regional branches, such as
  `helen/access-rM-tas5km_jra_iaf+wombatleg`, exist in access-om3-configs but were not read.
- How the fork at `b4372be` differs from `dev-MC_panan4km_jra_iaf+isf`, and so how far the study carries over, is
  not documented.
