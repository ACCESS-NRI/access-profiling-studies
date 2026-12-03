---
summary: Where ACCESS models' ranks and threads land on Gadi's nodes (payu's mpirun command, whole nodes, MPI flags, PE layouts, I/O tasks, the UM's mapping).
status: draft
models: [ACCESS-OM2, ACCESS-OM3, ACCESS-rOM3, ACCESS-ESM1.5, ACCESS-ESM1.6, ACCESS-AM3, ACCESS-rAM3]
components: [CMEPS, ESMF, PIO, UM, MOM5, MOM6, CICE5, CICE6]
platforms: [gadi-sapphire-rapids, gadi-cascade-lake]
tags: [process-placement, layout, threading, cost]
---

# Process placement

## Concepts

- Placement is which node, socket, NUMA node and core each rank and thread runs on. Gadi's nodes, their NUMA layout
  and the rule that a core reads its own NUMA node's memory faster are on [Gadi](../platforms/gadi.md#nodes).
- **Whole nodes.** A job over one node pays for whole nodes ([Gadi](../platforms/gadi.md#charging)), so idle cores in
  the last node are paid for. The 25 km ACCESS-OM3 and the ESM1.6 studies reject layouts that waste more than 1% of
  the cores ([25 km cell 5][om3-25]; [ESM1.6 cell 5][esm16]).
- **Memory.** A job pays for the cores whose memory it takes ([Gadi](../platforms/gadi.md#charging)). ACCESS-OM3
  "may need a `mem: 192GB` entry in `config.yaml` if you are using less than a full node"
  ([Overview.md L58](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/Overview.md#L58)).
- **Threads** need cores of their own ([threading](threading.md)).
- **How to tell.** No source here measures the effect of placement on an ACCESS model; a study compares one layout
  placed in different ways (see [study design](../methodology/study-design.md#the-kind-of-study) and
  [Open questions](#open-questions)).

## In ACCESS models

**How payu launches a run.** As of payu 1.4.0, the command is `mpirun`, then the `mpi: flags` of `config.yaml`, then
for each model its `mpiflags`, `-np <ncpus>` and, if `npernode` is set, `-map-by ppr:<npernode>:node`, the models
joined by ` : ` ([experiment.py L622-L722](https://github.com/payu-org/payu/blob/1.4.0/payu/experiment.py#L622-L722)).
Payu checks `platform: nodesize` and `nodemem` against the queue's nodes. Without a top-level `ncpus`, it adds up the
submodels' cores, and it rounds a request over one node up to whole nodes, warning "Job request includes {n} unused
CPUs" ([run_cmd.py L31-L46, L97-L140](https://github.com/payu-org/payu/blob/1.4.0/payu/subcommands/run_cmd.py#L31-L140)).

**MPI flags.**

- `--mca mpi_yield_when_idle true` is set as of `release-MC_25km_jra_ryf-2.0-beta`
  ([config.yaml L60-L62](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/config.yaml#L60-L62))
  and `release-MCW_100km_era_iaf-1.0-beta`
  ([L66-L68](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MCW_100km_era_iaf-1.0-beta/config.yaml#L66-L68)),
  and in ACCESS-ESM1.6 `release-piControl-2.1`
  ([config.yaml L139-L141](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L139-L141)).
  Of the changes that move ESM1.5 to `normalsr`, a forum post (2025-11-19) calls it "an MPI parameter that seems to
  boost performance" ([5565/6](https://forum.access-hive.org.au/t/5565/6)); the ESM1.5 releases, up to
  `release-preindustrial+concentrations-2.0` and `release-historical+concentrations-2.0`, run on `normal` without it.
- The ACCESS-OM2 `-4.1` releases pass `--mca io ompio --mca io_ompio_num_aggregators 1`
  ([config.yaml L91-L93](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/config.yaml#L91-L93);
  [I/O](io.md)).
- None of these payu configurations sets a binding or mapping flag such as `--bind-to` or `--map-by`, or the
  `npernode` that would make payu map ranks.
- The MPI library is part of the build: OpenMPI 4.1.7 in ACCESS-OM3 `2026.05.002` and `2026.11.000` and ACCESS-AM3
  `2026.08.002`, 5.0.8 in ACCESS-OM2 `2026.08.001` and ACCESS-ESM1.6 `2026.04.002`
  ([OM3](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.11.000/spack.yaml#L84-L86) and
  [`2026.05.002`](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.002/spack.yaml#L77-L79),
  [AM3](https://github.com/ACCESS-NRI/ACCESS-AM3/blob/2026.08.002/spack.yaml#L54-L56),
  [OM2](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.001/spack.yaml#L44-L46),
  [ESM1.6](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L60-L62) `spack.yaml`).
  For ACCESS-OM3 at 8 km, the minutes of 9 September 2026 report that OpenMPI 5.0.8 "showed a significant performance
  boost", with a figure but no versions ([5906/19](https://forum.access-hive.org.au/t/5906/19)). ACCESS-OM3 pull
  request 264, a pre-release of which the 8 km development configuration loads ([compiler flags](compiler-flags.md)),
  builds with 5.0.8
  ([spack.yaml L86-L88 at 681c38e](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/681c38e221f0540c1addf2d4824787123edba3c9/spack.yaml#L86-L88)).

**ACCESS-OM3 and ACCESS-rOM3.** `PELAYOUT_attributes` places each component on the job's ranks: from `_rootpe`, every
`_pestride`-th rank ([glossary](../glossary.md#ntasks-rootpe-nthreads-and-pestride)). As of
`release-MC_25km_jra_ryf-2.0-beta`, every stride is 1: the shared components take ranks 0 to 274, and the ocean the
2429 ranks after them
([nuopc.runconfig L29-L55](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L29-L55)).
The shared range does not end on a node boundary: the 274 shared ranks of the 25 km development configuration are
"on 2 full nodes + part of a third", and the 1749 of the 8 km "on 16 full nodes + part of a 17th"
([1f85a1e](https://github.com/ACCESS-NRI/access-om3-configs/commit/1f85a1ed2b893593e77d77efe3ac3e60d4afcc97);
[27f2bbb](https://github.com/ACCESS-NRI/access-om3-configs/commit/27f2bbb9ef79587e273f0235aae507aacabb6c90)).
With `pio_stride = 104`, the mediator and CICE6 have "one IO task per full node", and "the partly-used last node gets
no IO task" ([1f85a1e](https://github.com/ACCESS-NRI/access-om3-configs/commit/1f85a1ed2b893593e77d77efe3ac3e60d4afcc97);
[61b4fdd](https://github.com/ACCESS-NRI/access-om3-configs/commit/61b4fdd8ff25b40698c6c848122c844c0b828816); [I/O](io.md)).
The 25 km release asks for `mem: 13000GB`, 500 GB for each of its 26 nodes, the most `normalsr` allows
([config.yaml L25-L28](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/config.yaml#L25-L28);
[Gadi](../platforms/gadi.md#queues)).

**ACCESS-OM2, ACCESS-ESM1.5 and ACCESS-ESM1.6** run one program per submodel in one `mpirun` ([MPMD](../glossary.md#mpmd)).
ACCESS-OM2 and ACCESS-ESM1.6 set `platform: nodesize` for their queue: 48 for the ACCESS-OM2 `-4.1` releases on `normal`
([ACCESS-OM2](../models/access-om2.md#where-the-layout-is-set)), and 104 with `nodemem: 512` for
`release-piControl-2.1` on `normalsr`
([config.yaml L20-L26](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L20-L26)).
Its submodels ask for 256, 240 and 12 cores ([coupled load balance](coupled-load-balance.md)), and the study of
`release-piControl-2.0` notes that "The released configuration for ESM1.6 uses 5 nodes on the normalsr queue"
([cell 13][esm16]).

**ACCESS-AM3 and ACCESS-rAM3.** As of `release-n512e-1.0` (UM v13.8), "the launcher is invoked with
`--map-by node:PE=2`, so every rank in the job - IO server included - is allocated 2 cores and runs 2 OpenMP
threads", and the I/O server ranks "are interleaved among the atmosphere ranks by the UM rather than being placed on
nodes of their own" ([cell 16][n512e]). The suites are on Cascade Lake nodes, 48 cores each, in the AM3 and rAM3
studies ([n96e cell 15][n96e]; [rAM3 cell 14][ram3]).

## Open questions

- Does binding ranks to cores or NUMA nodes change the time of ACCESS-OM3 or ACCESS-ESM1.6 on `normalsr`? No release
  sets a binding.
- What does `mpi_yield_when_idle` save, and for which models, with versions?
- Does OpenMPI 5.0.8 speed up the 25 km ACCESS-OM3 as reported at 8 km?
- Does it matter that the shared and ocean ranks of ACCESS-OM3 share a node, or how the I/O tasks spread over nodes?
- Would the n512e I/O server ranks run better on nodes of their own than interleaved?

[om3-25]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MC_25km_jra_ryf.ipynb
[esm16]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-ESM1.6/piControl-2.0.ipynb
[n96e]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n96e-3.0/nci_access_am3.ipynb
[n512e]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n512e-1.0/nci_access_am3.ipynb
[ram3]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-rAM3/u-by395/nci_access_ram3.ipynb
