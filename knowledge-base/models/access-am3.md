---
summary: ACCESS-AM3, the UM (v13.8 in its 2026 releases) with JULES and CABLE as a Rose/Cylc suite; its layout is a UM process grid, OpenMP threads and an I/O server.
models: [ACCESS-AM3]
components: [UM, JULES, CABLE]
obtained_with:
  - configuration: ACCESS-NRI/access-am3-configs@release-n96e-3.0
    model_version: UM v13.8, JULES vn7.8
    note: >-
      access-am3-configs is private, so the suite was not read. UM v13.8 is stated by the scaling notebook (cell 15),
      and both versions by the beta release notes for n96e-3.0 (forum 5446/5). The suite's settings on this page come
      from access-profiling v0.3 and the scaling notebooks.
  - configuration: ACCESS-NRI/access-am3-configs@release-n512e-1.0
    model_version: UM v13.8
    note: >-
      access-am3-configs is private, so the suite was not read. The scaling notebook states UM v13.8 (cell 16) and no
      JULES version; the release notes name the release n512e-aeroclim-1.0, not release-n512e-1.0.
---

# ACCESS-AM3

"The ACCESS-AM model is an atmosphere-land climate model for the biogeophysics and biogeochemistry. ACCESS-AM3 forms
part of the ACCESS-ESM3 Earth system model"
([ACCESS-AM3 README L6](https://github.com/ACCESS-NRI/ACCESS-AM3/blob/2026.08.002/README.md?plain=1#L6)). Its configurations
are Rose suites run by Cylc, in a repository to which "access ... is restricted"
([access-profiling cylc-rose-suites.md L3](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L3),
[L43-L53](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L43-L53)).
Their documentation moved to access-am3-configs.access-hive.org.au on 2026-07-15
([5446/4](https://forum.access-hive.org.au/t/5446/4)). The suites could not be read for this page: what it says about
them comes from access-profiling, the release notes and the scaling notebooks, each cited.

## Components and coupling

- The beta release "n96e-3.0 and n512e-aeroclim-1.0" (2026-08-28) lists "Coupling of CABLE biogeophysics", an "Update
  to UM v13.8 and JULES vn7.8 for compatibility with ACCESS-CM3 and ACCESS-rAM3", and "Source CABLE as a library from
  the CABLE repository" ([5446/5](https://forum.access-hive.org.au/t/5446/5)).
- The deployment `2026.08.002` builds the [UM](../components/um.md) `@13.8` (`model="vn13p8-am"`) with
  `jules_ref="2026.08.002"`, `um_ref="2026.08.001"`, `ukca_ref="AM3-2026.08.000"` and `+cable`, and CABLE
  `@git.2026.07.000` with `library=access3`
  ([spack.yaml L20-L33](https://github.com/ACCESS-NRI/ACCESS-AM3/blob/2026.08.002/spack.yaml#L20-L33)). `2026.08.001`
  is the first tag to require UM `@13.8`
  ([spack.yaml L20-L28](https://github.com/ACCESS-NRI/ACCESS-AM3/blob/2026.08.001/spack.yaml#L20-L28)); the tags
  before it require `@13.1`, as `2026.08.000` does
  ([spack.yaml L14-L17](https://github.com/ACCESS-NRI/ACCESS-AM3/blob/2026.08.000/spack.yaml#L14-L17)).
- The model is one UM, "a single global atmosphere model", on the N96 grid of 192 × 144 with 85 vertical levels
  ([n96e notebook, cell 15][n96e]) or the N512 grid of 1024 × 768 ([n512e notebook, cell 16][n512e];
  [access-profiling docs L259](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L259)).

## How it runs

"ACCESS-AM3 runs one UM, whose process grid it states as two variables, with an I/O server and OpenMP threads
besides" ([um_suites.py L4-L11](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L4-L11)).
The UM is the suite's `atmos_main` task ([n96e notebook, cell 15][n96e]). Its job asks PBS for
`(MAIN_ATM_PROCX * MAIN_ATM_PROCY + MAIN_IOS_NPROC) * MAIN_OMPTHR_ATM` cores, through the `pbs_cpus` macro of
`site/nci_gadi.rc` ([n512e notebook, cell 16][n512e];
[um_suites.py L80-L86](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L80-L86)).

- As of `release-n96e-3.0`, production runs 24 × 24 processes, 576 cores, on the 48-core Cascade Lake nodes of the
  `normal` queue; OpenMP and the I/O server are not used ([n96e notebook, cell 15][n96e]; [Gadi](../platforms/gadi.md)).
- As of `release-n512e-1.0`, production runs 36 × 36 processes with 2 OpenMP threads each and 48 I/O server ranks,
  `(36*36 + 48) * 2 = 2688` cores on 56 Cascade Lake nodes. The I/O server ranks are threaded like the atmosphere's
  ("the launcher is invoked with `--map-by node:PE=2`"), and "are interleaved among the atmosphere ranks by the UM
  rather than being placed on nodes of their own" ([n512e notebook, cells 14 and 16][n512e]).

See [threading](../optimisation/threading.md) and [I/O](../optimisation/io.md).

## Configurations and versions

- The configurations are a git repository, ACCESS-NRI/access-am3-configs, "whose releases are tags"; access-profiling
  v0.3 uses the tags `release-n96e-3.0` and `release-n512e-1.0`
  ([um_suites.py L88-L109](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L88-L109)).
  The deployment repository lists `dev-n96e` under the `configs` of `ACCESS-NRI/access-am3-configs`, with the
  workflow manager `rose-cylc`
  ([auto-configs-pr.json L5-L15](https://github.com/ACCESS-NRI/ACCESS-AM3/blob/2026.08.002/config/auto-configs-pr.json#L5-L15)).
- **How versions are written**: a configuration is `ACCESS-NRI/access-am3-configs@<tag>`, and `model_version` is the
  UM version, with JULES's where a source states it for that release: the notebooks state the UM's, and the release
  notes both for n96e-3.0 ([5446/5](https://forum.access-hive.org.au/t/5446/5)). Deployments are `access-am3/<version>`
  modules in `/g/data/vk83/modules`
  ([README L40-L45](https://github.com/ACCESS-NRI/ACCESS-AM3/blob/2026.08.002/README.md?plain=1#L40-L45)); which one a
  release loads is in its suite, which could not be read.
- The scaling studies change the suite by replacing text: the project variables, `MAIN_ATM_PROCX`, `MAIN_ATM_PROCY`,
  `MAIN_CLOCK`, `EXPT_RUNLEN` (and `EXPT_RESUB` at n512e) and `NETCDF_PP` in `rose-suite.conf`, `per_cpu` of the
  `pbs_mem` macro in `site/nci_gadi.rc`, and `ltimer` in `app/um/rose-app.conf`
  ([n96e notebook, cell 9][n96e]; [n512e notebook, cell 9][n512e]).
- The release notes give the "Default performance of n96e: 4 model year / day (wall time), 15.6kSU / year", for
  UM v13.8 and JULES vn7.8, without the cores or the queue ([5446/5](https://forum.access-hive.org.au/t/5446/5)).

## Where the layout is set

As of `release-n96e-3.0` and `release-n512e-1.0`, as access-profiling v0.3 and the scaling notebooks describe them;
not checked against the suites, which could not be read:

| Component | File | Keys |
|---|---|---|
| UM process grid | `rose-suite.conf`, `[jinja2:suite.rc]` | `MAIN_ATM_PROCX`, `MAIN_ATM_PROCY` ([docs L261](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L261); [cylc-rose-suites.md L169-L177](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L169-L177)): 24 × 24 at n96e-3.0, 36 × 36 at n512e-1.0 ([n96e][n96e] and [n512e][n512e] notebooks, cell 9) |
| UM threads and I/O server | `rose-suite.conf`, `[jinja2:suite.rc]` | `MAIN_OMPTHR_ATM`, `MAIN_IOS_NPROC` ([docs L262](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L262); [rose_configuration.py L4-L8](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/rose_configuration.py#L4-L8)): 2 and 48 at n512e-1.0 ([n512e notebook, cell 14][n512e]); unused at n96e-3.0 ([n96e notebook, cell 15][n96e]) |
| Cores and memory of the UM's job | `site/nci_gadi.rc` | the macros `pbs_cpus`, `cpus(x, y, i, nt) = (x*y + i)*nt` ([um_suites.py L83-L85](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L83-L85)), and `pbs_mem(x,y,i=0,nt=1,per_cpu=2)`, the text the notebooks replace ([n96e][n96e] and [n512e][n512e] notebooks, cell 9) |
| Walltime of the UM's job | `rose-suite.conf`, `[jinja2:suite.rc]` | `MAIN_CLOCK` ([docs L263](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L263); [rose_configuration.py L366-L367](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/rose_configuration.py#L366-L367)); the notebooks replace `'PT1H10M'` at n96e-3.0 and `'PT3H30M'` at n512e-1.0 ([n96e][n96e] and [n512e][n512e] notebooks, cell 9) |
| UM grid | `app/um/rose-app.conf`, `[namelist:nlsizes]`; `app/um/opt/rose-app-<EXPT_HORIZ_ATM>.conf` at n512e-1.0 | `global_row_length`, `global_rows` ([cylc-rose-suites.md L64-L73](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L64-L73); [um_suites.py L115-L121](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L115-L121)) |

In the ACCESS-AM3 suites, `rose-suite.conf` is a symbolic link
([cylc-rose-suites.md L247-L249](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L247-L249)).
See [domain decomposition](../optimisation/domain-decomposition.md) and [UM](../components/um.md).

## Profiling

- [access-profiling](../tools/access-profiling.md) v0.3 has the presets `AM3_N96E` and `AM3_N512E`, run by
  `CylcRoseManager`, with the two release tags as controls. Layouts give the UM an even number of processes along x
  and subdomains at most four times longer than wide; "The ranks of the I/O server are never part of a layout, so
  every copy keeps those of the control"
  ([docs L252-L265](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L252-L265);
  [cylc-rose-suites.md L136-L183](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L136-L183)).
- The manager works with Cylc 7 suites run with `rose suite-run`, never fetches the control, and runs each suite
  once ([L10-L41](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L10-L41)).
  It reads the suite log, the run time of every task from `cylc-suite.db`, and the UM's timers and total walltime
  from each task's `job.out`, and counts the CPUs the job asked PBS for, idle cores included
  ([L368-L389](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L368-L389)).
  The UM writes its timers with `ltimer` on
  ([um_suites.py L214-L215](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L214-L215)).
- The scaling studies time the `atmos_main` task, with UM v13.8 on Cascade Lake:
  [n96e-3.0](../studies/access-model-scaling/ACCESS-AM3/release-n96e-3.0/nci_access_am3.md), from 24 to 1152 cores,
  and [n512e-1.0](../studies/access-model-scaling/ACCESS-AM3/release-n512e-1.0/nci_access_am3.md), from 576 to 4704.

## Findings

See [ACCESS-AM3 findings](../INDEX.md#findings-access-am3).

## Open questions

- The suites could not be read: the files and keys above, the module each release loads, and the commits the tags
  name are not verified.
- Is `release-n512e-1.0` the "n512e-aeroclim-1.0" of the release notes? Its JULES version depends on it.
- The release notes announce an "Upgrade to compatibility mode for cylc8"
  ([5446/5](https://forum.access-hive.org.au/t/5446/5)), while access-profiling v0.3 works with Cylc 7 suites run
  with `rose suite-run`, and the scaling notebooks load `cylc7`. Whether the releases can still be profiled this
  way under Cylc 8 is not documented.
- No study measures the effect of `MAIN_OMPTHR_ATM` or `MAIN_IOS_NPROC` on their own.

[n96e]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n96e-3.0/nci_access_am3.ipynb
[n512e]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n512e-1.0/nci_access_am3.ipynb
