---
summary: What sets the time steps and coupling intervals of ACCESS models, their values in each configuration, and the trade-off between stability and cost.
models: [ACCESS-OM2, ACCESS-OM3, ACCESS-rOM3, ACCESS-ESM1.5, ACCESS-ESM1.6, ACCESS-rAM3]
components: [MOM5, MOM6, CICE4, CICE5, CICE6, UM, WW3, CMEPS, OASIS3-MCT, libaccessom2]
tags: [time-stepping, coupling, cost]
---

# Time stepping

## Concepts

- Each component advances in steps, and the longest stable step depends on what it resolves. MOM6's baroclinic step
  `DT` "needs to be short enough to resolve internal gravity waves, inertial oscillations and advection on the
  horizontal grid (i.e. this is resolution-dependent)", while its thermodynamic step `DT_THERM` can be set "to resolve
  the relevant physics (e.g. one to three hours or so to capture the diurnal cycle), independent of the horizontal grid
  resolution" ([NUOPC-driver.md L81-L83](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/NUOPC-driver.md?plain=1#L81-L83)).
- **Stability against cost.** More steps cost more time: the ACCESS-rAM3 study attributes the different run times of
  its two nests to the inner nest "having more timesteps and resolving advection explicitly" ([cell 14][ram3]). The
  guidance of ACCESS-OM2's 0.1° release puts the trade-off in one place: its 300 s step "is stable for a startup from
  rest, but very slow", to be raised "for improved throughput", but "you may need to decrease the timestep
  occasionally to avoid instability" ([accessom2.nml L9-L12](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/accessom2.nml#L9-L12)).
- **Sub-steps.** Most components split their step: MOM6 into five steps, from the barotropic `DTBT` to remapping
  ([MOM6](../components/mom6.md#performance-settings)); CICE into thermodynamic, dynamic (`ndtd` per thermodynamic
  step) and elastic (`ndte`) steps ([CICE](../components/cice.md#performance-settings)); WW3 into four controls
  ([WW3](../components/ww3.md#performance-settings)). The UM sets its steps per period ([UM](../components/um.md#performance-settings)).
- **Coupling.** The [coupling interval](../glossary.md#coupling-interval) is how often components exchange fields. In
  ACCESS-OM3 it is the period of `nuopc.runseq`, which is also the driver's step and CICE6's thermodynamic step
  ([CMEPS](../components/cmeps.md#performance-settings); [CICE](../components/cice.md#performance-settings)). MOM6's
  `DT` is an integer fraction of it, and with `THERMO_SPANS_COUPLING = True` a thermodynamic step can span several
  coupling steps ([MOM_input L52-L65](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/MOM_input#L52-L65)),
  though not three: in a cold-start run, that "puts the thermodynamic steps out of phase with the run and restart
  boundaries, and the model crashes when writing restarts" ([NUOPC-driver.md L85-L86](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/NUOPC-driver.md?plain=1#L85-L86)). Changing
  the interval "requires reviewing the timesteps of all coupled components" ([L102](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/NUOPC-driver.md?plain=1#L102)).
- **How to tell.** A step too long for the model's state shows as CFL errors and crashes: in CICE, raising `ndtd` "can
  resolve 'bad departure points' CFL errors"
  ([Overview.md L109](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/Overview.md?plain=1#L109)).
  MOM6 writes its maximum CFL number to `mom6.out` and `ocean.stats`; "As long as this remains under 0.5, there won't
  be velocity truncations" (a forum answer of 2023 on a MOM6 Antarctic configuration,
  [459/2](https://forum.access-hive.org.au/t/459/2)).
- **Checking a change.** For WW3's steps, the MCW documentation asks for "a short comparison experiment from the
  same initial state or restart as a baseline", comparing the wave fields "and runtime", and warns that "A short
  successful test is an initial check, not proof of long-term coupled stability"
  ([MCW_100km.md L218-L226](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/MCW_100km.md?plain=1#L218-L226)).

## In ACCESS models

| Configuration, as of | Ocean | Sea ice | Other | Coupling |
|---|---|---|---|---|
| `release-MC_25km_jra_ryf-2.0-beta` | MOM6 `DT` 900 s, `DT_THERM` 7200 s ([MOM_input L52-L61](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/MOM_input#L52-L61)) | CICE6 900 s, no `ndtd` set ([ice_in L1-L18](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/ice_in#L1-L18)) | | 900 s ([nuopc.runseq L2](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runseq#L2)) |
| `release-MCW_100km_era_iaf-1.0-beta` | 1800 s, 7200 s ([L38-L47](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/MOM_input#L38-L47)) | 1800 s, no `ndtd` set | WW3 `dtmax` 1800 s, `dtcfl` and `dtcfli` 600 s, `dtmin` 50 s ([wav_in L1-L5](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/wav_in#L1-L5)) | 1800 s ([L2](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/nuopc.runseq#L2)) |
| `dev-MC_8km_jra_ryf` at `27f2bbb` | 240 s, 3600 s ([L54-L63](https://github.com/ACCESS-NRI/access-om3-configs/blob/27f2bbb9ef79587e273f0235aae507aacabb6c90/MOM_input#L54-L63)) | 240 s, `ndtd = 2` ([ice_in L2](https://github.com/ACCESS-NRI/access-om3-configs/blob/27f2bbb9ef79587e273f0235aae507aacabb6c90/ice_in#L2)) | | 240 s ([L2](https://github.com/ACCESS-NRI/access-om3-configs/blob/27f2bbb9ef79587e273f0235aae507aacabb6c90/nuopc.runseq#L2)) |
| ACCESS-rOM3 at `b4372be` | 150 s, 150 s ([L7-L12](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/MOM_input#L7-L12)) | 150 s, `ndtd = 4` ([ice_in L18](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/ice_in#L18)) | | 150 s ([L2](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/nuopc.runseq#L2)) |
| ACCESS-OM2 `-4.1`, 1°, 0.25° and 0.1° | MOM5 5400, 1350 and 300 s | CICE5 the same; `ndtd` 1, 1 and 2 | | MOM5–CICE5 the same ([libaccessom2](../components/libaccessom2.md#performance-settings); [CICE](../components/cice.md#performance-settings)) |
| `release-piControl-2.1` (ESM1.6) | MOM5 3600 s ([input.nml L210](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ocean/input.nml#L210)) | CICE5 3600 s ([input_ice.nml L8-L9](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ice/input_ice.nml#L8-L9)) | UM 48 steps a day ([namelists L208-L209](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/atmosphere/namelists#L208-L209)) | ice–ocean 3600 s, atmosphere–ice 10800 s ([namcouple L194, L409, L565, L645](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/coupler/namcouple#L194-L645)) |
| `release-preindustrial+concentrations-2.0` (ESM1.5) | MOM5 3600 s ([input.nml L206](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/ocean/input.nml#L206)) | CICE4 3600 s ([input_ice.nml L8-L10](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/ice/input_ice.nml#L8-L10)) | UM 48 steps a day ([namelists L209-L210](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/atmosphere/namelists#L209-L210)) | ice–ocean 3600 s, atmosphere–ice 10800 s ([input_ice.nml L8-L10](https://github.com/ACCESS-NRI/access-esm1.5-configs/blob/release-preindustrial+concentrations-2.0/ice/input_ice.nml#L8-L10)) |

**ACCESS-OM3 and ACCESS-rOM3.**

- **The first year.** The release notes of `release-MC_25km_jra_ryf-1.0-beta` (ACCESS-OM3 2025.05.001) state: "When
  starting from scratch, the first model year runs more slowly, taking about 5 hours of walltime and ~17.5kSU. From
  the second year onward, performance improves to around 4 hours 30 minutes of walltime and ~15.5kSU per model year"
  ([4494/3](https://forum.access-hive.org.au/t/4494/3)). On `dev-MC_25km_jra_ryf`,
  [5f2a907](https://github.com/ACCESS-NRI/access-om3-configs/commit/5f2a90713bf21fe5d8c08abc5f0f9ebfcb767046)
  (2025-09-01, with `access-om3/2025.05.001`) then set `MAX_TR_DIFFUSION_CFL = 2.0`, "reducing excessive diffusion
  sub-iterations during cold-start spin-up and significantly speeding up the 1st year model performance". With
  `CHECK_DIFFUSIVE_CFL = True`, it "locally limit[s] the along-isopycnal tracer diffusivity", and "The number of
  diffusive iterations is often this value or the next greater integer"
  ([MOM_input L787-L794](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/MOM_input#L787-L794)).
  The 2.0-beta, MCW and 8 km configurations above set it.
- **Long thermodynamic steps.** In the MCW release, `DT_THERM = 7200` s with `THERMO_SPANS_COUPLING = True` "allow one
  thermodynamic step to span four coupling intervals"
  ([MCW_100km.md L34](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/MCW_100km.md?plain=1#L34)).
  The 2023 forum answer adds that a `DT_THERM` longer than `DT` "could save a bit too" ([459/2](https://forum.access-hive.org.au/t/459/2)).
- **Sea-ice dynamics.** `ndtd = 2` came to the 8 km configuration in
  [70fd950](https://github.com/ACCESS-NRI/access-om3-configs/commit/70fd950177ba441d592d333e7079dbece0a71e4a)
  (2026-10-30, "Align 8km CICE ndtd and history precision with test2"), which gives no reason. An ACCESS-OM3 user got
  past a crash by running a year with `ndtd = 2`, then went back to `ndtd = 1`
  ([7077/8](https://forum.access-hive.org.au/t/7077/8)).
- **Waves.** The MCW documentation derives `dtcfl` from the grid ("0.9 Dmin / cg,max ≈ 644 s, above the selected
  `dtcfl = 600 s`") and sets `dtmax` by "the approximate `3 × dtcfl` guideline"; WW3 subdivides each coupling
  interval itself ([MCW_100km.md L101-L112](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/MCW_100km.md?plain=1#L101-L112)).

**ACCESS-OM2.** One step, `ice_ocean_timestep`, sets MOM5's and CICE5's steps and their coupling; the releases' comments
on raising it are on [libaccessom2](../components/libaccessom2.md#performance-settings).

**ACCESS-ESM1.5 and ACCESS-ESM1.6.** As of `release-piControl-2.1`, OASIS3-MCT exchanges the atmosphere–ice fields
every 10800 s, with `LAG=+1800` towards the ice and `LAG=+3600` back
([namcouple L194-L195, L645-L646](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/coupler/namcouple#L194-L646)).
No study here varies these periods or steps.

**ACCESS-rAM3.** As of `u-by395/nci_access_ram3` (UM 13.5), the inner nest, at 0.0198° against 0.11°, "requires
approximately 5.6 times as many time-steps for the same in-simulation run-time" ([cell 14][ram3]). In the ACCESS-rAM3
beta, a run that failed with NaNs for one start date ([4418/12](https://forum.access-hive.org.au/t/4418/12)) ran after
"Reducing the GAL9 timestep rg01_rs01_m01_dt from 300 to 150" ([4418/13](https://forum.access-hive.org.au/t/4418/13)).

## Open questions

- What does the first year of ACCESS-OM3 at 25 km cost since `MAX_TR_DIFFUSION_CFL = 2.0`, against later years, with
  versions? The figures of the 1.0-beta predate it.
- How far below their stability limits do the releases' `DT`, `DT_THERM` and coupling steps run, and what would
  longer ones save at 25 km and 8 km?
- What does `ndtd = 2` cost at 8 km against `ndtd = 1`, and is it needed after spin-up?
- What do the WW3 steps of the MCW configuration cost, and how much does WW3's time change with `dtcfl`?
- What would other coupling periods cost or save in ACCESS-ESM1.6?
- What does the 150 s GAL9 step cost in ACCESS-rAM3 against 300 s?

[ram3]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-rAM3/u-by395/nci_access_ram3.ipynb
