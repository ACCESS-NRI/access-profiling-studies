---
summary: ACCESS-rAM3, the UM's Regional Nesting Suite run by Rose/Cylc; as of u-by395 (UM 13.5) its two nests run as jobs of their own, each with its own process grid.
models: [ACCESS-rAM3]
components: [UM, JULES]
obtained_with:
  - configuration: u-dg768/access_rel_1@318332
    model_version: UM v13.0
    note: >-
      Release 1.0 (forum 4308/5), the one release whose nesting suite has a revision in a source read. Release 2.0
      is the suite u-by395/nci_access_ram3 with UM 13.5 (forum 4308/8), which the ACCESS-Hive docs at 2bbd761 check
      out, giving its land as JULES 7.5; release 2.1 names no suite (forum 4308/9). No source read states the revision of
      u-by395/nci_access_ram3, so it cannot be listed here: the paragraphs about it say "As of
      u-by395/nci_access_ram3". The suites are on MOSRS and could not be read.
---

# ACCESS-rAM3

"The ACCESS Regional Atmosphere Model (ACCESS-rAM) is an implementation of the UK Met Office (UKMO) regional nesting
suite, comprising atmosphere and land components"
([ACCESS-rAM3 README L5](https://github.com/ACCESS-NRI/ACCESS-rAM3/blob/2025.08.000/README.md?plain=1#L5)). It "supports
creating regional atmosphere/land configurations in an Australian context"
([4308/8](https://forum.access-hive.org.au/t/4308/8)). Its releases are announced in forum topic 4308
([ACCESS-rAM3 README L16](https://github.com/ACCESS-NRI/ACCESS-rAM3/blob/2025.08.000/README.md?plain=1#L16)), and its
suites are on the Met Office's MOSRS
([run_access-ram3.md L42](https://github.com/ACCESS-Hive/access-hive.github.io/blob/2bbd76124253956c880e2f7e3c300ed911bc6b74/docs/models/run_a_model/run_access-ram3.md?plain=1#L42)).
With MOSRS's Subversion server reaching end of life, the configuration is moving to GitHub, where it "will also be
private by necessity" ([7019/1](https://forum.access-hive.org.au/t/7019/1)); release 2.1 says "the configurations have
been transferred to Github", with the MOSRS and GitHub branches kept in sync during the transition
([4308/9](https://forum.access-hive.org.au/t/4308/9)).

## Components and coupling

- As of `u-by395/nci_access_ram3`, the atmosphere is the [UM](../components/um.md) 13.5, in the GAL9 science
  configuration with 70 levels for nests coarser than 4 km and RAL3.3 with 90 levels for nests of 4 km or finer, and
  the land is JULES 7.5
  ([ACCESS-Hive docs, access-ram.md L54-L63](https://github.com/ACCESS-Hive/access-hive.github.io/blob/2bbd76124253956c880e2f7e3c300ed911bc6b74/docs/models/access_models/access-ram.md?plain=1#L54-L63)).
  Release 2.0 "Updated UM atmosphere model to version 13.5" and has a "Two-level nest, inner nest 2km resolution"
  ([4308/8](https://forum.access-hive.org.au/t/4308/8)).
- Release 1.0 "Uses RAL3.2 and UM v13.0 (not the latest versions)"
  ([4308/5](https://forum.access-hive.org.au/t/4308/5)).
- The deployment `access-ram3/2025.08.000` builds the UM `@13.5` with `model="vn13p5-rns"`, `~DR_HOOK` and `+eccodes`
  ([spack.yaml L10-L15, L60-L62](https://github.com/ACCESS-NRI/ACCESS-rAM3/blob/2025.08.000/spack.yaml#L10-L62));
  `2024.08.0` builds the UM `@13.0`
  ([spack.yaml L10-L12](https://github.com/ACCESS-NRI/ACCESS-rAM3/blob/2024.08.0/spack.yaml#L10-L12)).
- As of `u-by395/nci_access_ram3`, the nests are not components of one executable: each is a job of its own (see
  below), and the suite runs them "alongside tasks that negotiate the interaction between the nests"
  ([notebook, cell 14][nb]).

## How it runs

As of `u-by395/nci_access_ram3`, a run uses three suites: the Regional Ancillary Suite (`u-bu503/nci_access_ram3`,
once per nest configuration), the optional OSTIA ancillary suite (`u-dk517`), then the Regional Nesting Suite
(`u-by395/nci_access_ram3`), each run with `rose suite-run` ([4308/8](https://forum.access-hive.org.au/t/4308/8);
[run_access-ram3.md L102-L133](https://github.com/ACCESS-Hive/access-hive.github.io/blob/2bbd76124253956c880e2f7e3c300ed911bc6b74/docs/models/run_a_model/run_access-ram3.md?plain=1#L102-L133)).

As of `u-by395/nci_access_ram3`, "ACCESS-rAM3 runs two nests of the UM as jobs of their own, each stating its process
grid as one comma-separated pair". Each nest "runs one thread per rank with no I/O server", and "The nests run as
tasks of their own, each a job of its own, so they share the cores rather than divide them: the suite occupies as many
as the larger nest"
([um_suites.py L4-L11](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L4-L11),
[L185-L193](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L185-L193)).
Its tutorial configuration gives each nest 18 × 16 processes, "288 cores (6 nodes)" of the `normal` queue's Cascade
Lake nodes ([notebook, cells 8 and 14][nb]; [Gadi](../platforms/gadi.md)).

The release notes give a "Default performance: 1 model day / hour (wall time), 750SU / model day" for
`u-by395/nci_access_ram3` in release 2.0 ([4308/8](https://forum.access-hive.org.au/t/4308/8)), and the same for
`u-dg768/access_rel_1@318332` in release 1.0 ([4308/5](https://forum.access-hive.org.au/t/4308/5)), without the
cores or the queue.

## Configurations and versions

- A suite is a MOSRS suite id and branch, checked out with `rosie checkout` after `mosrs-auth`
  ([cylc-rose-suites.md L55-L62](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L55-L62)).
  Release 1.0 names the revisions `u-dg768/access_rel_1@318332` and `u-dg767/access_rel_1@318331`
  ([4308/5](https://forum.access-hive.org.au/t/4308/5)). Release 2.0 names `u-by395/nci_access_ram3` with
  no revision ([4308/8](https://forum.access-hive.org.au/t/4308/8)), release 2.1 names no suite
  ([4308/9](https://forum.access-hive.org.au/t/4308/9)), and the ACCESS-Hive docs check out that branch without a
  revision
  ([run_access-ram3.md L1-L11, L115-L118](https://github.com/ACCESS-Hive/access-hive.github.io/blob/2bbd76124253956c880e2f7e3c300ed911bc6b74/docs/models/run_a_model/run_access-ram3.md?plain=1#L1-L118)).
- **How versions are written**: a configuration is `<suite>/<branch>@<revision>`, and `model_version` the UM
  version, with JULES's where a source states it. Deployments are `access-ram3/<version>` modules in
  `/g/data/vk83/modules`
  ([README L54-L59](https://github.com/ACCESS-NRI/ACCESS-rAM3/blob/2025.08.000/README.md?plain=1#L54-L59)); which one a suite
  uses is in the suite. The scaling study states no revision (see its page).
- Release 2.1 changed `global_sum_method` from 3 to 2, which "stops the model from relying on MPI sum reduce, which is
  not guaranteed to be bitwise reproducible", with no scientific change
  ([4308/9](https://forum.access-hive.org.au/t/4308/9)). See [bit-for-bit](../glossary.md#bit-for-bit).

## Where the layout is set

As of `u-by395/nci_access_ram3` (revision not stated), as access-profiling v0.3 and the scaling notebook describe it;
not checked against the suite, which could not be read:

| Component | File | Keys |
|---|---|---|
| First nest, `UM rs01` | `rose-suite.conf`, `[jinja2:suite.rc]` | `rg01_rs01_m01_nproc`, written `x,y` ([docs L261](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L261); [rose_configuration.py L4-L8](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/rose_configuration.py#L4-L8)); the notebook replaces `rg01_rs01_m01_nproc=18,16` ([cell 8][nb]) |
| Second nest, `UM rs02` | `rose-suite.conf`, `[jinja2:suite.rc]` | `rg01_rs02_m01_nproc`, written `x,y`; the notebook replaces `rg01_rs02_m01_nproc=18,16` ([cell 8][nb]) |
| Walltime of the jobs | `site/nci-gadi/suite-adds.rc` | `-l walltime = 3600`, not a variable ([cylc-rose-suites.md L257-L274](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L257-L274); [cell 8][nb]) |

access-profiling gives each nest a grid of 450 × 450
([um_suites.py L168-L185](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L168-L185)),
as the notebook does ([cell 14][nb]). See [domain decomposition](../optimisation/domain-decomposition.md).

## Profiling

- [access-profiling](../tools/access-profiling.md) v0.3 has the preset `RAM3`, run by `CylcRoseManager`, with no
  preset control: a study passes the suite it checked out, such as `~/roses/u-by395`. Each nest is a component, `UM
  rs01` and `UM rs02`, with the UM's layout rules, and "A nest that an allocation strategy does not name takes all of
  them [the cores], so the search needs no strategy at all"
  ([docs L252-L272](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L252-L272);
  [cylc-rose-suites.md L132-L134](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L132-L134),
  [L179-L183](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L179-L183)).
- The walltime is not a variable, so a study plans its layouts with `plan_experiments` and replaces the walltime's
  text among its control options
  ([L257-L281](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L257-L281)).
  A run counts the CPUs of the larger nest
  ([L384-L387](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L384-L387)).
- The scaling study of `u-by395/nci_access_ram3` with UM v13.5 times each nest from 24 to 576 cores per nest on
  Cascade Lake: [u-by395](../studies/access-model-scaling/ACCESS-rAM3/u-by395/nci_access_ram3.md).

## Findings

See [ACCESS-rAM3 findings](../INDEX.md#findings-access-ram3).

## Open questions

- The revision of `u-by395/nci_access_ram3` in release 2.0, the suite and revision of release 2.1, and the GitHub
  repository and tags the configurations moved to, are not stated in any source read.
- The suite could not be read: the files and keys above, and the module the suite loads, are not verified.
- The scaling notebook gives the first nest 0.11° ([cell 14][nb]); the ACCESS-Hive docs give the default outer nest
  0.1° for ERA5-Land initial conditions
  ([access-ram.md L47-L52](https://github.com/ACCESS-Hive/access-hive.github.io/blob/2bbd76124253956c880e2f7e3c300ed911bc6b74/docs/models/access_models/access-ram.md?plain=1#L47-L52)).
  Whether the tutorial configuration differs from the default is not stated.
- What limits the processes in the latitude direction, and so the scaling study to 12 nodes, is not stated.

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-rAM3/u-by395/nci_access_ram3.ipynb
