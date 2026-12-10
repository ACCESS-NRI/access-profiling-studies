---
summary: How ACCESS models are compiled for Gadi, where Spack and the component builds set flags and targets, what each release uses, and what flags do to answers.
models: [ACCESS-OM2, ACCESS-OM3, ACCESS-ESM1.5, ACCESS-ESM1.6, ACCESS-AM3, ACCESS-rAM3]
components: [MOM5, MOM6, CICE4, CICE5, CICE6, UM, WW3, ESMF, FMS, PIO, OASIS3-MCT]
platforms: [gadi-sapphire-rapids, gadi-cascade-lake]
tags: [compiler-flags, reproducibility, cost]
---

# Compiler flags

## Concepts

- Flags decide how the compiler turns the same source into machine code: the optimisation level (`-O2`), the
  instructions it may use (`-march`, and Intel's `-x` and `-ax`), the floating-point rules (`-fp-model precise` or
  `strict`), and optimisation across files: interprocedural (IPO), and profile-guided (PGO), which compiles again
  with a profile recorded from a run. NCI's advice for Gadi's nodes is on [Gadi](../platforms/gadi.md#building-for-the-nodes).
- **Instruction sets.** As a forum post relays NCI's comments, runtime dispatch "has a very slight performance
  impact", and "For the best performance you would use -x" ([4698/5](https://forum.access-hive.org.au/t/4698/5)); but
  an executable built with `-xsapphirerapids` "may not run on the normal queue, or any AMD cpus" ([4786/15](https://forum.access-hive.org.au/t/4786/15)),
  the `normal` queue being on Cascade Lake nodes ([Gadi](../platforms/gadi.md#nodes)).
- **How to tell.** An executable not built for its node can be slow: one author found a pre-built UM executable
  "significantly worse" on `normalsr` than on `normal` ([4698/1](https://forum.access-hive.org.au/t/4698/1)). A
  study compares builds of one configuration at one layout ([study design](../methodology/study-design.md)).
- **Answers.** A flag that changes the floating-point operations changes the answers, and a new build is a new
  `model_version` ([reproducibility](../methodology/reproducibility.md#which-changes-keep-the-answers)). Of
  `-qopt-zmm-usage=high`, `-vec-threshold0`, `-unroll` and `-flto`, a forum author writes "The first three options
  might change answers, the last two should not (but may)" ([4786/13](https://forum.access-hive.org.au/t/4786/13)).
  For ESM1.6, "the optimised settings will likely break bitwise reproducibility. So, this work is best completed
  before we start production runs" ([3114/88](https://forum.access-hive.org.au/t/3114/88)).
- **Spack.** Each model's `spack.yaml` sets the compiler, the target and flags per package; the packages of
  access-spack-packages and the components' build files add their own. A question for Spack's developers notes
  "Spack v0.22 with oneapi@2025.2.0 not inserting march/mtune args, whereas Spack v1.1 does"
  ([3856/33](https://forum.access-hive.org.au/t/3856/33)). The COSIMA minutes of 25 February 2026 report that
  ACCESS-OM3 updates "appeared answer-changing, likely due to how Spack 1 applies architecture flags by default based
  on the target in spack.yaml", and "By forcing x86-64, it appeared behaviour was restored closer to 0.22"
  ([5906/7](https://forum.access-hive.org.au/t/5906/7)).

## In ACCESS models

**ACCESS-OM3.**

- `ed23475` ("Compiler optimisation flags for improved performance", 2025-05-14, first in `2025.05.001`) gave access3,
  CICE6, MOM6, access3-share, the generic tracers, mocsy and ESMF `-march=sapphirerapids -mtune=sapphirerapids
  -unroll` ([ed23475](https://github.com/ACCESS-NRI/ACCESS-OM3/commit/ed2347505e96e78187d7e9a82fa80aea7898a782)), and
  [a069833](https://github.com/ACCESS-NRI/ACCESS-OM3/commit/a0698332dbf75fa415e59d2b3f4f77c157b47bb6) (2026-05-29)
  FMS; neither gives measurements. As of `2026.05.002`, which `release-MC_25km_jra_ryf-2.0-beta` loads, WW3 has no
  flags and ParallelIO only debugging ones, under oneAPI 2025.2.0 with `prefer: target=x86_64_v4`
  ([spack.yaml L16-L99](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.002/spack.yaml#L16-L99)) and Spack 1.1
  ([versions.json](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.002/config/versions.json)); `2026.05.004`,
  which `release-MCW_100km_era_iaf-1.0-beta` loads, has the same flags.
- `access-om3/pr189-19`, which the ACCESS-rOM3 ice-shelf study ran, adds `-O3 -flto` to those flags, and link flags
  with `-O3 -flto -fuse-ld=lld`, for access3, CICE6, MOM6, access3-share, the generic tracers, mocsy, ESMF and FMS
  ([spack.yaml L16-L83](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/1e97b1e14d0fc877efb0a34a7801ebae55056adb/spack.yaml#L16-L83)).
  Its pull request includes the "Compiler flag changes from" pull request 142
  ([189](https://github.com/ACCESS-NRI/ACCESS-OM3/pull/189)), and was closed unmerged on 2026-11-30. Commits of 142
  take its flags "from PR of panan optimisation" and make them "consistent with compiler_flag 2" of pull request 148
  ([ccf5862](https://github.com/ACCESS-NRI/ACCESS-OM3/commit/ccf586232a8d8cb18ebb464b135c2cbb236aaeac),
  [57dd42b](https://github.com/ACCESS-NRI/ACCESS-OM3/commit/57dd42b28cc39dc4852f1001ef9ec7b0950be9bf)). Pull request 113, the Pan-Antarctic
  optimisation, compared builds in 5-day runs, best of 1 to 3, with mixed results for `-flto`
  ([113](https://github.com/ACCESS-NRI/ACCESS-OM3/pull/113)). Pull request 148 compared three sets of flags in 2-day
  runs of the 25 km, five of each, and found that "compiler_flag_2 consistently achieves the lowest mean and median
  timestep runtime" ([comment](https://github.com/ACCESS-NRI/ACCESS-OM3/pull/148#issuecomment-3379203150)). Neither
  is recorded here yet.
- As of `2026.11.000`, access3 has `+ipo`, which "also enables IPO for CICE"
  ([a881703](https://github.com/ACCESS-NRI/ACCESS-OM3/commit/a881703ed9125917aa5d57e0289e14bb4faeb8e6);
  [spack.yaml L21-L27](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.11.000/spack.yaml#L21-L27)) "so the CICE
  EVP helper routines can be inlined into the vectorised loops"; IPO stays off by default as "with oneapi, CMake can't
  always find llvm-ar" ([ad55e52](https://github.com/ACCESS-NRI/access-spack-packages/commit/ad55e525b59cb4ec270c98ff868627384a08b8c0);
  [access3 package.py L83-L86](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.11.005/spack_repo/access/nri/packages/access3/package.py#L83-L86)).
- **Profile-guided builds.** As of `27f2bbb`, `dev-MC_8km_jra_ryf` loads `access-om3/pr264-25`, a pre-release of
  ACCESS-OM3 pull request 264 ([config.yaml L23](https://github.com/ACCESS-NRI/access-om3-configs/blob/27f2bbb9ef79587e273f0235aae507aacabb6c90/config.yaml#L23)),
  deployed on 2026-10-08 from [`a28d563`](https://github.com/ACCESS-NRI/ACCESS-OM3/commit/a28d5635d24286783c0c501b79d1126bf525bc35)
  ([comment](https://github.com/ACCESS-NRI/ACCESS-OM3/pull/264#issuecomment-6058404118)), a commit that a later
  rebase replaced in the pull request. That build gives every package with flags but ParallelIO the profile, and has
  no `+ipo`
  ([spack.yaml L20-L115](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/a28d5635d24286783c0c501b79d1126bf525bc35/spack.yaml#L20-L115)).
  In one 1-day run of the 8 km at 8424 cores with each build, both with the box rearranger for the mediator, the
  wall time was 11.9 min with `access-om3/2026.05.004` and 7.8 min with `pr264-25`
  ([1901](https://github.com/ACCESS-NRI/access-om3-configs/issues/1901#issuecomment-6741456983)). The builds differ
  in more than their flags: `pr264-25` has OpenMPI 5.0.8 for 4.1.7, MOM6 and the generic tracers at commits for
  releases, CICE6 with `+io_timers`, ParallelIO with `+logging +pnetcdf`, and access-spack-packages at a commit for
  `2026.09.005` ([2026.05.004 spack.yaml](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.004/spack.yaml)).
  So this does not measure the profile alone. Every commit of the pull request from `d14209c` (2026-09-10, "the profiling
  data from a 10-day run using the C-grid") to its head `681c38e` (2026-11-28) adds `-fprofile-use=` with that 8 km
  profile and builds with OpenMPI 5.0.8. At the head, the profile is in the flags of every package with flags but
  ParallelIO, and access3 and CICE6 have `+ipo`, as since `e854f87` (2026-11-13)
  ([spack.yaml L21-L88](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/681c38e221f0540c1addf2d4824787123edba3c9/spack.yaml#L21-L88)).
  The minutes of 29 July 2026 report that "Initial profile-guided optimisation results were not consistently
  faster", and "Different configurations may require different executables" ([5906/16](https://forum.access-hive.org.au/t/5906/16));
  those of 9 September 2026, that "this workflow introduces significant infra and reproducibility so we haven't yet
  decided" on it for releases ([5906/19](https://forum.access-hive.org.au/t/5906/19)).

**ACCESS-OM2.** As of `2026.08.001`, `spack.yaml` sets no flags except `cppflags="-DMAXFIELDMETHODS_=600"` for
`access-fms`, under oneAPI 2025.2.0, `prefer: target=x86_64_v4` and Spack 1.1
([spack.yaml L11-L68](https://github.com/ACCESS-NRI/ACCESS-OM2/blob/2026.08.001/spack.yaml#L11-L68)).
MOM5 `2026.02.002` sets `-fp-model precise -fp-model source -align all` and, in its release builds, `-O2 -xCORE-AVX2`
([CMakeLists.txt L52-L59](https://github.com/ACCESS-NRI/mom5/blob/2026.02.002/cmake/CMakeLists.txt#L52-L59)).
CICE5 `2026.07.000` sets the same floating-point flags and `-O2 -axCORE-AVX2`
([CMakeLists.txt L86-L98](https://github.com/ACCESS-NRI/cice5/blob/2026.07.000/CMakeLists.txt#L86-L98)). The minutes
of 25 February 2026 report PRs in preparation to replace "intel-compiler flags that are cpu restrictive such as
AVX2-style flags", to be tested for performance ([5906/7](https://forum.access-hive.org.au/t/5906/7)).

**ACCESS-ESM1.5 and ACCESS-ESM1.6.**

- As of ESM1.6 `2026.04.002`: oneAPI 2025.2.0, `prefer: target=x86_64_v4`, and OASIS3-MCT at `target=x86_64_v2`
  ([spack.yaml L16-L87](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/spack.yaml#L16-L87)) "for
  reproducibility" ([0057628](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/commit/0057628f5d07cd1804568abe0030e3cc6fa322a4)).
  The `um7` package (access-spack-packages 2026.08.009) compiles the UM at `-O2 -fp-model precise`, its coupling
  routines with `-fp-model strict`, and `atm_step`, `set_atm_pointers` and `u_model` at `-O0`; `-xCORE-AVX512` goes
  only to C ([package.py L185-L299](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.08.009/spack_repo/access/nri/packages/um7/package.py#L185-L299)).
  MOM5 `2026.02.001` and CICE5 `2026.07.000` use the CMake flags above.
- An optimised UM7 build ([1b00167](https://github.com/ACCESS-NRI/access-spack-packages/commit/1b0016735505929213b02a1478520069b5cc6ebf),
  2026-01-30) added `-unroll`, replaced `-xCORE-AVX512` by `-march=cascadelake -mtune=sapphirerapids`, compiled
  those three routines like the rest, and replaced `-fp-model strict` by `precise`. The minutes of 3 February 2026
  report for `2026.01.000` that "Restart output changes when moderate optimisation set for the UM7 build", and that
  it would be reverted ([3789/76](https://forum.access-hive.org.au/t/3789/76)). The revert
  ([f1e0af7](https://github.com/ACCESS-NRI/access-spack-packages/commit/f1e0af7de21aae37b691cafe0b6c773d009e4ebc))
  is in access-spack-packages 2026.02.000, which ESM1.6's tag `2026.01.000` uses
  ([versions.json](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.01.000/config/versions.json)).
- As of ESM1.5 `2024.12.1`: classic Intel 19.0.3.199 and `target=x86_64_v4`
  ([spack.yaml L43-L46](https://github.com/ACCESS-NRI/ACCESS-ESM1.5/blob/2024.12.1/spack.yaml#L43-L46)), with
  access-spack-packages 2025.03.006 ([versions.json](https://github.com/ACCESS-NRI/ACCESS-ESM1.5/blob/2024.12.1/config/versions.json)),
  whose `cice4` builds at `-O2 -no-vec -xCORE-AVX512 -fp-model precise`
  ([package.py L91-L97](https://github.com/ACCESS-NRI/access-spack-packages/blob/2025.03.006/packages/cice4/package.py#L91-L97))
  and whose `um7` has the same UM settings ([L117-L182](https://github.com/ACCESS-NRI/access-spack-packages/blob/2025.03.006/packages/um7/package.py#L117-L182)).
  Of the flags a forum author tested, "nothing has given a consistent speedup in MOM5"
  ([5565/2](https://forum.access-hive.org.au/t/5565/2)).

**ACCESS-AM3 and ACCESS-rAM3.**

- As of AM3 `2026.08.002`: UM 13.8 (`vn13p8-am`), classic Intel 2021.10.0 and `require: target=x86_64_v4`
  ([spack.yaml L20-L71](https://github.com/ACCESS-NRI/ACCESS-AM3/blob/2026.08.002/spack.yaml#L20-L71)), with
  `fcflags_overrides=-march=skylake-avx512 -mtune=skylake-avx512`, `optimisation_level=safe` and
  `platform_config_dir=nci-x86-ifort` (access-spack-packages 2026.07.013, [rose-app.conf L26-L40](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.07.013/spack_repo/access/nri/packages/um/model/vn13p8-am/rose-app.conf#L26-L40)).
  The other flags come from that directory's file in the UM source, which is not public
  ([fcm-make.cfg L4](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.07.013/spack_repo/access/nri/packages/um/fcm-make.cfg#L4);
  [um_base.py L502-L519](https://github.com/ACCESS-NRI/access-spack-packages/blob/2026.07.013/spack_repo/access/nri/build_systems/um_base.py#L502-L519)).
- As of rAM3 `2025.08.000`: UM 13.5 (`vn13p5-rns`) without DR_HOOK, Intel 2021.10.0 and `target=x86_64_v4`
  ([spack.yaml L10-L42](https://github.com/ACCESS-NRI/ACCESS-rAM3/blob/2025.08.000/spack.yaml#L10-L42)), and no
  `fcflags_overrides` ([rose-app.conf L21-L35 at 2025.07.006](https://github.com/ACCESS-NRI/access-spack-packages/blob/2025.07.006/packages/um/model/vn13p5-rns/rose-app.conf#L21-L35)).
- Building the UM in a rAM3 suite, one user found that `fcflags_overrides` "amends the existing Fortran compiler
  flags" ([4698/2](https://forum.access-hive.org.au/t/4698/2)); that `-march=sapphirerapids` "provided useful
  speedup on the normalsr queue" with `intel-compiler-llvm/2025.0.4`, with "Better results" adding
  `-qopt-zmm-usage=high` ([4698/4](https://forum.access-hive.org.au/t/4698/4)), and a rAM3 executable with both
  "works well" ([4786/14](https://forum.access-hive.org.au/t/4786/14)); and that `-xSAPPHIRERAPIDS` "fails with a
  segmentation fault in the radiance calculation" ([4698/5](https://forum.access-hive.org.au/t/4698/5)).

## Open questions

- What do ACCESS-OM3's `-march=sapphirerapids -mtune=sapphirerapids -unroll` save, and does `-unroll` change answers?
- What do IPO and the 8 km profile save at 8 km and 25 km, and does a profile from one configuration help others?
- What ACCESS-OM3 pull requests 113 and 148 measured, with their versions: their runs are candidates to package
  ([package-runs](../../skills/package-runs/SKILL.md)).
- Which of Spack 1.1's architecture flags changed ACCESS-OM3's answers, and which `-march` wins when both are set?
- Would MOM5 and CICE5 gain from flags for Sapphire Rapids, in place of `-xCORE-AVX2`, in ACCESS-OM2 and ESM1.6?
- Which flag of the optimised UM7 build changed the restarts, and what does each of the others save?
- What are the `safe` flags of `nci-x86-ifort`, and would AM3 gain from a build for `normalsr`?
