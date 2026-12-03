---
summary: At a 1800 s coupling step on 208 cores, ACCESS-OM3 MCW_100km_era_iaf ran 21% faster with 56 shared ranks and CICE6 roundrobin than with 24 and cartesian.
status: draft
models: [ACCESS-OM3]
components: [CICE6, CMEPS, MOM6, WW3]
platforms: [gadi-sapphire-rapids]
tags: [load-balance, layout, decomposition, coupling]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@393901eb18cc34b3da7199cf65af74e582cc8022
    branch: dev-MCW_100km_era_iaf
    model_version: access-om3/2026.05.004
    note: the first commit with both the 1800 s coupling step and the new layout; the runs of issue 1381 do not state their commit or module, and the branch loaded 2026.05.004 from 2026-09-24 until 2026-12-03
confidence: medium
date: 2026-10-23
evidence:
  - https://github.com/ACCESS-NRI/access-om3-configs/issues/1381#issuecomment-6306632405
  - https://github.com/ACCESS-NRI/access-om3-configs/issues/1381#issuecomment-6307263582
  - https://github.com/ACCESS-NRI/access-om3-configs/commit/232e32dda9310f219734772b7c07c31c2f6c0796
  - https://github.com/ACCESS-NRI/access-om3-configs/commit/393901eb18cc34b3da7199cf65af74e582cc8022
---

# More shared cores with CICE6's roundrobin cut ACCESS-OM3 MCW 100 km's time by a fifth at 1800 s coupling

## Claim

In ACCESS-OM3 MCW_100km_era_iaf on 2 Sapphire Rapids nodes (208 cores), with a coupling step of 1800 s, the ranks
that CICE6, the mediator, the data atmosphere and the data runoff share limited each step. Moving 32 of WW3's cores to
them, from 24 shared, 96 MOM6 and 88 WW3 ranks to 56, 96 and 56, and switching CICE6's `distribution_type` from
`cartesian` to `roundrobin`, cut the wall time of a model day from 34.6 s to 27.3 s, by 21%, in matched 1-month runs.
The sources do not state the module; the branch loaded `access-om3/2026.05.004` then. Most of the saving comes from
`roundrobin`: with `cartesian`, the extra shared cores saved 3.3%.

## Evidence

- Issue 1381 of access-om3-configs (2026-10-21): at the old layout, MOM6 waited 36% and WW3 61% of the time; at
  the new one, 23% and 28%. The wall time per model day fell from 34.6 to 27.3 s, and the cost per model year from
  1,683 SU measured to about 1,325 SU projected. "`ocean.stats` was bit-identical across the 31-day tests, with zero
  truncations in both"
  ([comment](https://github.com/ACCESS-NRI/access-om3-configs/issues/1381#issuecomment-6306632405)).
- A follow-up separates the two changes: 34.62 s per model day with 24 shared ranks and `cartesian`, 33.48 s with 56
  and `cartesian`, 27.27 s with 56 and `roundrobin`. "At 56 PEs, `cartesian` leaves CICE unevenly loaded; `roundrobin`
  balances the work and unlocks the benefit of the extra PEs" (about 85% of the saving). All three runs had
  bit-identical `ocean.stats`
  ([comment](https://github.com/ACCESS-NRI/access-om3-configs/issues/1381#issuecomment-6307263582)).
- Pull request 1834, merged as
  [232e32d](https://github.com/ACCESS-NRI/access-om3-configs/commit/232e32dda9310f219734772b7c07c31c2f6c0796)
  on 2026-10-22, made the change. It tested "five 2-node layouts, as matched 1-month traced cold starts from
  1958-01-01, at 1800 s coupling": "`roundrobin` alone at 24 shared PEs: no gain", and "Moving a further 8 PEs from
  WW3 to OCN: 3.9% slower". It gives "≈1,330 SU per model year measured over 3 years, against 1,683". The
  configuration loads `access-om3/2026.05.004` before and after it
  ([config.yaml L22](https://github.com/ACCESS-NRI/access-om3-configs/blob/232e32dda9310f219734772b7c07c31c2f6c0796/config.yaml#L22)).
- Pull request 1829, merged as
  [393901e](https://github.com/ACCESS-NRI/access-om3-configs/commit/393901eb18cc34b3da7199cf65af74e582cc8022)
  the next day, set the 1800 s coupling step, which "addresses the ice–ocean oscillation, excessive CAA ice build-up
  and CICE negative-area crashes" of issue 1779, at a cost "approximately 74% higher with the current layout".
  From that commit, the branch has both
  ([nuopc.runconfig L30-L58](https://github.com/ACCESS-NRI/access-om3-configs/blob/393901eb18cc34b3da7199cf65af74e582cc8022/nuopc.runconfig#L30-L58);
  [ice_in L74](https://github.com/ACCESS-NRI/access-om3-configs/blob/393901eb18cc34b3da7199cf65af74e582cc8022/ice_in#L74);
  [nuopc.runseq L2](https://github.com/ACCESS-NRI/access-om3-configs/blob/393901eb18cc34b3da7199cf65af74e582cc8022/nuopc.runseq#L2)).
  As of 2026-12-03 the branch keeps them, with `access-om3/2026.11.000`
  ([84ba10f config.yaml L22](https://github.com/ACCESS-NRI/access-om3-configs/blob/84ba10f93a7f92d94c816c58acf2ee0b834f22cf/config.yaml#L22)).

## Caveats

- One run per layout, a month each from a cold start; only the cost per model year of the new layout was measured
  over longer runs. The runs are reported in an issue and a pull request, not packaged as a study, and do not state
  their commit.
- The best layout depends on the coupling step. At 3600 s, the branch moved 24 ranks from WW3 to MOM6 instead (24, 72
  and 112 to 24, 96 and 88), about 9% faster in one-year runs, and `roundrobin` then gave "~2% lower step time,
  ~0.5% improvement in throughput"
  ([comment](https://github.com/ACCESS-NRI/access-om3-configs/issues/1381#issuecomment-5249717815);
  [691ff4d](https://github.com/ACCESS-NRI/access-om3-configs/commit/691ff4da6cd043a22afe40428671514e4fd6c0a9)).
- The costs in SU are as the sources state them, the new layout's 1,325 SU a projection.
- Whether the layout is still the fastest with `access-om3/2026.11.000`, which the branch now loads, is not measured.

## Open questions

- How the shared ranks would scale beyond 56 at this step, and whether 3 nodes would cost less per model year. At
  3600 s, 3 nodes gave 29% more throughput for 16% more SU per model year
  ([comment](https://github.com/ACCESS-NRI/access-om3-configs/issues/1381#issuecomment-5249717815)).
