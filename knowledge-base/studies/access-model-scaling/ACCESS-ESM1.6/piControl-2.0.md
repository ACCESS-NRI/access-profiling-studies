---
summary: ACCESS-ESM1.6 piControl-2.0 on 1 to 8 Sapphire Rapids nodes scales near-ideally up to 5 nodes (efficiency above 90%), then its speedup plateaus.
models: [ACCESS-ESM1.6]
components: [UM, MOM5, CICE5, OASIS3-MCT]
platforms: [gadi-sapphire-rapids]
tags: [scaling, layout, decomposition]
progress: complete
obtained_with:
  - configuration: ACCESS-NRI/access-esm1.6-configs@release-piControl-2.0
    model_version: access-esm1p6/pr221-2   # loaded by the notebook, not the release's access-esm1p6/2026.04.002
evidence:
  - https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-ESM1.6/piControl-2.0.ipynb
revision: ac39fbfd3c2f
date: 2026-10-06
---

# Strong scaling of ACCESS-ESM1.6 piControl-2.0

## Question

How do the run time, speedup and parallel efficiency of the [ACCESS-ESM1.6](../../../models/access-esm1.6.md)
piControl configuration v2.0 change from 1 to 8 Sapphire Rapids nodes, taking the fastest partitioning of the
cores between the components at each size ([cell 4][nb], [cell 13][nb])? It is one of the configurations for
which ACCESS-NRI planned scaling data for the NCMAS 2027 applications
([5426/9](https://forum.access-hive.org.au/t/5426/9)), and was announced as updated on 2026-09-30
([5426/10](https://forum.access-hive.org.au/t/5426/10)).

## Setup

Cells are numbered from 0, in the order of the [notebook][nb] at `ac39fbf`.

- **Packages** ([cell 1][nb]): access.config.utils 0.5, access.profiling 0.2, payu 1.3.6,
  experiment_generator 0.10.2, experiment_runner 0.3.2.
- **Configuration**: the tag `release-piControl-2.0` of access-esm1.6-configs ([cell 3][nb]). The notebook loads
  the prerelease module `access-esm1p6/pr221-2` from `/g/data/vk83/prerelease/modules` ([cell 6][nb]) instead of
  the `access-esm1p6/2026.04.002` of the release
  ([config.yaml](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.0/config.yaml#L29-L33)).
  It also turns off the manifest's check of the executable and removes the postscript ([cell 6][nb]).
- **Components**: UM7.3 atmosphere, MOM5 ocean, CICE5 sea ice and OASIS-MCT v5.2, running concurrently, "with
  the atmosphere and ice cores responsible for exchanging data (i.e., MPI operations between all three
  components)" ([cell 13][nb]).
- **Sizes**: 1, 2, 3, 4, 5, 6 and 8 nodes of 104 cores ([cell 5][nb]). The released configuration runs on 5 nodes
  of the `normalsr` queue ([cell 13][nb]; see [Gadi](../../../platforms/gadi.md)).
- **Allocation strategy** ([cell 5][nb]): the UM gets at least as many cores as MOM5, and MOM5 at least 90% of
  the UM's; CICE5 gets 3 to 16 cores; layouts that leave more than 1% of the cores unused are rejected; the UM
  and MOM5 subdomains have an aspect ratio of at most 1.25, "to reduce internal load-inbalance". The search
  found 1, 1, 12, 16, 18, 29 and 47 layouts for the seven sizes. Each layout is one experiment
  ([payu_manager.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.2/src/access/profiling/payu_manager.py#L184)).
- **Run length**: the notebook does not change it; the configuration runs 1 year
  ([config.yaml](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.0/config.yaml#L120-L124)).
- **Repeats**: one run per layout. The notebook does not set `nruns`, and access-profiling runs each Payu
  experiment once by default
  ([payu_manager.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.2/src/access/profiling/payu_manager.py#L52)).
- **Region read**: `payu_model_run_duration_seconds` of the `payu` component, the time Payu spent running the
  model, as `tmax` ([cell 11][nb]; [log formats](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md)).
  The fastest layout of each size is kept, and speedup and efficiency are relative to 1 node ([cell 13][nb]).
- **Date**: the notebook does not state when the runs were made. The `date` is that of the last commit that
  changed the notebook (`ac39fbf`, "Rerun all payu-based notebooks using latest releases of access-profiling and
  access-config-utils."); the experiments already existed then ("No new experiments to generate", [cell 6][nb]).

## Results

Fastest layout and time of each size ([cell 11][nb], [cell 12][nb]). The layouts are listed in order of
increasing cores, as `select_best_experiments` returns them
([manager.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.2/src/access/profiling/manager.py#L637-L639)).

| Cores | Fastest layout | `payu_model_run_duration_seconds` (s) |
|---|---|---|
| 104 | `esm1p6-layout_atm_8x6_mom_8x6_ice_8x1` | 15579.35 |
| 208 | `esm1p6-layout_atm_12x8_mom_12x8_ice_15x1` | 7677.46 |
| 312 | `esm1p6-layout_atm_14x11_mom_15x10_ice_8x1` | 4935.38 |
| 416 | `esm1p6-layout_atm_16x13_mom_17x12_ice_4x1` | 3850.32 |
| 520 | `esm1p6-layout_atm_20x13_mom_18x14_ice_8x1` | 3247.08 |
| 624 | `esm1p6-layout_atm_20x16_mom_21x14_ice_10x1` | 3077.56 |
| 832 | `esm1p6-layout_atm_24x17_mom_24x17_ice_10x1` | 3077.46 |

The notebook reads its speedup plot as "near-ideal scaling up to 5 nodes, and then performance drops off and
plateaus for higher node-counts", and its efficiency plot as "above 90% for all node counts up to 5, but then
drops off for higher node counts" ([cell 13][nb]).

## Summary

The notebook's own summary ([cell 14][nb]), for release-piControl-2.0 with `access-esm1p6/pr221-2` on Sapphire
Rapids:

- Near-ideal scaling up to 5 nodes, with efficiency above 90%. Beyond that, the speedup drops off and plateaus.
- The released configuration uses 5 nodes, "right at the edge of the near-ideal scaling range".
- "The drop-off beyond 5 nodes is likely due to the serial fraction of the work (Amdahl's law) combined with
  communication overhead between components." The notebook shows no measurement of either.

Caveats: one run per layout, and only the whole-model time is plotted. The summary cell calls the configuration
"piControl v1.0", whereas the notebook runs `release-piControl-2.0` and its other cells say v2.0. Findings drawn
from this study are listed under [ACCESS-ESM1.6 findings](../../../INDEX.md#findings-access-esm16).

## Revisions

- [`44ed7da`](https://github.com/ACCESS-NRI/access-model-scaling/blob/44ed7da423f259af0894790645b0d719b2965172/ACCESS-ESM1.6/piControl-2.0.ipynb)
  (2026-10-02), "Update ESM.16 piControl-2.0 to more closely match the style of the other Payu-based notebooks.":
  the same tag and module; development versions of the packages (access.config.utils 0.5.dev3+g45c8354dc,
  access.profiling 0.2.dev39+g4e244fb8b, experiment_generator 0.10.3.dev1+g93564c8e5); the same fastest
  layouts and timings as above.
- [`8e62c3a`](https://github.com/ACCESS-NRI/access-model-scaling/blob/8e62c3aa8ae028868a13db63adcb141572a023a5/ACCESS-ESM1.6/piControl-2.0.ipynb)
  (2026-09-23), "Add ACCESS-ESM1.6/piControl-2.0 scaling notebook and archive
  ACCESS-ESM1.6/dev-preindustrial+concentrations.": the same tag and module; access.config.utils 0.4,
  access.profiling 0.2.dev29+g2022a4bd3. It also plotted MOM5 (`Total runtime`), CICE5 (`Total`) and the UM
  (`um_total_walltime`), with the same full-model timings. Its summary said that "All the components scale
  similarly, which indicate good load-balancing among them", and that "the poor scaling beyond 5 nodes is likely
  due to the I/O and improving this is something that is already planned for the next release of the model".
  The notebook it replaced is kept as
  [`archived/ACCESS-ESM1.6/dev-preindustrial+concentrations.ipynb`](https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/archived/ACCESS-ESM1.6/dev-preindustrial+concentrations.ipynb).

## Open questions

- Why the runs load `access-esm1p6/pr221-2` rather than the release's module is not stated. The module was
  deployed on 2026-08-25 from
  [`61013e9`](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/commit/61013e921c1c3c566dff05655aba6823e62c8878), the head
  of ACCESS-NRI/ACCESS-ESM1.6 pull request 221
  ([comment](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/pull/221#issuecomment-5403931343)), "Deploying for testing
  (ie bitwise repro) the CICE5 runtime params feature" ([221](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/pull/221)):
  "namelist only (i.e., at runtime) specifications for `ncpu`, `n[xy]glob`, and `max_blocks`"
  ([220](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/issues/220)). It builds CICE5 without the grid and block sizes
  that `access-esm1p6/2026.04.002` compiles in, `nxglob=360 nyglob=300 blckx=30 blcky=300 mxblcks=1`
  ([spack.yaml L30-L32](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/61013e921c1c3c566dff05655aba6823e62c8878/spack.yaml#L30-L32);
  [L30-L33](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L30-L33)), while the study's
  fastest layouts give CICE5 4 to 15 cores. The pull request is still open, unmerged. After v0.3,
  access-profiling's `main` says that the layouts of its ACCESS-ESM1.6 preset run `cice_access.exe`, which no release
  up to `2026.04.002` installs, and that a study of a release with layouts therefore loads a `pr221-<n>` prerelease
  ([esm16.py L17-L31](https://github.com/ACCESS-NRI/access-profiling/blob/1a9260b3f64d2df49d77769ee8b144a53f067993/src/access/profiling/models/esm16.py#L17-L31)). The study ran access-profiling 0.2,
  whose ESM1.6 layouts also set the sea ice's `exe` to `cice_access.exe`
  ([v0.2 access_models.py L254](https://github.com/ACCESS-NRI/access-profiling/blob/v0.2/src/access/profiling/access_models.py#L254)).
  That would explain the module, though neither the notebook nor its repository says so.
- What limits the scaling beyond 5 nodes: the first revision blamed I/O, the current one the serial fraction and
  the communication between components. Neither shows timers that measure it.
- Run-to-run variability is not measured (one run per layout; see
  [run-to-run variability](../../../methodology/run-to-run-variability.md)).
- The notebooks give no cost in SU on purpose: the repository leaves resource estimates out
  ([README](https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/README.md),
  [5426/1](https://forum.access-hive.org.au/t/5426/1)).

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-ESM1.6/piControl-2.0.ipynb
