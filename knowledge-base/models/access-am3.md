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

This page is a stub. Its text is in a pull request of its own, reviewed by someone who knows its subject, and replaces this line when it merges.
