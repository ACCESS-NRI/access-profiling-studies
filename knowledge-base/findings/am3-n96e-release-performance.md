---
summary: The release notes of ACCESS-AM3 n96e-3.0 state its default performance as 4 model years per day of wall time, at 15.6 kSU per model year.
status: draft
models: [ACCESS-AM3]
components: [UM]
platforms: [gadi-cascade-lake]
tags: [cost]
obtained_with:
  - configuration: ACCESS-NRI/access-am3-configs@release-n96e-3.0
    model_version: UM v13.8, JULES vn7.8
confidence: low
date: 2026-08-28
evidence:
  - https://forum.access-hive.org.au/t/5446/5
---

# The release notes of ACCESS-AM3 n96e-3.0 state 4 model years per day

## Claim

ACCESS-NRI's release notes of the ACCESS-AM3 beta release n96e-3.0, with UM v13.8 and JULES vn7.8, state the
default performance of n96e as 4 model years per day of wall time, at a cost of 15.6 kSU per model year.

## Evidence

- The release post ([5446/5](https://forum.access-hive.org.au/t/5446/5), 2026-08-28), for "Release: n96e-3.0
  and n512e-aeroclim-1.0": "Default performance of n96e: 4 model year / day (wall time), 15.6kSU / year", and
  "Update to UM v13.8 and JULES vn7.8".

## Caveats

- The post does not state the queue, the layout, or what the wall time includes. The scaling study of n96e-3.0
  says that the configuration is set up for the `normal` queue, of Cascade Lake nodes, with 24 by 24 processes
  in production ([study](../studies/access-model-scaling/ACCESS-AM3/release-n96e-3.0/nci_access_am3.md)).
- It is a single statement, without the runs behind it, so its confidence is low.
- The release is a beta; the post says the suite may change during the beta testing period.
