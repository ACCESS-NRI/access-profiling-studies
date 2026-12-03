---
summary: In ACCESS-OM3, PIO's box rearranger writes the mediator's restarts far faster than subset, 583 s to 33 s at 8 km and about 60 s to 6 s at 25 km.
status: draft
models: [ACCESS-OM3]
components: [CMEPS, PIO]
platforms: [gadi-sapphire-rapids]
tags: [io]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@6c256c313762e082775fd93e9262c5b6636723ab
    branch: dev-MC_8km_jra_ryf
    model_version: access-om3/2026.05.004
    note: the 8 km runs of issue 1901 do not state their commit; this is the branch's last commit before them, which loads pr264-25 and writes the mediator with pnetcdf, while the runs loaded 2026.05.004 and, by the issue's analysis, wrote with netcdf4p
  - configuration: ACCESS-NRI/access-om3-configs@b15101f9d16b783e6dd090d76d34125acb931fd0
    branch: dev-MC_25km_jra_iaf
    model_version: access-om3/2026.05.004
    note: the 25 km runs of issue 1901 used "the released model" and do not state their commit; this is the branch's last commit before them, which loads 2026.05.004, the latest release then. The nuopc.runconfig in the issue's diff is not this commit's, so the runs had changes of their own
  - configuration: ACCESS-NRI/access-om3-configs@27f2bbb9ef79587e273f0235aae507aacabb6c90
    branch: dev-MC_8km_jra_ryf
    model_version: access-om3/pr264-25
    note: the commit that made the change at 8 km
  - configuration: ACCESS-NRI/access-om3-configs@37fefcd3271aa9780c7dcb21c812f85a7eef8c0f
    branch: dev-MC_25km_jra_ryf
    model_version: access-om3/2026.05.004
confidence: medium
date: 2026-11-26
evidence:
  - https://github.com/ACCESS-NRI/access-om3-configs/issues/1901
  - https://github.com/ACCESS-NRI/access-om3-configs/issues/1901#issuecomment-6785331654
  - https://github.com/ACCESS-NRI/access-om3-configs/issues/1901#issuecomment-6786043270
  - https://github.com/ACCESS-NRI/access-om3-configs/commit/27f2bbb9ef79587e273f0235aae507aacabb6c90
  - https://github.com/ACCESS-NRI/access-om3-configs/commit/37fefcd3271aa9780c7dcb21c812f85a7eef8c0f
  - https://github.com/ACCESS-NRI/access-om3-configs/commit/1f85a1ed2b893593e77d77efe3ac3e60d4afcc97
---

# The box rearranger speeds up the mediator's restart writes in ACCESS-OM3

## Claim

In ACCESS-OM3, the mediator ([CMEPS](../components/cmeps.md)) writes its restart files through
[PIO](../components/pio.md). With PIO's subset rearranger (`pio_rearranger = 2` in `MED_modelio` of
`nuopc.runconfig`), the write took 583 s in the 8 km configuration and 60 to 64 s in the 25 km one, with
`access-om3/2026.05.004`. With the box rearranger (`pio_rearranger = 1`), it took 33 s and 5 to 7 s
([1901](https://github.com/ACCESS-NRI/access-om3-configs/issues/1901)). The development branches of the 8 km,
25 km and 100 km configurations have used the box rearranger for the mediator since 2026-11-26.

## Evidence

- **8 km**, issue 1901 of access-om3-configs (2026-11-09): one 1-day run of `dev-MC_8km_jra_ryf` with each
  rearranger, on 8424 cores, with 14 I/O tasks and a stride of 104 for the 1749 mediator PETs. The two runs'
  `nuopc.runconfig` differ only in `pio_rearranger`. `med_phases_restart_write` took 583.15 s with subset and 33.17 s
  with box in `ESMF_Profile.summary`, and the whole run 21.4 and 11.9 minutes
  ([1901](https://github.com/ACCESS-NRI/access-om3-configs/issues/1901)). Both runs were "done with the released model
  `access-om3/2026.05.004`"
  ([comment](https://github.com/ACCESS-NRI/access-om3-configs/issues/1901#issuecomment-6741456983)).
- **25 km**, the same issue (2026-11-11): three consecutive 1-day runs (`output000` to `output002` of one
  experiment) of the JRA55 IAF configuration with each rearranger, with 4 I/O tasks for 274 PETs and `netcdf4p`. The
  write took 63.61, 62.98 and 60.29 s with subset, and 5.03, 6.22 and 6.88 s with box, "~9x"
  ([comment](https://github.com/ACCESS-NRI/access-om3-configs/issues/1901#issuecomment-6786043270)). The runs were to
  be made "with the released model"
  ([comment](https://github.com/ACCESS-NRI/access-om3-configs/issues/1901#issuecomment-6785331654)). On that day
  `dev-MC_25km_jra_iaf` loaded `access-om3/2026.05.004`
  ([b15101f config.yaml L22](https://github.com/ACCESS-NRI/access-om3-configs/blob/b15101f9d16b783e6dd090d76d34125acb931fd0/config.yaml#L22)),
  the latest release until `2026.11.000` on 2026-11-30.
- Pull request 1973 of access-om3-configs, merged into `dev-MC_8km_jra_ryf` as
  [27f2bbb](https://github.com/ACCESS-NRI/access-om3-configs/commit/27f2bbb9ef79587e273f0235aae507aacabb6c90)
  on 2026-11-26, gives the reason: "With the subset rearranger (`pio_rearranger = 2`), the mediator restart
  write is very slow because PIO makes thousands of small collective writes per variable. The box rearranger
  makes one write per variable (e.g. 583 s → 33 s on the 8km, ~60 s → ~6 s on the 25km)."
- The same pull request says that, with the box rearranger, `netcdf4p` "is as fast as `pnetcdf`", and moves
  the mediator back to `netcdf4p`. It also raises the PIO IO tasks of the mediator from 14 to 16 and of CICE
  from 1 to 33, and notes that "PIO requires `pio_numiotasks * pio_stride <= ntasks`".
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
  citing the same issue (1901). The issue's summary lists these and their cherry-picks, and says that "All reproduce
  bit-for-bit" ([comment](https://github.com/ACCESS-NRI/access-om3-configs/issues/1901#issuecomment-7178993418)).
- **Why**, as an analysis in the issue explains it, which the comment attributes to Claude: on PIO 2.6.8's
  `netcdf4p` path, each I/O task makes one collective `nc_put_vara` per contiguous region of its data, per variable.
  The mediator's ocean mesh keeps MOM6's block order, so under subset each I/O task's rows break at every land block:
  at 8 km with 14 I/O tasks, up to 3150 collective writes per variable, against 1 under box. It counted the MPI
  calls within each write "with a PMPI wrapper on a standalone replay of PIO's call sequence". PnetCDF with subset
  is fast because PIO puts all of a variable's regions into one call
  ([comment](https://github.com/ACCESS-NRI/access-om3-configs/issues/1901#issuecomment-6758010508)).

## Caveats

- The runs are reported in an issue, not packaged as a study. At 8 km there is one run with each rearranger; at
  25 km, three consecutive days of one experiment, which agree within 4 s. Neither comment states the commit of the
  configuration, and the 25 km runs name the model only as "the released model".
- The issue's runs simulate 1 day. How much of a longer run the restart write takes is not measured.
- The pull request says that its own counts of IO tasks were not tested: "This exact set of IO task counts has
  not been tested."
- The configuration commits that the ACCESS-OM3 scaling studies at access-model-scaling `ac39fbf` ran set the
  subset rearranger for the mediator, for example
  [`dev-MC_25km_jra_ryf` at 29ccf11](https://github.com/ACCESS-NRI/access-om3-configs/blob/29ccf118e5bdc09a246d339ac64f330c5b2e9473/nuopc.runconfig)
  ([study](../studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md)).
