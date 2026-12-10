# Copyright 2026 ACCESS-NRI and contributors. See the top-level COPYRIGHT file for details.
# SPDX-License-Identifier: Apache-2.0

"""Tests of scripts/kb.py, on small knowledge bases written into a temporary directory."""

from __future__ import annotations

import hashlib
import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

REPOSITORY = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("kb", REPOSITORY / "scripts" / "kb.py")
kb = importlib.util.module_from_spec(_spec)
sys.modules["kb"] = kb
_spec.loader.exec_module(kb)

SOURCE = "https://github.com/example/scaling"
UPSTREAM = "0123456789abcdef0123456789abcdef01234567"
NOTEBOOK = '{"cells": [], "metadata": {}, "nbformat": 4, "nbformat_minor": 5}\n'

MODEL = """---
summary: A coupled ocean and sea ice model.
models: [ACCESS-OM3]
components: [MOM6]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@release-MC_25km_jra_ryf-2.0-beta
    model_version: access-om3/2025.08.001
---

# ACCESS-OM3

See [the study](../studies/ACCESS-OM3/scaling.md) and `[not a link](nowhere.md)`.
"""

STUDY = """---
summary: How ACCESS-OM3 scales.
models: [ACCESS-OM3]
tags: [scaling]
progress: complete
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@0123456789abcdef0123456789abcdef01234567
    branch: dev-MC_25km_jra_ryf
    model_version: access-om3/2025.08.001
evidence:
  - ACCESS-OM3/scaling.ipynb
revision: {revision}
date: 2026-10-06
---

# ACCESS-OM3 scaling
"""

EXTERNAL = f"""---
summary: An upstream scaling study.
models: [ACCESS-OM3]
progress: complete
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@release-MC_25km_jra_ryf-2.0-beta
    model_version: access-om3/2025.08.001
evidence:
  - {SOURCE}/blob/{UPSTREAM}/ACCESS-OM3/dev.ipynb
revision: {UPSTREAM[:12]}
date: 2026-10-06
---

# Upstream scaling
"""

FINDING = """---
summary: ACCESS-OM3 scales.
models: [ACCESS-OM3]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@release-MC_25km_jra_ryf-2.0-beta
    model_version: access-om3/2025.08.001
confidence: medium
date: 2026-10-06
evidence:
  - studies/ACCESS-OM3/scaling.md@{revision}
---

# ACCESS-OM3 scales
"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def revision_of(root: Path) -> str:
    return hashlib.sha256((root / "ACCESS-OM3" / "scaling.ipynb").read_bytes()).hexdigest()[:12]


def schema(source: str = SOURCE) -> str:
    text = (REPOSITORY / "knowledge-base" / "schema.yaml").read_text(encoding="utf-8")
    head = text.split("external_sources:", 1)[0]
    return head + (
        f'external_sources:\n  scaling:\n    repository: {source}\n    include: ["**/*.ipynb"]\n'
        '    exclude: ["archived/**", "docs/**"]\n'
    )


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """A small knowledge base that passes every check."""
    write(tmp_path / "ACCESS-OM3" / "scaling.ipynb", NOTEBOOK)
    directory = tmp_path / "knowledge-base"
    write(directory / "schema.yaml", schema())
    write(directory / "README.md", "# Knowledge base\n\nSee [the index](INDEX.md).\n")
    write(directory / "models" / "access-om3.md", MODEL)
    write(directory / "studies" / "ACCESS-OM3" / "scaling.md", STUDY.format(revision=revision_of(tmp_path)))
    write(directory / "studies" / "scaling" / "ACCESS-OM3" / "dev.md", EXTERNAL)
    write(directory / "findings" / "om3-scales.md", FINDING.format(revision=revision_of(tmp_path)))
    assert kb.write_index(tmp_path) == []
    return tmp_path


def edit(root: Path, rel: str, old: str, new: str, index: bool = True) -> None:
    """Replaces text in a page of the knowledge base, then writes the index again unless told not to."""
    path = root / "knowledge-base" / rel
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{old!r} is not in {rel}"
    path.write_text(text.replace(old, new), encoding="utf-8")
    if index:
        kb.write_index(root)


def problems(root: Path) -> str:
    return "\n".join(kb.check(root))


def test_valid_knowledge_base_passes(root: Path) -> None:
    assert kb.check(root) == []


def test_index_is_idempotent(root: Path) -> None:
    before = (root / "knowledge-base" / "INDEX.md").read_text(encoding="utf-8")
    kb.write_index(root)
    assert (root / "knowledge-base" / "INDEX.md").read_text(encoding="utf-8") == before
    assert "### Findings: ACCESS-OM3\n\n- [ACCESS-OM3 scales](findings/om3-scales.md)" in before


def test_unknown_term_fails(root: Path) -> None:
    edit(root, "models/access-om3.md", "models: [ACCESS-OM3]", "models: [ACCESS-OM9]")
    assert "`ACCESS-OM9` is not one of the models of schema.yaml" in problems(root)


def test_missing_and_unknown_fields_fail(root: Path) -> None:
    edit(root, "models/access-om3.md", "summary: A coupled", "summery: A coupled")
    found = problems(root)
    assert "`summary` is missing" in found
    assert "`summery` is not a field" in found


def test_long_summary_fails(root: Path) -> None:
    edit(root, "models/access-om3.md", "summary: A coupled", "summary: " + "x" * 160 + " A coupled")
    assert "one line of at most 160 characters" in problems(root)


def test_broken_link_fails(root: Path) -> None:
    edit(root, "models/access-om3.md", "and `[not", "and [a page](../tools/missing.md) and `[not")
    assert "the link to `../tools/missing.md` leads nowhere" in problems(root)


def test_link_to_a_branch_fails(root: Path) -> None:
    link = "[the docs](https://github.com/ACCESS-NRI/access-profiling/blob/main/README.md)"
    edit(root, "models/access-om3.md", "See [the study]", f"{link}. See [the study]")
    assert "links the branch `main`" in problems(root)
    edit(root, "models/access-om3.md", "blob/main/README.md", "blob/v0.3/README.md")
    raw = "[raw](https://raw.githubusercontent.com/ACCESS-NRI/x/refs/heads/dev/a.md)"
    edit(root, "models/access-om3.md", "See [the study]", f"{raw}. See [the study]")
    assert "links the branch `dev`" in problems(root)


def test_link_to_lines_of_a_rendered_file_needs_plain(root: Path) -> None:
    link = "[L2-L4](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/README.md#L2-L4)"
    edit(root, "models/access-om3.md", "See [the study]", f"{link}. See [the study]")
    assert "links lines that GitHub does not show" in problems(root)
    edit(root, "models/access-om3.md", "README.md#L2-L4", "README.md?plain=1#L2-L4")
    code = "[L5](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/a.py#L5)"
    edit(root, "models/access-om3.md", "See [the study]", f"{code}. See [the study]")
    assert kb.check(root) == []


def test_links_to_commits_and_tags_pass(root: Path) -> None:
    links = (
        f"[a](https://github.com/ACCESS-NRI/x/blob/{UPSTREAM}/a.md) "
        "[b](https://github.com/ACCESS-NRI/x/blob/release-MC_25km_jra_ryf-2.0-beta/b.md) "
        "[c](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/README.md) "
        "[d](https://forum.access-hive.org.au/t/5446/5) "
        "[e](https://github.com/actions/checkout/blob/v7/action.yml) "
        "[f](https://raw.githubusercontent.com/ACCESS-NRI/x/refs/tags/v0.3/f.md) "
        "[g](/knowledge-base/README.md)"
    )
    edit(root, "models/access-om3.md", "See [the study]", f"{links} See [the study]")
    assert kb.check(root) == []


def test_stray_backtick_hides_no_link_past_its_paragraph(root: Path) -> None:
    edit(
        root,
        "models/access-om3.md",
        "See [the study]",
        "A stray ` backtick.\n\n[a page](../tools/missing.md)\n\nSee [the study]",
    )
    found = problems(root)
    assert "the link to `../tools/missing.md` leads nowhere" in found
    assert "nowhere.md" not in found


def test_link_in_code_passes(root: Path) -> None:
    edit(root, "models/access-om3.md", "and `[not", "and\n\n```\n[x](missing.md)\n```\n\n`[not")
    assert kb.check(root) == []


def test_stale_index_fails(root: Path) -> None:
    edit(root, "models/access-om3.md", "A coupled", "A coupled global", index=False)
    assert "INDEX.md: it is out of date" in problems(root)


def test_bad_frontmatter_is_reported(root: Path) -> None:
    write(root / "knowledge-base" / "tools" / "nothing.md", "# Nothing\n")
    write(root / "knowledge-base" / "tools" / "broken.md", "---\nsummary: [unclosed\n---\n\n# Broken\n")
    found = problems(root)
    assert "tools/nothing.md: no frontmatter" in found
    assert "tools/broken.md: the frontmatter is not valid YAML" in found


def test_file_names_must_be_kebab_case(root: Path) -> None:
    path = root / "knowledge-base" / "models"
    (path / "access-om3.md").rename(path / "ACCESS_OM3.md")
    kb.write_index(root)
    assert "must be lowercase kebab-case" in problems(root)


def test_skills_are_checked(root: Path) -> None:
    write(root / "skills" / "do-thing" / "SKILL.md", "---\nname: other-thing\ndescription: Does a thing.\n---\n")
    found = problems(root)
    assert "`name` must be the name of its directory, `do-thing`" in found
    assert ".claude/skills: it must be a symbolic link to ../skills" in found


def test_valid_skills_pass(root: Path) -> None:
    write(root / "skills" / "do-thing" / "SKILL.md", "---\nname: do-thing\ndescription: Does a thing.\n---\n")
    for link in (".claude/skills", ".agents/skills"):
        (root / link).parent.mkdir()
        (root / link).symlink_to("../skills")
    assert kb.check(root) == []


def test_notebook_without_page_fails(root: Path) -> None:
    write(root / "ACCESS-OM3" / "other.ipynb", NOTEBOOK)
    assert "ACCESS-OM3/other.ipynb: it has no study page" in problems(root)


def test_page_without_notebook_fails(root: Path) -> None:
    (root / "ACCESS-OM3" / "scaling.ipynb").unlink()
    assert "its notebook ACCESS-OM3/scaling.ipynb does not exist" in problems(root)


def test_finding_without_versions_fails(root: Path) -> None:
    text = (root / "knowledge-base" / "findings" / "om3-scales.md").read_text(encoding="utf-8")
    start = text.index("obtained_with:")
    edit(root, "findings/om3-scales.md", text[start : text.index("confidence:")], "")
    assert "`obtained_with` is missing" in problems(root)


def test_malformed_configuration_fails(root: Path) -> None:
    edit(root, "findings/om3-scales.md", "ACCESS-NRI/access-om3-configs@release", "access-om3-configs release")
    assert "must be written owner/repository@tag or owner/repository@commit" in problems(root)


def test_branch_with_a_tag_fails(root: Path) -> None:
    edit(root, "findings/om3-scales.md", "ryf-2.0-beta\n", "ryf-2.0-beta\n    branch: dev-MC_25km_jra_ryf\n")
    assert "`branch` is only for a commit of an untagged branch" in problems(root)


def test_person_evidence_with_unknown_version_passes(root: Path) -> None:
    edit(root, "findings/om3-scales.md", "model_version: access-om3/2025.08.001", "model_version: unknown")
    edit(root, "findings/om3-scales.md", "confidence: medium", "confidence: low")
    person = "  - person: OM3 developer\n    date: 2026-11-30\n    how: experience\n"
    edit(root, "findings/om3-scales.md", "evidence:\n", "evidence:\n" + person)
    assert kb.check(root) == []


def test_person_evidence_needs_a_date(root: Path) -> None:
    edit(root, "findings/om3-scales.md", "evidence:\n", "evidence:\n  - person: OM3 developer\n    how: experience\n")
    assert "needs `date:` too" in problems(root)


def test_unknown_version_without_a_person_fails(root: Path) -> None:
    edit(root, "findings/om3-scales.md", "model_version: access-om3/2025.08.001", "model_version: unknown")
    assert "may be `unknown` only with a `person:` entry" in problems(root)


def test_unknown_version_above_low_confidence_fails(root: Path) -> None:
    edit(root, "findings/om3-scales.md", "model_version: access-om3/2025.08.001", "model_version: unknown")
    edit(root, "findings/om3-scales.md", "evidence:\n", "evidence:\n  - person: A\n    date: 2026-11-30\n    how: b\n")
    assert "a finding with an `unknown` version has `low` confidence" in problems(root)


def test_unknown_version_from_a_packaged_study_passes(root: Path) -> None:
    person = "  - person: OM3 developer\n    date: 2026-11-30\n    how: ran the packaged runs\n"
    edit(root, "studies/ACCESS-OM3/scaling.md", "evidence:\n", "evidence:\n" + person)
    edit(root, "studies/ACCESS-OM3/scaling.md", "model_version: access-om3/2025.08.001", "model_version: unknown")
    edit(root, "findings/om3-scales.md", "model_version: access-om3/2025.08.001", "model_version: unknown")
    edit(root, "findings/om3-scales.md", "confidence: medium", "confidence: low")
    assert kb.check(root) == []


def test_unknown_version_of_an_external_study_needs_a_note(root: Path) -> None:
    rel = "studies/scaling/ACCESS-OM3/dev.md"
    edit(root, rel, "model_version: access-om3/2025.08.001", "model_version: unknown")
    assert "needs a `note:`" in problems(root)
    edit(root, rel, "model_version: unknown", "model_version: unknown\n    note: the notebook does not say")
    assert kb.check(root) == []


def test_changed_notebook_fails_until_the_study_is_running(root: Path) -> None:
    write(root / "ACCESS-OM3" / "scaling.ipynb", NOTEBOOK.replace("[]", '[{"cell_type": "markdown"}]'))
    assert f"but the notebook is now at {revision_of(root)}" in problems(root)
    edit(root, "studies/ACCESS-OM3/scaling.md", "progress: complete", "progress: running")
    assert kb.check(root) == []


def test_stale_pin_fails_until_the_finding_is_outdated(root: Path) -> None:
    old = revision_of(root)
    write(root / "ACCESS-OM3" / "scaling.ipynb", NOTEBOOK.replace("[]", '[{"cell_type": "markdown"}]'))
    edit(root, "studies/ACCESS-OM3/scaling.md", f"revision: {old}", f"revision: {revision_of(root)}")
    assert f"pinned to studies/ACCESS-OM3/scaling.md@{old}" in problems(root)
    edit(root, "findings/om3-scales.md", "confidence: medium", "outdated: It scales less now.\nconfidence: medium")
    assert kb.check(root) == []


def test_stale_pin_waits_while_the_study_is_running(root: Path) -> None:
    old = revision_of(root)
    write(root / "ACCESS-OM3" / "scaling.ipynb", NOTEBOOK.replace("[]", '[{"cell_type": "markdown"}]'))
    edit(root, "studies/ACCESS-OM3/scaling.md", f"revision: {old}", f"revision: {revision_of(root)}")
    edit(root, "studies/ACCESS-OM3/scaling.md", "progress: complete", "progress: running")
    assert kb.check(root) == []
    edit(root, "studies/ACCESS-OM3/scaling.md", "progress: running", "progress: complete")
    assert f"pinned to studies/ACCESS-OM3/scaling.md@{old}" in problems(root)


def test_missing_revision_is_given(root: Path) -> None:
    revision = revision_of(root)
    edit(root, "studies/ACCESS-OM3/scaling.md", f"revision: {revision}\n", "")
    edit(root, "studies/scaling/ACCESS-OM3/dev.md", f"revision: {UPSTREAM[:12]}\n", "")
    found = problems(root)
    assert f'`revision` is missing. Its notebook is at `revision: "{revision}"`' in found
    assert f'`revision` is missing. Set `revision: "{UPSTREAM[:12]}"`' in found


def test_external_revision_must_match_its_permalink(root: Path) -> None:
    edit(root, "studies/scaling/ACCESS-OM3/dev.md", f"revision: {UPSTREAM[:12]}", "revision: aaaaaaaaaaaa")
    assert f"must be the commit of its permalink, {UPSTREAM[:12]}" in problems(root)


def test_external_study_has_one_permalink_to_its_notebook(root: Path) -> None:
    permalink = f"{SOURCE}/blob/{UPSTREAM}/ACCESS-OM3/dev.ipynb"
    earlier = f"{SOURCE}/blob/{'f' * 40}/ACCESS-OM3/dev.ipynb"
    edit(root, "studies/scaling/ACCESS-OM3/dev.md", f"  - {permalink}\n", f"  - {earlier}\n  - {permalink}\n")
    assert "`evidence` has 2 permalinks to ACCESS-OM3/dev.ipynb" in problems(root)


def test_superseded_page_must_name_a_page(root: Path) -> None:
    edit(root, "findings/om3-scales.md", "confidence:", "superseded_by: findings/none.md\nconfidence:")
    assert "`superseded_by: findings/none.md` is not a page" in problems(root)


def test_only_studies_and_findings_are_superseded_by_their_kind(root: Path) -> None:
    edit(root, "models/access-om3.md", "components:", "superseded_by: findings/om3-scales.md\ncomponents:")
    edit(root, "findings/om3-scales.md", "confidence:", "superseded_by: findings/om3-scales.md\nconfidence:")
    edit(root, "studies/ACCESS-OM3/scaling.md", "progress:", "superseded_by: models/access-om3.md\nprogress:")
    found = problems(root)
    assert "access-om3.md: only studies and findings are superseded" in found
    assert "`superseded_by: findings/om3-scales.md` must be another page of findings/" in found
    assert "`superseded_by: models/access-om3.md` must be another page of studies/" in found


def test_evidence_must_be_in_the_repository(root: Path) -> None:
    outside = REPOSITORY / "README.md"
    edit(root, "studies/ACCESS-OM3/scaling.md", "evidence:\n", f"evidence:\n  - {outside}\n")
    assert f"the evidence `{outside}` is not a link, a pinned study, or a path in the repository" in problems(root)


def test_outdated_says_why(root: Path) -> None:
    edit(root, "models/access-om3.md", "components:", "outdated: true\ncomponents:")
    assert "`outdated` says why the page no longer describes the current versions" in problems(root)
    edit(root, "models/access-om3.md", "outdated: true", "outdated: The 2.0 release changed its layout.")
    assert kb.check(root) == []
    current, outdated = (root / "knowledge-base" / "INDEX.md").read_text(encoding="utf-8").split("## Outdated")
    assert "(models/access-om3.md)" not in current
    assert "(models/access-om3.md)" in outdated
    assert " · outdated: The 2.0 release changed its layout." in outdated


def git(*args: str | Path) -> str:
    command = ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *map(str, args)]
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout.strip()


def test_only_tracked_notebooks_need_a_page(root: Path) -> None:
    git("init", "--quiet", root)
    git("-C", root, "add", ".")
    write(root / "ACCESS-OM3" / "draft.ipynb", NOTEBOOK)
    assert kb.check(root) == []
    git("-C", root, "add", "ACCESS-OM3/draft.ipynb")
    assert "ACCESS-OM3/draft.ipynb: it has no study page" in problems(root)


def test_notebook_outside_a_model_fails(root: Path) -> None:
    git("init", "--quiet", root)
    write(root / "notes" / "draft.ipynb", NOTEBOOK)
    git("-C", root, "add", ".")
    assert "notes/draft.ipynb: a study notebook goes in the directory of its model" in problems(root)


def add_upstream(root: Path) -> None:
    """Makes an upstream repository with two commits, and pages for two of its notebooks at the first."""
    upstream = root / "upstream"
    for path in ("ACCESS-OM3/dev.ipynb", "ACCESS-OM3/gone.ipynb", "docs/example.ipynb"):
        write(upstream / path, NOTEBOOK)
    git("init", "--quiet", "--initial-branch=main", upstream)
    git("-C", upstream, "add", ".")
    git("-C", upstream, "commit", "--quiet", "-m", "First")
    first = git("-C", upstream, "rev-parse", "HEAD")
    write(upstream / "ACCESS-OM3" / "dev.ipynb", NOTEBOOK.replace("[]", '[{"cell_type": "code"}]'))
    write(upstream / "ACCESS-OM3" / "new.ipynb", NOTEBOOK)
    (upstream / "archived" / "ACCESS-OM3").mkdir(parents=True)
    git("-C", upstream, "mv", "ACCESS-OM3/gone.ipynb", "archived/ACCESS-OM3/gone.ipynb")
    git("-C", upstream, "add", ".")
    git("-C", upstream, "commit", "--quiet", "-m", "Second")

    source = upstream.as_uri()
    write(root / "knowledge-base" / "schema.yaml", schema(source))
    studies = root / "knowledge-base" / "studies" / "scaling" / "ACCESS-OM3"
    for name in ("dev", "gone"):
        text = EXTERNAL.replace(f"{SOURCE}/blob/{UPSTREAM}/ACCESS-OM3/dev", f"{source}/blob/{first}/ACCESS-OM3/{name}")
        # Quoted: YAML reads a commit such as 1123e3430635 as a number.
        write(studies / f"{name}.md", text.replace(f"revision: {UPSTREAM[:12]}", f'revision: "{first[:12]}"'))
    kb.write_index(root)
    assert kb.check(root) == []


def test_sources_reports_upstream_changes(root: Path) -> None:
    add_upstream(root)
    reported = "\n".join(kb.sources(root))
    assert "scaling/ACCESS-OM3/dev.md: its notebook changed upstream" in reported
    assert "scaling/ACCESS-OM3/gone.md: its notebook was archived as archived/ACCESS-OM3/gone.ipynb" in reported
    assert "scaling/ACCESS-OM3/new.md: scaling has a new notebook, ACCESS-OM3/new.ipynb" in reported
    assert "example" not in reported
    assert len(reported.splitlines()) == 3


def test_sources_skips_outdated_pages(root: Path) -> None:
    add_upstream(root)
    dev = "studies/scaling/ACCESS-OM3/dev.md"
    edit(root, "studies/scaling/ACCESS-OM3/gone.md", "progress:", f"superseded_by: {dev}\nprogress:")
    assert kb.check(root) == []
    reported = "\n".join(kb.sources(root))
    assert "gone.md" not in reported
    assert "dev.md: its notebook changed upstream" in reported
    assert len(reported.splitlines()) == 2
    edit(root, dev, "progress:", "outdated: Its configuration was retired.\nprogress:")
    assert kb.check(root) == []
    reported = "\n".join(kb.sources(root))
    assert "dev.md" not in reported
    assert "new.md: scaling has a new notebook" in reported
    assert len(reported.splitlines()) == 1


def test_sources_follows_only_the_notebook_of_each_page(root: Path) -> None:
    add_upstream(root)
    upstream = root / "upstream"
    sibling = f"{upstream.as_uri()}/blob/{git('-C', upstream, 'rev-parse', 'HEAD')}/ACCESS-OM3/new.ipynb"
    edit(root, "studies/scaling/ACCESS-OM3/dev.md", "evidence:\n", f"evidence:\n  - {sibling}\n")
    assert kb.check(root) == []
    reported = "\n".join(kb.sources(root))
    assert "dev.md: its notebook changed upstream" in reported
    assert "new.md: scaling has a new notebook" in reported
    assert len(reported.splitlines()) == 3


def test_sources_reports_a_repository_it_cannot_clone(root: Path) -> None:
    write(root / "knowledge-base" / "schema.yaml", schema((root / "nowhere").as_uri()))
    assert "knowledge-base/schema.yaml: could not clone file://" in "\n".join(kb.sources(root))
