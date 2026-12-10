---
summary: OpenMP threads in ACCESS models, where threads per rank are set, what the build must enable, and which configurations use them (of those checked, AM3 n512e).
models: [ACCESS-OM2, ACCESS-OM3, ACCESS-rOM3, ACCESS-ESM1.5, ACCESS-ESM1.6, ACCESS-AM3, ACCESS-rAM3]
components: [MOM6, CICE6, WW3, UM, FMS, CMEPS, ESMF]
tags: [threading, process-placement, layout]
---

# Threading

## Concepts

- With OpenMP, each [rank](../glossary.md#rank) runs several threads, one core each. A layout
  then sets ranks and threads per rank, and a job needs ranks × threads cores: "make sure the PBS number of CPUs is (MPI
  ranks) * (OMP threads)" ([4580/2](https://forum.access-hive.org.au/t/4580/2)).
- Three things must agree. The code must be **built** with OpenMP; the threads must be **set** when it runs; and each
  rank must be **given** as many cores as it has threads, as `--map-by node:PE=2` does for AM3 below
  ([process placement](process-placement.md)).
- MOM6 can split each rank's domain into blocks for its threads, `NIBLOCK` × `NJBLOCK`, "(for openmp)"
  ([MOM_parameter_doc.layout L55-L58](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/docs/MOM_parameter_doc.layout#L55-L58)).
- **When it may help.** For ACCESS-OM3 at 8 km, where "the limitation may be load balance between MOM6 and CICE6", the
  minutes of 9 September 2026 note that "A long-term improvement could exploit OpenMP threading in CICE6"
  ([5906/19](https://forum.access-hive.org.au/t/5906/19)). A reviewer reports, though, that OpenMP "is buggy for
  MOM6 (crashes) and not performant for CICE6" (reviewer of this knowledge base, 2026-12-07,
  [comment](https://github.com/ACCESS-NRI/access-profiling-studies/pull/2#discussion_r4820265137)). With the UM, the I/O server needs threads (see below).
- **Answers.** CICE's tests check that one or several threads give the same answers on its test cases
  ([reproducibility](../methodology/reproducibility.md#which-changes-keep-the-answers)); no such check was found for
  the ACCESS configurations.
- [access-config-utils](../tools/access-config-utils.md) can search layouts with threads, through a `thread_range` of
  each allocation, one thread per rank by default.

## In ACCESS models

**ACCESS-OM3 and ACCESS-rOM3.** `<comp>_nthreads` in `PELAYOUT_attributes` sets each component's threads, which the
driver passes to ESMF ([CMEPS](../components/cmeps.md#decomposition)). The releases checked run one thread per rank:
as of `release-MC_25km_jra_ryf-2.0-beta`, `atm_`, `cpl_`, `ice_`, `ocn_` and `rof_nthreads = 1`
([nuopc.runconfig L29-L55](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L29-L55)),
and `wav_nthreads = 1` as of `release-MCW_100km_era_iaf-1.0-beta`
([ACCESS-OM3](../models/access-om3.md#where-the-layout-is-set)). The builds do not enable OpenMP either. In
access-spack-packages 2026.11.005, which ACCESS-OM3 `2026.11.000` uses
([spack.yaml L112-L114](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.11.000/spack.yaml#L112-L114)), the `openmp`
variant is off by default for MOM6, CICE6 and WW3
([access_mom6 L44](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.11.005/spack_repo/access/nri/packages/access_mom6/package.py#L44),
[access_cice L31](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.11.005/spack_repo/access/nri/packages/access_cice/package.py#L31),
[access_ww3 L26](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.11.005/spack_repo/access/nri/packages/access_ww3/package.py#L26)),
and that `spack.yaml` does not turn it on. MOM6 with `+openmp` needs FMS with `+openmp`
([access_mom6 L108-L109](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.11.005/spack_repo/access/nri/packages/access_mom6/package.py#L108-L109)).
The component pages note that threading MOM6, CICE6 or WW3 is untested in these configurations
([MOM6](../components/mom6.md#open-questions), [CICE](../components/cice.md#open-questions),
[WW3](../components/ww3.md#open-questions)).

**ACCESS-OM2, ACCESS-ESM1.5 and ACCESS-ESM1.6.** Payu starts each submodel with `-np <ncpus>` and sets no threads
([experiment.py L683-L690 at payu 1.4.0](https://github.com/payu-org/payu/blob/1.4.0/payu/experiment.py#L683-L690)).
ACCESS-ESM1.6 runs one thread per rank ([UM](../components/um.md#decomposition)), and the `um7` package that builds its
UM has no OpenMP flag among its Fortran flags
([package.py L293](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.08.009/spack_repo/access/nri/packages/um7/package.py#L293),
access-spack-packages 2026.08.009, used by `access-esm1p6/2026.04.002`).

**ACCESS-AM3.** The UM of ACCESS-AM3 `2026.08.002` (`vn13p8-am`) is built with `openmp=true`
([rose-app.conf L37](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.07.013/spack_repo/access/nri/packages/um/model/vn13p8-am/rose-app.conf#L37);
[spack.yaml L20-L28, L76-L78](https://github.com/ACCESS-NRI/ACCESS-AM3/blob/2026.08.002/spack.yaml#L20-L78)). The suite
sets threads per rank as `MAIN_OMPTHR_ATM`, which access-profiling reads as its `cpus_per_proc_variable` ([n512e cell
14][n512e]).

- As of `release-n96e-3.0` (UM v13.8), "The UM has additional OpenMP threading capabilities, but that isn't used
  here" ([cell 15][n96e]).
- As of `release-n512e-1.0` (UM v13.8), each rank runs 2 threads, the 48 I/O server ranks included ("a listener thread
  and a writer thread"), launched with `--map-by node:PE=2`; the job takes
  `(MAIN_ATM_PROCX * MAIN_ATM_PROCY + MAIN_IOS_NPROC) * MAIN_OMPTHR_ATM` cores, which `pbs_cpus` in
  `site/nci_gadi.rc` requests ([cell 16][n512e]; [study](../studies/access-model-scaling/ACCESS-AM3/release-n512e-1.0/nci_access_am3.md)).
- A forum answer on the AM3 1.0 alpha says the I/O server needs "2 or more OpenMP threads", with
  `MAIN_OMPTHR_ATM=2` ([5520/20](https://forum.access-hive.org.au/t/5520/20); [I/O](io.md)).

**ACCESS-rAM3.** "OpenMP doesn't require a recompile, just set environment variable $OMP_NUM_THREADS (normally done in
the Cylc task configuration)" ([4580/2](https://forum.access-hive.org.au/t/4580/2), 2025-06-05). A forum post on
building the UM with a suite's own `fcm_make_um` lists `-qopenmp` among the generated flags
([4698/1](https://forum.access-hive.org.au/t/4698/1)). As of `u-by395/nci_access_ram3`, access-profiling describes each
nest as running "one thread per rank with no I/O server" ([ACCESS-rAM3](../models/access-ram3.md#how-it-runs)).

## Open questions

- Would CICE6 with OpenMP threads shorten the shared ranks' part of each ACCESS-OM3 step at 8 km and 25 km? It needs
  a build with `+openmp` and a study against the same cores as ranks.
- Do threads help MOM6 or WW3 in these configurations, and with which `NIBLOCK` and `NJBLOCK`?
- What do 2 threads per rank gain in the n512e configuration against 1 thread on the same cores? The study did not
  compare them.
- Would threads, and with them the I/O server, help the n96e configuration?
- How should threads sit on the NUMA nodes of `normalsr` ([process placement](process-placement.md))?

[n96e]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n96e-3.0/nci_access_am3.ipynb
[n512e]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n512e-1.0/nci_access_am3.ipynb
