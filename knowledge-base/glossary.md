# Glossary

The terms of the knowledge base, in alphabetical order. Link a term as `glossary.md#<term>`, such as
[`glossary.md#sypd`](#sypd). A definition that depends on a version says so.

## Bit-for-bit

Two runs are bit-for-bit, or bitwise reproducible, when their outputs are identical to the last bit.
model-config-tests checks this for ACCESS configurations in four ways: a run against the checksums stored with
the configuration, two runs of one day against each other, two consecutive runs of one day against one
run of two days, which checks restarts, and the second of two consecutive runs of one day against that of a repeat
([test_bit_reproducibility.py, v0.2.7](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/src/model_config_tests/config_tests/test_bit_reproducibility.py#L184-L341)).
See [reproducibility](methodology/reproducibility.md).

## Block

The unit of parallel work of CICE. Its grid is cut into blocks of `block_size_x` × `block_size_y` cells, and
the blocks are shared among the ranks according to `distribution_type`, `processor_shape` and
`distribution_wght` in `ice_in`
([ice_domain.F90](https://github.com/CICE-Consortium/CICE/blob/CICE6.6.3/cicecore/cicedyn/infrastructure/ice_domain.F90#L130-L139)).
`max_blocks` is the most blocks a rank may hold, computed by CICE when it is
-1. The distributions include cartesian ones, a "rake" for load balance, space-filling curves, and
"roundrobin", "sectrobin", "sectcart" and "spiralcenter", which allow more freedom in the number of ranks
([CICE 6.6.3 documentation](https://github.com/CICE-Consortium/CICE/blob/CICE6.6.3/doc/source/user_guide/ug_implementation.rst?plain=1#L236-L250),
[and](https://github.com/CICE-Consortium/CICE/blob/CICE6.6.3/doc/source/user_guide/ug_implementation.rst?plain=1#L687-L694)).
See [CICE](components/cice.md).

## Coupling interval

How often coupled components exchange fields. In ACCESS-OM3 it is the period of the run sequence in
`nuopc.runseq`, written `@900` for 900 seconds as of `release-MC_25km_jra_ryf-2.0-beta`
([nuopc.runseq](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runseq#L2)).
The `ocn_cpl_dt` of `nuopc.runconfig` is ignored unless `stop_option` is `nsteps`, as its comment says
([nuopc.runconfig](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L271)).
See [time stepping](optimisation/time-stepping.md).

## Critical path

What the rest of a run waits for, and so what sets its run time. Within a region, it is the slowest PE: `tmax`
"is the time of the PE that spent longest in a region, which is the time the rest of the run had to wait for"
([access-profiling v0.3, analysing data](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/analysing-data.md?plain=1#L164-L165)).
Between components, access-profiling's example (synthetic data) shares the same cores out differently between the
ocean and the sea ice: "giving the sea ice more cores makes it faster, and yet the whole model gets slower. Why?
The cores come from the ocean, which the whole model waits for"
([best layout](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/best-layout.md?plain=1#L185-L190)).
In ACCESS-OM3, the mediator, the data atmosphere, the sea ice and the data runoff take turns on shared cores,
and the ocean runs beside them on cores of its own
([access-profiling v0.3, ACCESS models](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L199-L201)).
See [coupled load balance](optimisation/coupled-load-balance.md).

## Halo

The cells around a subdomain that hold copies of the cells of its neighbours, so that a rank can compute near
the edges of its subdomain. They are refreshed by halo updates, or exchanges, between neighbouring ranks. CICE
calls them ghost cells, and has a halo one cell wide
([CICE 6.6.3 documentation](https://github.com/CICE-Consortium/CICE/blob/CICE6.6.3/doc/source/user_guide/ug_implementation.rst?plain=1#L202-L219)).

## Layout

The parallel layout of a run: the cores and threads of each component, where they sit, and how the grid of
each component is decomposed among its ranks. What sets it differs by model. In ACCESS-OM2, the cores of each
submodel in `config.yaml`, the process grid of MOM5 in `ocean/input.nml`, and the ranks, grid and blocks of
CICE5 in `ice/cice_in.nml`. In ACCESS-OM3, the `PELAYOUT_attributes` of `nuopc.runconfig`, the grid and block
size of CICE6 in `ice_in`, and the decomposition of MOM6 in `MOM_input`
([access-profiling v0.3, ACCESS models](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L141-L143),
[and](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L205-L209)).
Each page in [models/](models/) has a table of where its layout is set.

## Load imbalance

Time that some ranks spend waiting because others have more work. It shows as a gap between the maximum time
over the PEs in a region and the mean
([analysing data](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/analysing-data.md?plain=1#L164-L168)),
which access-profiling reports for each region timed by FMS, ESMF, CICE or the UM, with the minimum and, for some
of them, the median and the PEs of the extremes
([metrics.py, v0.3](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/metrics.py#L109-L129),
[log formats](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L9-L18)).
Its documentation shows `(tmax - tavg) / tavg` as an example
([analysing data](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/analysing-data.md?plain=1#L173-L181)).
Here, such a metric is taken from access-profiling, not computed in a notebook (see
[metrics](methodology/metrics.md)).

## Mask table

A list of the subdomains of the ocean's process grid that hold only land, which then get no rank. The ocean
then has the ranks of its process grid, less those the table removes
([access-profiling v0.3, ACCESS models](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L147-L148)).
MOM6 can instead choose its own decomposition and mask, with `AUTO_MASKTABLE`
([same page](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L206-L209)).

## MPMD

Multiple programs, multiple data: several executables started as one parallel job
([ESMF v8.9.1](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Superstructure/AppDriver/doc/AppDriver_desc.tex#L85-L86)).
payu starts the
submodels of a configuration that has several, such as ACCESS-OM2, as one `mpirun` command, with their
programs separated by ` : `
([payu 1.4.0](https://github.com/payu-org/payu/blob/1.4.0/payu/experiment.py#L652-L722)). ACCESS-OM2 has an
executable for each submodel
([release-1deg_jra55_ryf-4.1](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L38-L76)),
while ACCESS-OM3 has one for the whole model
([release-MC_25km_jra_ryf-2.0-beta](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/config.yaml#L33)).

## ndtd and ndte

The sub-steps of CICE's sea-ice dynamics. `ndtd` is the "number of dynamics/advection/ridging/steps per thermo
timestep", 1 by default, and `ndte` the "number of EVP subcycles", 120 by default
([CICE 6.6.3 documentation L239](https://github.com/CICE-Consortium/CICE/blob/CICE6.6.3/doc/source/user_guide/ug_case_settings.rst?plain=1#L239),
[L552](https://github.com/CICE-Consortium/CICE/blob/CICE6.6.3/doc/source/user_guide/ug_case_settings.rst?plain=1#L552)).
CICE5 has the same defaults, with "dynamic time steps per thermodynamic time step" and "subcycles per dynamics
timestep" ([ice_init.F90 L276-L277, `2026.07.000`](https://github.com/ACCESS-NRI/cice5/blob/2026.07.000/source/ice_init.F90#L276-L277)).
So the EVP solver runs `ndte` subcycles in each of `ndtd` dynamics steps for each thermodynamic step. See
[CICE](components/cice.md#performance-settings).

## ntasks, rootpe, nthreads and pestride

The settings of each component in the `PELAYOUT_attributes` of ACCESS-OM3's `nuopc.runconfig`, as
`<component>_ntasks` and so on, for `atm`, `cpl`, `ice`, `ocn`, `rof`, and `wav` where there are waves. The
CMEPS driver gives a component the PETs `rootpe`, `rootpe + pestride`, and so on, `ntasks` of them, and uses
`nthreads` as the most PEs per PET
([CMEPS](https://github.com/ACCESS-NRI/CMEPS/blob/c589f84a3f3da95f52418c7692cbe7fa45d8ac53/cesm/driver/esm.F90#L954-L1001)).
As of `release-MC_25km_jra_ryf-2.0-beta`, every component but the ocean has 275 tasks from 0, and the ocean
2429 from 275, all with one thread and a stride of 1
([nuopc.runconfig](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L29-L55)).

## Parallel efficiency

The [speedup](#speedup) divided by the increase in cores, $E(n) = S(n)\,n_0 / n$, in percent, so that 100% is
ideal. As for the speedup, $n_0$ is the smallest number of cores in the plot
([access-profiling v0.3, scaling studies](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/scaling-studies.md?plain=1#L73-L76),
[scaling.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/scaling.py#L46-L62)).

## PE and PET

A PE, a processing element, runs part of a parallel program. The timers of FMS, ESMF, CICE and the UM give
statistics over the PEs of the time spent in each region. ESMF's profile counts both the persistent execution
threads (PETs) and the PEs that ran a region
([access-profiling v0.3, log formats](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L95-L98)).

## PIO rearranger

PIO, a parallel I/O library, writes through a subset of the processors, its I/O tasks
([PIO 2.7.0](https://github.com/NCAR/ParallelIO/blob/6cde06741bf1a774ff5f8b7095025c71a5be19c4/doc/source/base.txt#L10-L15)).
The rearranger moves the data from the compute tasks to the I/O tasks. The box rearranger (`1`) arranges it
to suit the library that writes it, but communicates with every compute task. The subset rearranger (`2`)
gives each I/O task its own subset of the compute tasks, which communicates less, but leaves more work to
that library
([Decomp.txt](https://github.com/NCAR/ParallelIO/blob/6cde06741bf1a774ff5f8b7095025c71a5be19c4/doc/source/Decomp.txt#L18-L77),
[pio.h](https://github.com/NCAR/ParallelIO/blob/6cde06741bf1a774ff5f8b7095025c71a5be19c4/src/clib/pio.h#L651-L657)).
As of `release-MC_25km_jra_ryf-2.0-beta`, ACCESS-OM3 sets it as `pio_rearranger`, in the `*_modelio` sections of
`nuopc.runconfig`
([nuopc.runconfig](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L309-L367)).
See
[PIO](components/pio.md) and [I/O](optimisation/io.md).

## Rank

The number of an MPI process in its communicator, and by extension the process. In MOM5, each rank holds one
subdomain of the process grid, unless a [mask table](#mask-table) drops it
([access-profiling v0.3, ACCESS models](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L147-L148)).
In CICE, each rank holds one or more [blocks](#block).

## Speedup

How many times faster a run is on more cores, $S(n) = T(n_0) / T(n)$, where $T$ is the time of a region and
$n_0$ the smallest number of cores in the plot. It is relative to the smallest run, not to one core
([access-profiling v0.3, scaling studies](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/scaling-studies.md?plain=1#L73-L74),
[scaling.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/scaling.py#L20-L43)).

## Strong scaling

Strong scaling keeps the problem and adds cores. The scaling studies of access-profiling are strong scaling:
the same application on several numbers of cores
([scaling studies](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/scaling-studies.md?plain=1#L3-L5),
[generate_figures.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/scripts/generate_figures.py#L6-L7)).

## SU

A service unit, NCI's unit of charge. A job is charged in SU per hour of its resources, at the rate of its
queue ([Queue Limits](https://opus.nci.org.au/spaces/Help/pages/90308823/Queue+Limits), as of 2026-12-03).
See [Gadi](platforms/gadi.md#charging). access-profiling does not compute costs in SU as of v0.3; its `main`
branch has since 2026-12-07 ([access-profiling](tools/access-profiling.md#fixed-after-v03)).

## SYPD

Simulated years per day: the years a run simulates in a day of wall time. The mediator of CMEPS computes it from
the wall time of a run and writes it to its log as "# simulated years / cmp-day"
([med_phases_profile_mod.F90 L229-L230](https://github.com/ACCESS-NRI/CMEPS/blob/c589f84a3f3da95f52418c7692cbe7fa45d8ac53/mediator/med_phases_profile_mod.F90#L229-L230)).
access-profiling does not compute it as of v0.3, and its `main` branch has since 2026-12-07, as model years per day
([access-profiling](tools/access-profiling.md#fixed-after-v03)). No page states one unless its source does (see
[metrics](methodology/metrics.md)).
