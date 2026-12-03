---
summary: How each ACCESS component splits its grid among its ranks (MOM layouts and mask tables, CICE blocks, UM process grids, WW3) and the constraints between them.
status: draft
models: [ACCESS-OM2, ACCESS-OM3, ACCESS-rOM3, ACCESS-ESM1.5, ACCESS-ESM1.6, ACCESS-AM3, ACCESS-rAM3]
components: [MOM5, MOM6, CICE4, CICE5, CICE6, UM, WW3]
tags: [decomposition, layout, halo-exchange, scaling]
---

# Domain decomposition

## Concepts

- Each component splits its horizontal grid into subdomains, one or more per [rank](../glossary.md#rank): a
  [layout](../glossary.md#layout) of i × j subdomains, or CICE's [blocks](../glossary.md#block). Each step, neighbours
  exchange [halos](../glossary.md#halo). The decomposition sets how much work each rank has, how much it
  communicates, and how evenly the work is spread ([load imbalance](../glossary.md#load-imbalance)).
- **Size.** As subdomains shrink, halo exchanges take a larger share. In the n96e AM3 study (UM v13.8,
  `release-n96e-3.0`, Cascade Lake), "at 1152 cores each processor owns only around 24 grid columns. This results in
  communication due to halo exchanges increasingly dominating" ([cell 15][n96e]). The 100 km OM3 study
  (`dev-MC_100km_jra_ryf` at `7d4166c`, `access-om3/2026.05.004`) finds "too little work to spread across many
  cores" ([cell 14][om3-100]). Smaller subdomains can also help: in the n512e study (UM v13.8, `release-n512e-1.0`),
  efficiency "initially increases to almost 120% at 1248 cores, likely due to improved cache reuse as the number of
  columns per core decreases" ([cell 16][n512e]).
- **Land.** Subdomains that are all land need not run: a [mask table](../glossary.md#mask-table) drops them in MOM5
  and MOM6, and CICE drops land blocks ([CICE](../components/cice.md#decomposition)).
- **Shape.** The studies limit the aspect ratio of subdomains "to reduce internal load-inbalance": 1.5 to 2.5 for CICE6
  in the 25 km OM3 study ([cell 5][om3-25]), 1.25 for the UM and MOM5 in the ESM1.6 study ([cell 5][esm16]). CICE's
  guidance on blocks is on [CICE](../components/cice.md#performance-settings).
- **Answers.** A new decomposition may change the answers: CICE's global sums, and MOM5's when `do_bitwise_exact_sum`
  is false, depend on it ([reproducibility](../methodology/reproducibility.md#which-changes-keep-the-answers)). Moving ESM1.5
  to Sapphire Rapids, its author notes that "the results will not be bitwise identical" as the MOM5 cores and layout
  changed ([5224/2](https://forum.access-hive.org.au/t/5224/2)).
- **How to tell.** The spread of a component's timers over its ranks shows how unevenly its work is split
  ([reading timers](../methodology/reading-timers.md#statistics-over-the-ranks)); its speedup and efficiency show
  when more ranks stop paying ([metrics](../methodology/metrics.md)).

## In ACCESS models

**ACCESS-OM3 and ACCESS-rOM3.** CMEPS gives each component its ranks (`<comp>_ntasks`, see
[coupled load balance](coupled-load-balance.md)), and each component decomposes its own grid.

- **MOM6** reads `LAYOUT`, `MASKTABLE`, `AUTO_MASKTABLE` and `IO_LAYOUT` from `MOM_input`; the layout less the masked
  blocks must equal `ocn_ntasks` ([MOM6](../components/mom6.md#decomposition)).
  - As of `release-MC_25km_jra_ryf-2.0-beta` (`access-om3/2026.05.002`): `LAYOUT = 72, 48` less the 1027 blocks of
    `mask_table.1027.72x48` gives 2429 ocean ranks, with `IO_LAYOUT = 9, 6`
    ([MOM_input L20-L35](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/MOM_input#L20-L35)).
    Pull request 1162 pinned it, replacing `AUTO_MASKTABLE = True` and `AUTO_IO_LAYOUT_FAC = 6`, and raised `ncpus`
    from 1976 to 2704 ([merge 5951fdc](https://github.com/ACCESS-NRI/access-om3-configs/commit/5951fdc5d662de15c10d24e77e1bb9969b0d0d04),
    2026-02-27, `access-om3/2025.08.001`); the COSIMA minutes report "improved performance and reduced cost"
    ([5906/7](https://forum.access-hive.org.au/t/5906/7)).
  - At `27f2bbb` of `dev-MC_8km_jra_ryf` (`access-om3/pr264-25`): `LAYOUT = 108, 96` with `mask_table.3693.108x96`
    and `IO_LAYOUT = 9, 8`, for 6675 ocean ranks
    ([MOM_input L22-L37](https://github.com/ACCESS-NRI/access-om3-configs/blob/27f2bbb9ef79587e273f0235aae507aacabb6c90/MOM_input#L22-L37)).
  - The scaling studies run MOM6 under `AUTO_MASKTABLE` ([25 km cell 6][om3-25]; [rOM3 cell 6][rom3]), as a pinned
    layout runs only on its own number of ranks ([MOM6](../components/mom6.md#decomposition)).
  - **Non-blocking halo updates** (`NONBLOCKING_UPDATES = True`) are set as of `release-MCW_100km_era_iaf-1.0-beta`,
    with `NONBLOCKING_P_SURF_BUG = False`
    ([MOM_input L20, L78](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/MOM_input#L20-L78)),
    and not as of `release-MC_25km_jra_ryf-2.0-beta`
    ([MOM_parameter_doc.layout L16-L17](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/docs/MOM_parameter_doc.layout#L16-L17)).
    `dev-MC_25km_jra_ryf` has set it since 2026-09-18, with `access-om3/2026.05.004`
    ([43d72c8](https://github.com/ACCESS-NRI/access-om3-configs/commit/43d72c8ace4e873613af598e185f5d94693f1774)).
    The minutes say enabling it "broke bfb compatibility", and the fixed version is "bfb identical and can boost
    performance" ([5906/19](https://forum.access-hive.org.au/t/5906/19)); the bug flag's default, `True`, leaves
    halo points of the surface pressure at the previous coupling step's value
    ([MOM_input L89-L94](https://github.com/ACCESS-NRI/access-om3-configs/blob/27f2bbb9ef79587e273f0235aae507aacabb6c90/MOM_input#L89-L94)).
- **CICE6** takes its blocks from `domain_nml` in `ice_in` and its ranks from `ice_ntasks`
  ([CICE](../components/cice.md#decomposition)). As of `release-MC_25km_jra_ryf-2.0-beta`: 30 × 27 blocks,
  `roundrobin` weighted by `latitude`, `square-ice`, `max_blocks = -1`
  ([ice_in L70-L83](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/ice_in#L70-L83)).
  A new layout "may need to adjust `max_blocks`"
  ([Overview.md L55-L58](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/Overview.md#L55-L58)).
  Pull request 591 tuned the 25 km's layouts "for SapphireRapids (normalsr)" with its block sizes, on 2025-06-05
  ([b5700f0](https://github.com/ACCESS-NRI/access-om3-configs/commit/b5700f0e6cd32d2084391267556660dc9ca313e3)).
- **WW3** spreads its sea points round-robin over `wav_ntasks` ([WW3](../components/ww3.md#decomposition)). The
  layouts of ACCESS-rOM3 are on [its page](../models/access-rom3.md#where-the-layout-is-set).

**ACCESS-OM2.** MOM5's `layout` and `io_layout` are in `ocean/input.nml`, and its mask table is an input of the
`ocean` submodel ([MOM5](../components/mom5.md#decomposition)). As of the `-4.1` releases (`access-om2/2026.08.001`),
16 × 15 is masked to 216 ranks at 1°, 48 × 40 to 1456 at 0.25° and 80 × 75 to 4358 at 0.1°
([1°](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L57-L64),
[0.25°](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/config.yaml#L54-L61),
[0.1°](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/config.yaml#L55-L62)
config.yaml). Their CICE5 executables are compiled for their grid and blocks; a new CICE5 layout needs
`cice_auscom.exe`, from `access-om2/2026.08.002` ([ACCESS-OM2](../models/access-om2.md#configurations-and-versions);
blocks on [CICE](../components/cice.md#decomposition)).

**ACCESS-ESM1.5 and ACCESS-ESM1.6.** As of `release-piControl-2.1` (`access-esm1p6/2026.04.002`), the UM runs
`UM_ATM_NPROCX` × `UM_ATM_NPROCY` = 16 × 16, which `UM_NPES` and the submodel's `ncpus` repeat
([um_env.yaml L12-L15](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/atmosphere/um_env.yaml#L12-L15);
[UM](../components/um.md#decomposition)); MOM5 `layout = 16,15` on 240 ranks, with no mask table
([input.nml L205-L207](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ocean/input.nml#L205-L207));
and CICE5 12 ranks, `slenderX1`, `cartesian`
([cice_in.nml L26-L30](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ice/cice_in.nml#L26-L30)),
compiled for a 360 × 300 grid of 30 × 300 blocks
([spack.yaml L30-L33](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L30-L33)).
ESM1.5's layouts are on [its page](../models/access-esm1.5.md#where-the-layout-is-set); forum posts give layouts for
`normalsr`: UM 16 × 13 with MOM5 at 14,14 ([5224/2](https://forum.access-hive.org.au/t/5224/2)), and UM 16 × 15
with MOM5 at 13,12 ([5565/6](https://forum.access-hive.org.au/t/5565/6)).

**ACCESS-AM3 and ACCESS-rAM3.** AM3's suites set the UM's process grid as `MAIN_ATM_PROCX` and `MAIN_ATM_PROCY` in
`rose-suite.conf` ([n96e cell 9][n96e]): 24 × 24 in production for `release-n96e-3.0` ([cell 15][n96e]), 36 × 36 for
`release-n512e-1.0` ([cell 16][n512e]). access-am3-configs is private and was not read
([ACCESS-AM3](../models/access-am3.md#where-the-layout-is-set)). rAM3 sets each nest's grid as `rg01_rs0N_m01_nproc`
([ACCESS-rAM3](../models/access-ram3.md#where-the-layout-is-set)). In the u-by395 study, "The
upper limit of 12 nodes was due to limitations on the number of processes in the latitude direction of the domain"
([cell 14][ram3]); a forum answer explains such limits by a minimum grid size per process, as the halos sent north
and south "can't overlap" ([4580/2](https://forum.access-hive.org.au/t/4580/2)).

**Constraints between them.** The components' ranks add up to the job ([coupled load balance](coupled-load-balance.md)),
jobs over one node pay for whole nodes ([Gadi](../platforms/gadi.md#charging)), I/O tasks and layouts must fit the
ranks ([I/O](io.md)), and OpenMP threads multiply each rank's cores ([threading](threading.md)).

## Open questions

- Is the pinned 25 km layout faster than `AUTO_MASKTABLE` on the same 2429 ocean ranks? The studies ran the latter,
  the release runs the former. The minutes' figures for pull request 1162 state no run length or versions.
- How much `NONBLOCKING_UPDATES` saves on the 25 km and 8 km configurations, with versions.
- How CICE6's block size, `distribution_type` and `max_blocks` change the time of OM3's shared ranks.
- What the UM's `A_CONVECT_SEG_SIZE`, `A_SW_SEG_SIZE` and `A_LW_SEG_SIZE` do to its time on `normalsr`: 20 as of
  `release-piControl-2.1` ([namelists L578-L644](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/atmosphere/namelists#L578-L644)), 24 for ESM1.5 in [5565/6](https://forum.access-hive.org.au/t/5565/6).
- The smallest subdomain each rAM3 nest of u-by395 allows, as numbers.

[om3-25]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MC_25km_jra_ryf.ipynb
[om3-100]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MC_100km_jra_ryf.ipynb
[rom3]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-rOM3/panan4km_iceshelf.ipynb
[esm16]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-ESM1.6/piControl-2.0.ipynb
[n96e]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n96e-3.0/nci_access_am3.ipynb
[n512e]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n512e-1.0/nci_access_am3.ipynb
[ram3]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-rAM3/u-by395/nci_access_ram3.ipynb
