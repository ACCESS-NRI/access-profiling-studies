---
summary: esmf-trace (ACCESS-NRI, untagged; cited at 7e3f11c) turns ESMF's traces into per-call timeseries, summary tables and an interactive timeline of a NUOPC run.
models: [ACCESS-OM3]
components: [ESMF]
tags: [timers, coupling]
---

# esmf-trace

esmf-trace is ACCESS-NRI's "lightweight tool for extracting and visualising runtime profiling data from the ESMF NUOPC
coupler". It extracts the raw timings from ESMF's traces, saves them "in a clean, user-friendly format", and offers
interactive visualisations
([README L9-L18](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/README.md?plain=1#L9-L18)).
It serves the ACCESS configurations that "rely on the ESMF NUOPC coupler", such as ACCESS-OM3
([L20-L21](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/README.md?plain=1#L20-L21)).
Its documentation is in
[documentation/docs/pages](https://github.com/ACCESS-NRI/esmf-trace/tree/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/documentation/docs/pages).
It has no tags, so this page cites the commit `7e3f11c` (2026-11-27), the head of `main` on 2026-12-03.

## What it does

As of `7e3f11c`:

- **Input.** The traces ESMF writes when tracing is on, a `traceout` directory in each `outputNNN` of a Payu archive
  with one `esmf_stream_XXXX` file per traced PET
  ([config.py L70-L88](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/src/access/esmf_trace/config.py#L70-L88);
  [ESMF profiling](esmf-profiling.md)). For a Payu run, the README sets `ESMF_RUNTIME_PROFILE: "on"`,
  `ESMF_RUNTIME_TRACE: "on"` and `ESMF_RUNTIME_PROFILE_OUTPUT: "BINARY"` in the `env` of `config.yaml`
  ([README L23-L30](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/README.md?plain=1#L23-L30)).
- **Requirements.** Python 3.10 or newer, and Babeltrace 2's Python bindings, `bt2`, "an external dependency rather
  than a PyPI dependency". On Gadi they come from `module use /g/data/vk83/modules` and
  `module load model-tools/babeltrace2/2.1.2-2`, and `setup_gadi.sh` and `activate_gadi.sh` set up and activate an
  environment
  ([README L34-L72](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/README.md?plain=1#L34-L72)).
- **Two commands.** `esmf-trace run-from-yaml --config <file>` processes many traceout directories, one job per
  `outputNNN`, and `esmf-trace post-summary-from-yaml --config <file>` summarises the timeseries they wrote
  ([main.py L166-L212](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/src/access/esmf_trace/main.py#L166-L212)).
  A run config requires `coupling_timestep_seconds` and `simulation_calendar`, and both kinds of config reject keys
  they do not know
  ([config.py L294-L302](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/src/access/esmf_trace/config.py#L294-L302),
  [L486-L500](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/src/access/esmf_trace/config.py#L486-L500)).
- **Outputs.** For each `outputNNN`, `<prefix>_run_settings.json`, `<prefix>_timeseries.json` and
  `<prefix>_flamegraph.html`. The HTML is the "ESMF Trace Explorer", a self-contained timeline of the ESMF/NUOPC
  timing hierarchy
  ([flame graph L3-L13](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/documentation/docs/pages/flame_graph.md?plain=1#L3-L13)).
- **Statistics.** Each record of a timeseries is one call of one component on one PET, and every statistic comes from
  its `duration_s`. A summary has a row for each output and a `combine` row pooled across outputs, both over the
  selected PETs; `stats_start_index` and `stats_end_index` drop calls at the start and end of each PET's series
  ([post-summary L141-L162](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/documentation/docs/pages/post_summary.md?plain=1#L141-L162)).
  `tmin` and `tmax` are the shortest and longest single call, `tavg` and `tmedian` the mean and median over the
  pooled calls, `hits` the number of calls, and `pemin` and `pemax` PET indices, not times
  ([L181-L194](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/documentation/docs/pages/post_summary.md?plain=1#L181-L194)).
  Pooling weights every call equally
  ([L164-L179](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/documentation/docs/pages/post_summary.md?plain=1#L164-L179)).
  "`ncpus` is not the run's core count" but the number of PETs sampled: "For scaling work, take the core count from
  the run's layout"
  ([L196-L199](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/documentation/docs/pages/post_summary.md?plain=1#L196-L199)).
- **Selection.** A component is selected by its full path, such as
  `[ESMF]/[ensemble] RunPhase1/[ESM0001] RunPhase1/[OCN] RunPhase1`; `[OCN] RunPhase1` alone matches nothing
  ([L44-L61](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/documentation/docs/pages/post_summary.md?plain=1#L44-L61)).
  A post-summary can only select what `run-from-yaml` kept
  ([L33-L42](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/documentation/docs/pages/post_summary.md?plain=1#L33-L42)),
  and `run-from-yaml` drops regions nested deeper than `max_depth`, 6 by default
  ([config.py L35, L53](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/src/access/esmf_trace/config.py#L35-L53)).

These are statistics over single calls. The `Mean` of ESMF's own summary is instead a total per PET, although
access-profiling names the metrics it reads from that summary `tavg`, `tmin` and `tmax` too
([ESMF profiling](esmf-profiling.md#what-it-does)).

## Use it for

- The time of each call of a component's phase, such as `[OCN] RunPhase1`, and its spread over a run.
- Seeing when work happens in a coupled run. Among its uses, the Trace Explorer serves "comparing `ATM`, `OCN`, `ICE`,
  `MED` and `ROF` activity over the same time interval", "inspecting directional coupling costs" and "separating
  initialisation/finalisation overhead from steady-state run work"; it "should not by itself be interpreted as a
  scaling statistic"
  ([flame graph L34-L48](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/documentation/docs/pages/flame_graph.md?plain=1#L34-L48)).
- The archived 2025 notebook of the ACCESS-OM3 25 km scaling study traced PET 0 and the ocean's first PET, with the
  ESMF summary on as well, and timed each layout with esmf-trace, leaving out the first two and the last time steps
  ([notebook, cells 0 and 5][nb];
  [dev-MC_25km_jra_ryf](../studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md)).
- [access-profiling](access-profiling.md) `v0.3` reads neither the traces nor esmf-trace's files
  ([log formats L9-L18](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L9-L18)).
  See [metrics](../methodology/metrics.md) and [reading timers](../methodology/reading-timers.md).

## Versions

- esmf-trace has no tags (`git ls-remote`, 2026-12-03). Its CD workflow publishes a package when a tag is pushed
  ([CD.yml L3-L6](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/.github/workflows/CD.yml#L3-L6), [L42-L46](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/.github/workflows/CD.yml#L42-L46)),
  and the README installs it from a clone with `pip`
  ([README L36-L40](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/README.md?plain=1#L36-L40)).
  A study names the commit it ran with.
- Changes that matter to studies:
  [`a1e0d64`](https://github.com/ACCESS-NRI/esmf-trace/commit/a1e0d64a47210b56bf5e3e28c691a2e994e1471a) (2026-08-26)
  computed the pooled statistics "from the underlying samples rather than averaged aggregates", began rejecting
  unknown keys in post-summary configs, and renamed `save_json_path`;
  [`bb79dbc`](https://github.com/ACCESS-NRI/esmf-trace/commit/bb79dbc0a84923bd96a946bb35d48779d8eacd98)
  (2026-10-01) replaced the flame graph with the Trace Explorer; and
  [`aa2dcef`](https://github.com/ACCESS-NRI/esmf-trace/commit/aa2dcef9daf956374f5d1a396b4846dd5d02343b)
  (2026-11-27) reads archived trace streams.
- The archived 25 km notebook does not name the commit it ran with. Its post-summary configuration sets
  `save_json_path` ([cell 6][nb]), a key that `7e3f11c` rejects
  ([config.py L396-L401](https://github.com/ACCESS-NRI/esmf-trace/blob/7e3f11c4639d996343c0fdb75ae769ffa5fd77f9/src/access/esmf_trace/config.py#L396-L401)).

## Open questions

- Which commit of esmf-trace the archived 25 km notebook used, and so whether the change of `a1e0d64` to the pooled
  statistics affects its numbers, is not stated.
- No source read measures how much tracing slows a run of these models.

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/archived/ACCESS-OM3/dev-MC_25km_jra_ryf.ipynb
