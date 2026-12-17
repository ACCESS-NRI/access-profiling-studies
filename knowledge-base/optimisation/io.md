---
summary: Reading and writing files in ACCESS models (PIO tasks and rearrangers, FMS I/O layouts, diagnostics, restarts and collation, the UM I/O server) and known costs.
models: [ACCESS-OM2, ACCESS-OM3, ACCESS-rOM3, ACCESS-ESM1.5, ACCESS-ESM1.6, ACCESS-AM3, ACCESS-rAM3]
components: [PIO, FMS, CMEPS, CDEPS, CICE5, CICE6, MOM5, MOM6, UM]
tags: [io, timers, cost]
---

# I/O

## Concepts

- A model reads its inputs and forcing, and writes diagnostics and restarts. Writing blocks the ranks that do it,
  unless dedicated ranks or threads write while the others compute ([5520/20](https://forum.access-hive.org.au/t/5520/20);
  [cell 16][n512e]). Parallel I/O spreads the work over I/O tasks, which gather data from the compute tasks
  ([PIO](../components/pio.md#decomposition)).
- **How to tell.** Time the I/O: CICE's `ReadWrite` and `History` and the CDEPS stream regions
  ([PIO](../components/pio.md#timers)), the mediator's `med_phases_history_write` and `med_phases_restart_write`
  phases (see [CMEPS](../components/cmeps.md#timers) for what ESMF times), and the UM's I/O timer (below). See
  [reading timers](../methodology/reading-timers.md).
- **Answers.** The PIO settings below "only change how restart/history files are written, not the model state": their
  change passed ACCESS-OM3's reproducibility test ([27f2bbb](https://github.com/ACCESS-NRI/access-om3-configs/commit/27f2bbb9ef79587e273f0235aae507aacabb6c90)).

## In ACCESS models

**ACCESS-OM3 and ACCESS-rOM3.** The mediator, CDEPS and CICE6 write through PIO, set in the `<COMP>_modelio`
sections of `nuopc.runconfig`; MOM6 writes through FMS and ignores `OCN_modelio`
([Overview.md L59-L64](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/Overview.md?plain=1#L59-L64)).
The settings of each release are on [PIO](../components/pio.md#performance-settings).

- **Rearranger.** On 2026-11-26, the 8 km and 25 km development branches moved the mediator from PIO's subset
  rearranger to the box rearranger ([PIO rearranger](../glossary.md#pio-rearranger)): "With the subset rearranger
  (`pio_rearranger = 2`), the mediator restart write is very slow because PIO makes thousands of small collective
  writes per variable. The box rearranger makes one write per variable (e.g. 583 s → 33 s on the 8km, ~60 s → ~6 s
  on the 25km)". The 8 km figure is from "a 1-day run"
  ([27f2bbb](https://github.com/ACCESS-NRI/access-om3-configs/commit/27f2bbb9ef79587e273f0235aae507aacabb6c90),
  `dev-MC_8km_jra_ryf`; [1f85a1e](https://github.com/ACCESS-NRI/access-om3-configs/commit/1f85a1ed2b893593e77d77efe3ac3e60d4afcc97),
  `dev-MC_25km_jra_ryf`). The runs are in issue 1901. At 8 km, one 1-day run with each rearranger, with
  `access-om3/2026.05.004` on 8424 cores and 14 I/O tasks with a stride of 104 for the 1749 mediator PETs:
  `med_phases_restart_write` took 583 s and 33 s in `ESMF_Profile.summary`, and the run 21.4 and 11.9 minutes
  ([1901](https://github.com/ACCESS-NRI/access-om3-configs/issues/1901)). At 25 km, three consecutive 1-day runs with
  each, of the JRA55 IAF configuration with 4 I/O tasks for 274 PETs: 60 to 64 s and 5 to 7 s
  ([comment](https://github.com/ACCESS-NRI/access-om3-configs/issues/1901#issuecomment-6786043270)), "with the
  released model" ([comment](https://github.com/ACCESS-NRI/access-om3-configs/issues/1901#issuecomment-6785331654)).
  Neither states the commit of the configuration. At 8 km, the mediator also went back to `netcdf4p`
  from `pnetcdf`: "with the box rearranger it is as fast as `pnetcdf`"
  ([27f2bbb](https://github.com/ACCESS-NRI/access-om3-configs/commit/27f2bbb9ef79587e273f0235aae507aacabb6c90)).
  `release-MC_25km_jra_ryf-2.0-beta` still has the subset rearranger for the mediator
  ([nuopc.runconfig L309-L319](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L309-L319)).
- **I/O tasks.** "PIO requires `pio_numiotasks * pio_stride <= ntasks`", so with one I/O task per full node "the
  partly-used last node gets no IO task"
  ([61b4fdd](https://github.com/ACCESS-NRI/access-om3-configs/commit/61b4fdd8ff25b40698c6c848122c844c0b828816)).
  At 27f2bbb the 8 km gives the mediator 16 I/O tasks with a stride of 104 and CICE 33 with a stride of 52
  ([nuopc.runconfig L309-L342](https://github.com/ACCESS-NRI/access-om3-configs/blob/27f2bbb9ef79587e273f0235aae507aacabb6c90/nuopc.runconfig#L309-L342)):
  "more CICE IO tasks (28) cut the run time further. This exact set of IO task counts has not been tested". At 1f85a1e
  the 25 km gives each 2 tasks with a stride of 104, and "The IO task changes were not tested separately"
  ([nuopc.runconfig L309-L342](https://github.com/ACCESS-NRI/access-om3-configs/blob/1f85a1ed2b893593e77d77efe3ac3e60d4afcc97/nuopc.runconfig#L309-L342)).
  PIO rejects `pio_numiotasks * pio_stride > ntasks` "even when all the IO ranks exist": 3 tasks with a stride of 104
  on the 274 ranks of the 25 km "fails with `PIO_EINVAL`, and the model aborts at startup with no error message".
  This is reported upstream as NCAR/ParallelIO issue 1986, and tuning the counts per configuration is still to do
  ([1901](https://github.com/ACCESS-NRI/access-om3-configs/issues/1901#issuecomment-7178993418), 2026-11-26).
  No configuration sets asynchronous I/O tasks ([PIO](../components/pio.md#performance-settings)).
- **MOM6** writes netCDF-4 with `deflate_level = 4` and `shuffle`, and `diag_manager_nml` sets
  `flush_nc_files = .true.`
  ([input.nml L15-L31](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/input.nml#L15-L31));
  `PARALLEL_RESTARTFILES = True` groups the ranks that write each restart file by `IO_LAYOUT`
  ([MOM6](../components/mom6.md#performance-settings)). A forum answer says `IO_LAYOUT = 1, 1` "effectively collates
  your output when diagnostics are posted", but a regional diagnostic without the root rank is then written one file
  per rank ([5262/3](https://forum.access-hive.org.au/t/5262/3)). Payu collates the files, restarts included, with
  `mppnccombine-fast` on 4 cores
  ([config.yaml L64-L71](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/config.yaml#L64-L71)).
- **Diagnostics.** The release notes state that MOM6's density-coordinate diagnostics "add ~30 min per model year to
  the runtime and can be removed if not needed" for `release-MC_25km_jra_ryf-1.0-beta` (ACCESS-OM3 2025.05.001;
  [4494/3](https://forum.access-hive.org.au/t/4494/3)), and "~30 min / year" for `release-MC_25km_jra_iaf-1.0-beta`
  (2025.08.001; [4494/4](https://forum.access-hive.org.au/t/4494/4)). CICE6 writes daily and monthly history,
  deflated, with `history_chunksize = 720, 540`
  ([ice_in L1-L18](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/ice_in#L1-L18));
  its coordinates were removed from the history output as they "slow down multiple history file at once"
  ([6b8e62d](https://github.com/ACCESS-NRI/access-om3-configs/commit/6b8e62d2f9080ad244c4b7fef649562eb82c1590), 2024-04-05).
- **Restarts and inputs.** As of `release-MC_25km_jra_ryf-2.0-beta`, a run of one year writes restarts once, at its
  end ([nuopc.runconfig L272-L279](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L272-L279)).
  The CDEPS restarts are written "only for performance reasons": they "reduce startup cost associated with reading the
  input dataset time axis information"
  ([NUOPC-driver.md L44](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/infrastructure/NUOPC-driver.md?plain=1#L44)).

**ACCESS-OM2.** CICE5 fixes its PIO settings in its code, and the releases pass the OMPIO flags
`--mca io ompio --mca io_ompio_num_aggregators 1` to MPI ([PIO](../components/pio.md#performance-settings)). As of the
`-4.1` releases (`access-om2/2026.08.001`), MOM5 writes with `io_layout` 4,3 at 1°, 6,5 at 0.25° and 5,5 at 0.1°, and
payu collates its files with `mppnccombine` at 1° and `mppnccombine-fast` at 0.25° and 0.1°
([1° config.yaml L79-L85](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L79-L85);
[0.25° L76-L83](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/config.yaml#L76-L83);
[0.1° L77-L84](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/config.yaml#L77-L84);
[MOM5](../components/mom5.md#decomposition), [I/O layout](../components/mom5.md#performance-settings)).

**ACCESS-ESM1.5 and ACCESS-ESM1.6.** As of `release-piControl-2.1` (`access-esm1p6/2026.04.002`), MOM5 writes with
`io_layout = 1,1` ([input.nml L205-L207](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ocean/input.nml#L205-L207))
and payu does not collate
([config.yaml L113-L115](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L113-L115)).
During ESM1.6's development, the configurations produced "over 30,000 ocean files that are collated to a total of 177
files", suspected of causing file-system errors; an `io_layout` was tested to cut the files by an order of magnitude,
which "should make the collation a lot faster" ([3114/115](https://forum.access-hive.org.au/t/3114/115), 2025-02-24).
The UM times its I/O with `L_IO_TIMER=.TRUE.`
([namelists L95-L96](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/atmosphere/namelists#L95-L96)).

**ACCESS-AM3 and ACCESS-rAM3.** The UM can write through an I/O server, ranks of its own that write while the model
runs ([5520/20](https://forum.access-hive.org.au/t/5520/20)).

- As of `release-n96e-3.0` (UM v13.8), the I/O server is not used, "Despite this, IO takes, at most, 5% of the total
  runtime in these tests" ([cell 15][n96e]).
- As of `release-n512e-1.0` (UM v13.8), `MAIN_IOS_NPROC=48` I/O server ranks run 2 threads each, "a listener thread
  and a writer thread", and are "interleaved among the atmosphere ranks by the UM rather than being placed on nodes
  of their own" ([cell 16][n512e]; [process placement](process-placement.md)).
- A forum answer on AM3 1.0 alpha: with the I/O server, "the model will write the output files while running the model
  (instead of having to stop the integration to write the output). You will see a reduction in the wall time needed";
  it needs "2 or more OpenMP threads" and `MAIN_IOS_NPROC`, and the example also sets `io_timing=1`
  ([5520/20](https://forum.access-hive.org.au/t/5520/20)).

## Open questions

- The best I/O task counts and strides for the mediator and CICE6 at 8 km and 25 km: the commits say this set "has not
  been tested", and issue 1901 leaves their tuning to do.
- What the box rearranger saves for the mediator's history and CICE6's restarts, beside the mediator restart.
- Whether asynchronous PIO tasks (`pio_asyncio_ntasks`) would hide the mediator's writes.
- What `flush_nc_files = .true.` and the density diagnostics cost at the current releases.
- What the I/O server saves in the n512e configuration; the study did not run without it.
- How long ESM1.6 spends writing with `io_layout = 1,1`, against a larger I/O layout and collation.

[n96e]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n96e-3.0/nci_access_am3.ipynb
[n512e]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n512e-1.0/nci_access_am3.ipynb
