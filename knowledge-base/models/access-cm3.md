---
summary: ACCESS-CM3, the UM coupled to MOM6 and CICE6 through NUOPC as a Cylc suite; unreleased, its configurations private. A stub, from access-profiling and the docs.
models: [ACCESS-CM3]
components: [UM, CABLE, MOM6, CICE6, ESMF]
obtained_with:
  - configuration: ACCESS-NRI/access-cm3-configs@cm3-run-27-07-2026-PI-control
    model_version: UM ACCESS-NRI/UM@5491e5542e3f2f3fe828e0fbd3aa308c2baa8ea1, ACCESS-NRI/ACCESS-OM3@e1fc2a885bfd0740b9ae2b7a5e41482077397023
    note: >-
      The pre-industrial control of the experiments table of access-cm3-config-docs (Experiments.md L35 at 426f1ba),
      which gives the UM and ACCESS-OM3 commits of its build. access-cm3-configs is private, so whether the ref is a
      tag or a branch is not known, and the suite was not read. The suite variables on this page are those
      access-profiling v0.3 describes for the branch cm3_O25km, whose commit and versions it does not state.
---

# ACCESS-CM3

ACCESS-CM3 "incorporates major updates to its component systems, including the MOM6 ocean model, CICE sea-ice model,
UM atmospheric model, and CABLE land surface model, all integrated through the NUOPC coupling framework"
([6833/1](https://forum.access-hive.org.au/t/6833/1)). It has no release yet
([um_suites.py L219-L225](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L219-L225)).
Its configurations are branches of access-cm3-configs, which "is currently private"
([access-cm3-config-docs index.md L17](https://github.com/ACCESS-NRI/access-cm3-config-docs/blob/426f1baf96dc3d4e001ba24833d2bb7654e609cb/documentation/docs/pages/index.md?plain=1#L17)).
This page is a stub: the suites could not be read, and most of what a model page holds is under
[Open questions](#open-questions).

## Components and coupling

- "ACCESS-CM3 runs the UM beside an ocean and a sea ice it couples through NUOPC, each given its ranks by a variable"
  ([um_suites.py L4-L11](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L4-L11)).
  See [UM](../components/um.md), [MOM6](../components/mom6.md) and [CICE](../components/cice.md).
- As of `cm3-run-27-07-2026-PI-control`, the ocean and sea ice are built from ACCESS-OM3 commit `e1fc2a8`
  ([Experiments.md L35](https://github.com/ACCESS-NRI/access-cm3-config-docs/blob/426f1baf96dc3d4e001ba24833d2bb7654e609cb/documentation/docs/pages/Experiments.md?plain=1#L35)),
  on the branch `access-cm3-2026.07.000`, whose `spack.yaml` requires `access3` with `configurations=MOM6-CICE6`,
  `access-mom6@2025.07.000` and ESMF 8.7.0, compiled with `-march=skylake-avx512`
  ([spack.yaml L14-L60](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/e1fc2a885bfd0740b9ae2b7a5e41482077397023/spack.yaml#L14-L60)).

## How it runs

As access-profiling v0.3 describes the branch `cm3_O25km`: its `suite.rc` "asks PBS for `ATM_NPROCX * ATM_NPROCY +
OCN_NPROC + ICE_NPROC + FLUME_IOS_NPROC` cores, with one thread per rank, so the UM's process grid, the ocean's ranks
and the sea ice's ranks are its three components", and the UM's timers are read from the `atmos` task's `job.out`
([um_suites.py L196-L217](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L196-L217)).

## Configurations and versions

- Each configuration is a branch of access-cm3-configs
  ([index.md L26](https://github.com/ACCESS-NRI/access-cm3-config-docs/blob/426f1baf96dc3d4e001ba24833d2bb7654e609cb/documentation/docs/pages/index.md?plain=1#L26)).
  access-profiling v0.3 takes the "standard branch" `cm3_O25km` as its control, and notes that "The older
  `cm3_O100km` branch states the ocean's cores as `OCN_NPROCX` and `OCN_NPROCY` instead"
  ([um_suites.py L209-L225](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L209-L225)).
- **How versions are written**: there is no release yet
  ([um_suites.py L219-L225](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L219-L225)).
  The experiments table gives the base configuration of four of its five key runs and the commits of their UM and
  ACCESS-OM3 builds
  ([Experiments.md L29-L35](https://github.com/ACCESS-NRI/access-cm3-config-docs/blob/426f1baf96dc3d4e001ba24833d2bb7654e609cb/documentation/docs/pages/Experiments.md?plain=1#L29-L35)),
  and this page writes those.

## Where the layout is set

As access-profiling v0.3 describes the branch `cm3_O25km`; not checked against the suite:

| Component | File | Keys |
|---|---|---|
| UM process grid and I/O server | `rose-suite.conf`, `[jinja2:suite.rc]` | `ATM_NPROCX`, `ATM_NPROCY`; `FLUME_IOS_NPROC` ([docs L261-L262](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L261-L262); [rose_configuration.py L4-L8](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/rose_configuration.py#L4-L8)) |
| MOM6 ranks | `rose-suite.conf`, `[jinja2:suite.rc]` | `OCN_NPROC`; `OCN_NPROCX`, `OCN_NPROCY` on `cm3_O100km` ([um_suites.py L203](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L203), [L215-L216](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L215-L216)) |
| CICE6 ranks | `rose-suite.conf`, `[jinja2:suite.rc]` | `ICE_NPROC` ([um_suites.py L204](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L204)) |

## Profiling

[access-profiling](../tools/access-profiling.md) v0.3 has the preset `CM3_O25KM`, run by `CylcRoseManager`. Its
layouts are read but not searched for, "since its preset does not state the grid of its UM", and the logs of the
ocean and the sea ice are not read
([docs L252-L272](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L252-L272);
[cylc-rose-suites.md L179-L183](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L179-L183)).
No study of ACCESS-CM3 is in the knowledge base.

## Findings

See [ACCESS-CM3 findings](../INDEX.md#findings-access-cm3).

## Open questions

- The suites could not be read: their files, keys, core counts, queue, coupling and run sequence are not documented
  here, nor whether the UM, MOM6 and CICE6 share one executable.
- The UM version of the builds above is not stated. The CM3 technical meeting of 5 November 2025 recorded "an update
  of both AM3 and CM3 to the same version" as rAM3's UM vn13.5, "not fully tested yet"
  ([5429/2](https://forum.access-hive.org.au/t/5429/2)).
- Whether `cm3-run-27-07-2026-PI-control` is a tag or a branch, and which commit of `cm3_O25km` access-profiling
  v0.3 describes, are not known.
- How the cores divide between the UM, MOM6 and CICE6 for good throughput is not measured.
