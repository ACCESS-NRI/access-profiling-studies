---
summary: What bit-for-bit means, which changes keep the answers of ACCESS models identical as far as sources say, and how model-config-tests and a study check it.
tags: [reproducibility, decomposition, compiler-flags]
---

# Reproducibility

A change made for performance, to a layout, a build or the code, keeps the answers of the model or changes them
knowingly ([optimise-code](../../skills/optimise-code/SKILL.md#4-keep-the-answers)). This page says what "the same
answers" means for the ACCESS configurations, which changes keep them as far as sources say, and how that is
checked. See also [bit-for-bit](../glossary.md#bit-for-bit).

## What is compared

- model-config-tests v0.2.7 names four kinds of reproducibility: determinism (repeated runs give the same result,
  from rest or from a restart), restart reproducibility (two short runs match one longer run), historical
  reproducibility (a run matches a stored result), and build reproducibility (the same build files on the same
  machine match a stored result). It has tests for the first three
  ([README L130-L141](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/README.md?plain=1#L130-L141)).
- The result is a set of checksums, read from what each model writes:
  - ACCESS-OM3: the checksums that MOM6 stores with the variables of its restart files, so the ocean's restart
    state only ([accessom3.py L41-L49, L95-L110](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/src/model_config_tests/models/accessom3.py#L41-L110)).
  - ACCESS-OM2, and ACCESS-ESM1.5 and ESM1.6 with an ocean: the `[chksum]` lines of MOM5 in the model's standard
    output ([mom5.py L8-L37](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/src/model_config_tests/models/mom5.py#L8-L37);
    [accessom2.py L19, L59](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/src/model_config_tests/models/accessom2.py#L19-L59)).
  - ACCESS-ESM1.5 and ESM1.6 without an ocean: the last 10 values of the UM's "Final Absolute Norm", a statistic of
    its solver that "will capture simulation divergence"
    ([accessesm1p5.py L136-L144](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/src/model_config_tests/models/accessesm1p5.py#L136-L144); [um7.py L11-L46](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/src/model_config_tests/models/um7.py#L11-L46); [accessesm1p6.py L6](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/src/model_config_tests/models/accessesm1p6.py#L6)).
- Releases record the result in their tags: a major version "breaks reproducibility with tags before it", and a
  minor version does not
  ([model-configs-template README L148-L163](https://github.com/ACCESS-NRI/model-configs-template/blob/5345e184f12a31fa536090d9830836ceb30ad60b/README.md?plain=1#L148-L163)).
  The ACCESS-OM2 WOMBATlite releases of 2026-10-20, on ACCESS-OM2 2026.08.002, are version 3.0, "not bitwise
  reproducible with their previous versions (version 2.0)", with a physical ocean state "bitwise-identical" to the
  physics-only 4.1 and 4.0 ([1602/8](https://forum.access-hive.org.au/t/1602/8)).

## Determinism

- A configuration is deterministic when "an identical calculation run under the same conditions" gives "the same
  result", from rest or from a restart
  ([README L133-L136](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/README.md?plain=1#L133-L136)).
  A change in the answers before and after a change of the configuration comes from that change only if the
  configuration is deterministic.
- model-config-tests checks it over one day: `repro_determinism` compares two runs of one day from rest, and
  `repro_determinism_restart` the second of two consecutive runs of one day in two experiments
  ([test_bit_reproducibility.py L249-L270, L318-L341](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/src/model_config_tests/config_tests/test_bit_reproducibility.py#L249-L341)). The marker `repro` selects the first and
  not the second ([below](#how-model-config-tests-checks-it)).
- The configuration repositories choose the tests of their CI in `config/ci.json`. On their `main` branches, at the
  commits linked, the reproducibility tests are `repro` for access-om3-configs and access-om2-configs, and
  `repro and (not repro_restart)` for access-esm1.6-configs, so all three run `repro_determinism`, and none
  `repro_determinism_restart` ([OM3 L30-L33](https://github.com/ACCESS-NRI/access-om3-configs/blob/ab3526a3e6c1b7214c7dce3ea6a02cf3463adcd0/config/ci.json#L30-L33); [OM2 L14-L17](https://github.com/ACCESS-NRI/access-om2-configs/blob/65ea6478a8bca022f6bcb4c39a0b9b22b093061c/config/ci.json#L14-L17);
  [ESM1.6 L21-L24](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/2138b71d3cbd124cf3c313343815e7a79e1e177c/config/ci.json#L21-L24)). Their releases use model-config-tests 0.2.6, 0.2.5 and 0.2.7, all with
  `repro_determinism` (L34-L37, L18-L21, L25-L28 of the same files).
- Repeating a run does not always give the same answers. In 2023, a forum thread on ACCESS-OM2 experiments reported
  a second "non-reproducible run", "unclear how often this occurs", and advised checking that the md5 hashes in the
  manifests of a re-run match the original run's, with versions not stated
  ([262/12](https://forum.access-hive.org.au/t/262/12)). ACCESS-rAM3 release 2.1 changed the UM's
  `global_sum_method` from 3 to 2, to stop relying on MPI's sum reduction, "not guaranteed to be bitwise
  reproducible according to the MPI specifications" ([4308/9](https://forum.access-hive.org.au/t/4308/9);
  [ACCESS-rAM3](../models/access-ram3.md)).

## Which changes keep the answers

Only what the sources say. As of `release-MC_25km_jra_ryf-2.0-beta`, ACCESS-OM3 loads `access-om3/2026.05.002`
([config.yaml L18-L22](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/config.yaml#L18-L22)),
which builds CICE `CICE6.6.3-1`, MOM6 `2026.05.001` and ESMF 8.9.1
([spack.yaml L22-L30, L52-L54](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.002/spack.yaml#L22-L54)).

**Layouts and decompositions.**

- In CICE, "Global sums of real types are not reproducible due to different order of operations", which changes
  with the block decomposition or the number of PEs, and `bfbflag` sets how global sums are made. With the default
  EVP solver or EAP, the prognostic results are bit-for-bit "with any `bfbflag`", which then changes only the global
  diagnostics of the log; with VP it changes the results too. `off`, the default and best for performance, "will
  probably not produce bit-for-bit results with different decompositions"; for bit-for-bit results, `reprosum` is
  recommended, "only slightly slower than the lsum8 implementation"
  ([dg_other.rst L30-L53](https://github.com/ACCESS-NRI/CICE/blob/CICE6.6.3-1/doc/source/developer_guide/dg_other.rst?plain=1#L30-L53)).
- The 25 km release sets `bfbflag = "off"` and leaves `kdyn` at its default, EVP
  ([ice_in L2, L41-L44](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/ice_in#L1-L44); [ice_init.F90 L412](https://github.com/ACCESS-NRI/CICE/blob/CICE6.6.3-1/cicecore/cicedyn/general/ice_init.F90#L412)).
  CICE's own suites check that "different decompositions and pe counts", and one or several OpenMP threads, give
  bit-for-bit results, on CICE's test cases
  ([ug_testing.rst L326-L330](https://github.com/ACCESS-NRI/CICE/blob/CICE6.6.3-1/doc/source/user_guide/ug_testing.rst?plain=1#L326-L330)).
- CICE5's `bfbflag` is a logical, false by default: "if true, do bit-for-bit computations"
  ([ice_init.F90 L230, `2026.07.000`](https://github.com/ACCESS-NRI/cice5/blob/2026.07.000/source/ice_init.F90#L230)).
  That CICE5 is in `access-om2/2026.08.001` and `access-esm1p6/2026.04.002`
  ([spack.yaml L20-L22](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.001/spack.yaml#L20-L22); [L30-L32](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L30-L32)),
  which `release-1deg_jra55_ryf-4.1` and `release-piControl-2.1` load, and neither sets it
  ([cice_in.nml](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/ice/cice_in.nml); [cice_in.nml](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/ice/cice_in.nml)).
- MOM5's `do_bitwise_exact_sum` of `ocean_sbc_nml` is true by default "in order to ensure answers do not change when
  alter processors"; false "will significantly increase efficiency" of coupled runs that use the `zero_net_*`
  normalisations ([ocean_sbc.F90 L432-L445, `2026.02.002`](https://github.com/ACCESS-NRI/mom5/blob/2026.02.002/src/mom5/ocean_core/ocean_sbc.F90#L432-L445)).
  `release-1deg_jra55_ryf-4.1` sets it true
  ([input.nml L354-L358](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-1deg_jra55_ryf-4.1/ocean/input.nml#L354-L358)).
- MOM6 has a reproducing sum, "an order-invariant sum of distributed 2-D arrays that reproduces across domain
  decomposition" ([MOM_coms.F90 L93-L97](https://github.com/ACCESS-NRI/MOM6/blob/2026.05.001/src/framework/MOM_coms.F90#L93-L97)),
  and its test suite compares a run on one domain with a run on two (`test.layout`), on test configurations
  "designed to give identical output"
  ([.testing/README.rst L212-L228](https://github.com/ACCESS-NRI/MOM6/blob/2026.05.001/.testing/README.rst?plain=1#L212-L228)).
- ESMF methods, "for the most part", do not change data numerically; the exceptions are the regridding weights and
  the sparse matrix multiplication that applies them, whose strictest level is bit-for-bit "even when executing
  across different numbers of PETs"
  ([ESMF_infradataoverview.tex L129-L154](https://github.com/esmf-org/esmf/blob/v8.9.1/src/doc/ESMF_infradataoverview.tex#L129-L154)).
  A connector reaches "the strictest bit-for-bit setting" with `srcTermProcessing` 0 or 1 and `termOrder` `srcseq`
  ([NUOPC_ConnectionOptions.tex L40-L41](https://github.com/esmf-org/esmf/blob/v8.9.1/src/addon/NUOPC/doc/NUOPC_ConnectionOptions.tex#L40-L41); [Overview.md L52](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/Overview.md?plain=1#L52)).
  The 25 km release's connectors only redistribute
  ([nuopc.runseq L9-L26](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runseq#L9-L26); [CMEPS](../components/cmeps.md)),
  and the mediator's own maps use `srcTermProcessing` 0 and `ESMF_TERMORDER_SRCSEQ`
  ([med_map_mod.F90 L393](https://github.com/ACCESS-NRI/CMEPS/blob/2ebe617317e07700df8a2e96f2f79165a83c5a5a/mediator/med_map_mod.F90#L393), [L1442-L1481](https://github.com/ACCESS-NRI/CMEPS/blob/2ebe617317e07700df8a2e96f2f79165a83c5a5a/mediator/med_map_mod.F90#L1442-L1481)).

**Compiler flags and builds.**

- MOM6: "For compilers with aggressive optimization, DEBUG and REPRO may not produce identical results", and
  `test.repro` compares the two builds
  ([.testing/README.rst L56-L61](https://github.com/ACCESS-NRI/MOM6/blob/2026.05.001/.testing/README.rst?plain=1#L56-L61), [L233-L234](https://github.com/ACCESS-NRI/MOM6/blob/2026.05.001/.testing/README.rst?plain=1#L233-L234)).
- A new build that ACCESS-NRI deploys is a new module
  ([create_a_prerelease.md L198-L203](https://github.com/ACCESS-Hive/access-hive.github.io/blob/2bbd76124253956c880e2f7e3c300ed911bc6b74/docs/models/build_a_model/create_a_prerelease.md?plain=1#L198-L203)),
  so a new `model_version` ([Versions](../README.md#versions)). See
  [compiler flags](../optimisation/compiler-flags.md).

## How model-config-tests checks it

- As of v0.2.7, `repro_historical` runs the configuration for its default time and compares its checksums with
  `testing/checksum/historical-<hours>hr-checksum.json`; `repro_determinism` compares two runs of one day;
  `repro_restart` compares two consecutive runs of one day with one run of two days; `repro_determinism_restart`
  compares the second of two consecutive one-day runs in two experiments
  ([test_bit_reproducibility.py L175-L341](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/src/model_config_tests/config_tests/test_bit_reproducibility.py#L175-L341)).
  The marker `repro` selects all `repro_` tests but `repro_determinism_restart`, and so also `repro_payu_setup`,
  which fails if a file in Payu's manifests has changed
  ([README L96-L101](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/README.md?plain=1#L96-L101)).
- The default time is 6 hours for ACCESS-OM3, 3 hours for ACCESS-OM2 and 24 hours for ACCESS-ESM1.5 and ESM1.6
  ([accessom3.py L14-L15](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/src/model_config_tests/models/accessom3.py#L14-L15); [model.py L13-L14](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/src/model_config_tests/models/model.py#L13-L14); [accessesm1p5.py L14-L15](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/src/model_config_tests/models/accessesm1p5.py#L14-L15)).
  For ACCESS-OM3, the restart test lets a checksum differ by the sign of zero
  ([accessom3.py L155-L162](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/src/model_config_tests/models/accessom3.py#L155-L162)).
- On Gadi: load `payu`, install `model-config-tests` in a virtual environment, and run `model-config-tests -m repro`
  in the configuration's directory. The output goes to `$TMPDIR/test-model-repro`, new checksums to `checksum/`
  ([README L11-L88, L117-L121](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/README.md?plain=1#L11-L121)).
  Each experiment is a Payu job, of 30 minutes of walltime by default
  ([exp_test_helper.py L19](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/src/model_config_tests/exp_test_helper.py#L19), [L262-L267](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/src/model_config_tests/exp_test_helper.py#L262-L267)),
  so a person runs it, once its project and size are stated ([AGENTS.md](../../AGENTS.md)).
- `compare-exp-tests --dirs "<exp1> <exp2>"` compares, pair by pair, the checksums of the first run of experiments
  that have already run
  ([README L143-L156](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/README.md?plain=1#L143-L156); [test_repro.py L22-L50](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/src/model_config_tests/compare_exp_tests/test_repro.py#L22-L50)).
- In CI, a pull request from a `dev-*` into a `release-*` branch is checked against the previous release commit, and
  chosen tags are checked against themselves every month
  ([README L181-L192](https://github.com/ACCESS-NRI/model-config-tests/blob/v0.2.7/README.md?plain=1#L181-L192)).

## How an optimisation is checked

1. Run the configuration before and after the change, with the same inputs, start and length, and compare them
   with `compare-exp-tests`, or run `repro_historical` with the change against the configuration's checksums
   ([optimise-code](../../skills/optimise-code/SKILL.md#4-keep-the-answers)).
2. Equal checksums mean equal answers, for what the checksums cover. Otherwise the change of answers is documented
   and agreed with the people who maintain the component
   ([optimise-code](../../skills/optimise-code/SKILL.md#4-keep-the-answers)), and in a release it makes a new major
   version
   ([model-configs-template README L148-L163](https://github.com/ACCESS-NRI/model-configs-template/blob/5345e184f12a31fa536090d9830836ceb30ad60b/README.md?plain=1#L148-L163)). CICE, for
   one, tests changes that are not bit-for-bit statistically, on the ice thickness of five-year runs
   ([ug_testing.rst L862-L884](https://github.com/ACCESS-NRI/CICE/blob/CICE6.6.3-1/doc/source/user_guide/ug_testing.rst?plain=1#L862-L884)).
   A person proposes the change upstream ([AGENTS.md](../../AGENTS.md)).

## Open questions

- Whether ACCESS-OM3's prognostic fields stay bit-for-bit across CICE6 decompositions with `bfbflag = "off"` and
  EVP: the CICE documentation speaks of its global sums and its own test cases.
- Whether MOM6 in ACCESS-OM3 gives the same answers on another layout or mask table, and whether the UM's answers
  depend on its decomposition: no source here says.
- Whether the regridding weights that the mediator generates depend on the decomposition: ESMF says only that
  their reproducibility "depends on the implementation details".
- Whether a change to CICE, the mediator or the data components shows in MOM6's restart checksums within the 6
  hours of the historical test, or in MOM5's checksums for ACCESS-OM2 and ACCESS-ESM1.6.
- Which ACCESS models are "known to be not bitwise reproducible if processor layout is changed", as a forum answer
  of 2023 says without naming them ([262/6](https://forum.access-hive.org.au/t/262/6)), and how often a run fails
  to reproduce itself ([262/12](https://forum.access-hive.org.au/t/262/12)).
