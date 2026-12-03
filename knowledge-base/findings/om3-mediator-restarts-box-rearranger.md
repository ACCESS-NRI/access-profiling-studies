---
summary: In ACCESS-OM3, PIO's box rearranger writes the mediator's restarts far faster than subset, 583 s to 33 s at 8 km and about 60 s to 6 s at 25 km.
status: draft
models: [ACCESS-OM3]
components: [CMEPS, PIO]
platforms: [gadi-sapphire-rapids]
tags: [io]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@27f2bbb9ef79587e273f0235aae507aacabb6c90
    branch: dev-MC_8km_jra_ryf
    model_version: access-om3/pr264-25
  - configuration: ACCESS-NRI/access-om3-configs@37fefcd3271aa9780c7dcb21c812f85a7eef8c0f
    branch: dev-MC_25km_jra_ryf
    model_version: access-om3/2026.05.004
confidence: medium
date: 2026-11-26
evidence:
  - https://github.com/ACCESS-NRI/access-om3-configs/commit/27f2bbb9ef79587e273f0235aae507aacabb6c90
  - https://github.com/ACCESS-NRI/access-om3-configs/commit/37fefcd3271aa9780c7dcb21c812f85a7eef8c0f
  - https://github.com/ACCESS-NRI/access-om3-configs/commit/1f85a1ed2b893593e77d77efe3ac3e60d4afcc97
---

# The box rearranger speeds up the mediator's restart writes in ACCESS-OM3

## Claim

In ACCESS-OM3, the mediator ([CMEPS](../components/cmeps.md)) writes its restart files through
[PIO](../components/pio.md). With PIO's subset rearranger (`pio_rearranger = 2` in `MED_modelio` of
`nuopc.runconfig`), the write took 583 s in the 8 km configuration and about 60 s in the 25 km one. With the box
rearranger (`pio_rearranger = 1`), it took 33 s and about 6 s
([27f2bbb](https://github.com/ACCESS-NRI/access-om3-configs/commit/27f2bbb9ef79587e273f0235aae507aacabb6c90)).
The development branches of the 8 km, 25 km and 100 km configurations have used the box rearranger for the
mediator since 2026-11-26.

## Evidence

- Pull request 1973 of access-om3-configs, merged into `dev-MC_8km_jra_ryf` as
  [27f2bbb](https://github.com/ACCESS-NRI/access-om3-configs/commit/27f2bbb9ef79587e273f0235aae507aacabb6c90)
  on 2026-11-26, gives the reason: "With the subset rearranger (`pio_rearranger = 2`), the mediator restart
  write is very slow because PIO makes thousands of small collective writes per variable. The box rearranger
  makes one write per variable (e.g. 583 s → 33 s on the 8km, ~60 s → ~6 s on the 25km)."
- The same pull request says that, with the box rearranger, `netcdf4p` "is as fast as `pnetcdf`", and moves
  the mediator back to `netcdf4p`. It also raises the PIO IO tasks of the mediator from 14 to 16 and of CICE
  from 1 to 33, and notes that "PIO requires `pio_numiotasks * pio_stride <= ntasks`".
- Its testing section: "with the box rearranger, the mediator restart write went from 583 s to 33 s on a
  1-day run, and more CICE IO tasks (28) cut the run time further."
- The box rearranger was set for the mediator of `dev-MC_25km_jra_ryf` in
  [37fefcd](https://github.com/ACCESS-NRI/access-om3-configs/commit/37fefcd3271aa9780c7dcb21c812f85a7eef8c0f),
  `dev-MC_100km_jra_ryf` in
  [c681e20](https://github.com/ACCESS-NRI/access-om3-configs/commit/c681e20962c91684f3d1d29690d0642c72a9250d)
  and `dev-MCW_100km_era_iaf` in
  [0317b61](https://github.com/ACCESS-NRI/access-om3-configs/commit/0317b6127ab0b0b5d7313005ff45485cf48c3ed4),
  all made on 2026-11-25 and merged on 2026-11-26 by pull requests 1969
  ([1f85a1e](https://github.com/ACCESS-NRI/access-om3-configs/commit/1f85a1ed2b893593e77d77efe3ac3e60d4afcc97)),
  1970 ([9b484d2](https://github.com/ACCESS-NRI/access-om3-configs/commit/9b484d2a25282630de8364ff69b8884a4b674ec4))
  and 1971 ([9eed5ba](https://github.com/ACCESS-NRI/access-om3-configs/commit/9eed5baa5f5b6956122ee415af868779efe7789e)),
  citing the same issue (1901). The messages of the three commits give no timings; those of the merges repeat
  the ones above.
- The testing section of pull request 1969, for `dev-MC_25km_jra_ryf`, gives the 25 km timing on its own: it was
  tested "on the 25km (box rearranger only): mediator restart write went from ~60 s to ~6 s. The IO task changes
  were not tested separately"
  ([1f85a1e](https://github.com/ACCESS-NRI/access-om3-configs/commit/1f85a1ed2b893593e77d77efe3ac3e60d4afcc97)).

## Caveats

- The timings were measured in the runs of issue 1901, which could not be opened here. The pull request
  gives the 8 km timings "on a 1-day run", and does not state which commit of the configuration the runs used,
  nor whether they were repeated. The versions above are those of the commits that made the change.
- The pull request says that its own counts of IO tasks were not tested: "This exact set of IO task counts has
  not been tested."
- The share of the run time that the restart write takes is not stated, so the effect on the throughput of a
  run is not known.
- The configuration commits that the ACCESS-OM3 scaling studies at access-model-scaling `ac39fbf` ran set the
  subset rearranger for the mediator, for example
  [`dev-MC_25km_jra_ryf` at 29ccf11](https://github.com/ACCESS-NRI/access-om3-configs/blob/29ccf118e5bdc09a246d339ac64f330c5b2e9473/nuopc.runconfig)
  ([study](../studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md)).
