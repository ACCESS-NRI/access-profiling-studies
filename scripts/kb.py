#!/usr/bin/env python3
# Copyright 2026 ACCESS-NRI and contributors. See the top-level COPYRIGHT file for details.
# SPDX-License-Identifier: Apache-2.0

"""Checks the knowledge base, writes its index, and compares its external studies with their sources.

    python scripts/kb.py check      # the rules of knowledge-base/README.md that a script can check
    python scripts/kb.py index      # write knowledge-base/INDEX.md
    python scripts/kb.py sources    # report the upstream notebooks that changed since their pages were written

Each command takes `--root`, the root of the repository, which defaults to the parent of `scripts/`. `check` and
`index` work offline. `sources` needs git and the network. A command that finds a problem prints one line for it,
`<path>: <problem>`, says how to fix it, and exits with status 1.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import re
import subprocess
import sys
import tempfile
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path

from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError

KB = "knowledge-base"
SCHEMA = "schema.yaml"
INDEX = "INDEX.md"
# Files of the knowledge base that are not pages.
NOT_PAGES = {"README.md", INDEX, "glossary.md"}
SKILL_LINKS = (".claude/skills", ".agents/skills")

FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)
KEBAB_FILE = re.compile(r"[a-z0-9]+(?:[.-][a-z0-9]+)*\.md")
SKILL_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
CONFIGURATION = re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*@[A-Za-z0-9_.+/-]+")
COMMIT = re.compile(r"[0-9a-f]{7,40}")
PIN = re.compile(r"(studies/.+\.md)@([0-9a-f]{12})")
URL = re.compile(r"[a-z][a-z0-9+.-]*://")
GITHUB_REF = re.compile(
    r"github\.com/[^/]+/[^/]+/(?:blob|tree|raw)/((?:refs/(?:heads|tags)/)?[^/?#]+)"
    r"|raw\.githubusercontent\.com/[^/]+/[^/]+/((?:refs/(?:heads|tags)/)?[^/?#]+)"
)
TAG_LIKE = re.compile(r"\d+\.\d+|^v\d+$")
# A link to lines of a file that GitHub renders, which shows the lines only in its code view, with `?plain=1`.
RENDERED_LINES = re.compile(r"github\.com/[^/]+/[^/]+/blob/[^?#]+\.(?:md|markdown|rst|adoc|org)(\?[^#]*)?#L\d", re.I)
# A link target, inline or as a reference definition.
LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)|^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s|$)", re.M)
FENCE = re.compile(r"^(```|~~~).*?^\1", re.S | re.M)
# A code span ends within its paragraph, so that a stray backtick hides no more than the rest of its paragraph.
CODE_SPAN = re.compile(r"(`+)[^`](?:(?!\n[ \t]*\n).)*?\1", re.S)
COMMENT = re.compile(r"<!--.*?-->", re.S)

ROOT_DEFAULT = Path(__file__).resolve().parent.parent


@dataclass
class Page:
    """A page of the knowledge base: a Markdown file with YAML frontmatter, in the directory of its type."""

    path: Path
    rel: str
    kind: str
    meta: dict
    title: str

    @property
    def evidence(self) -> list:
        value = self.meta.get("evidence")
        return value if isinstance(value, list) else []

    @property
    def versions(self) -> list:
        value = self.meta.get("obtained_with")
        return value if isinstance(value, list) else []

    def has_person(self) -> bool:
        return any(isinstance(entry, dict) and "person" in entry for entry in self.evidence)


@dataclass
class Problems:
    """The problems found, as `<path>: <problem>` lines, with paths relative to the root of the repository."""

    root: Path
    lines: list[str] = field(default_factory=list)

    def add(self, path: Path, message: str) -> None:
        try:
            shown = path.relative_to(self.root).as_posix()
        except ValueError:
            shown = str(path)
        self.lines.append(f"{shown}: {message}")


@dataclass
class KnowledgeBase:
    """The pages of the knowledge base, with its schema."""

    root: Path
    schema: dict
    pages: dict[str, Page]

    @property
    def directory(self) -> Path:
        return self.root / KB

    def vocabulary(self, name: str) -> list[str]:
        return list(self.schema.get("vocabularies", {}).get(name, []))

    def external_sources(self) -> dict:
        return dict(self.schema.get("external_sources") or {})


def _yaml() -> YAML:
    return YAML(typ="safe", pure=True)


def load_schema(root: Path) -> dict:
    """Reads the schema of the knowledge base."""
    return _yaml().load((root / KB / SCHEMA).read_text(encoding="utf-8")) or {}


def _title(body: str) -> str | None:
    for line in body.splitlines():
        if line.strip():
            return line[2:].strip() if line.startswith("# ") else None
    return None


def read_page(path: Path, rel: str, problems: Problems) -> Page | None:
    """Reads a page, or adds a problem and returns None where its frontmatter or title can't be read."""
    text = path.read_text(encoding="utf-8")
    match = FRONTMATTER.match(text)
    if match is None:
        problems.add(path, "no frontmatter. Start the page with its fields between two `---` lines, as in templates/.")
        return None
    try:
        meta = _yaml().load(match.group(1)) or {}
    except YAMLError as error:
        problems.add(path, f"the frontmatter is not valid YAML: {str(error).splitlines()[0]}")
        return None
    if not isinstance(meta, dict):
        problems.add(path, "the frontmatter must be a set of `field: value` lines.")
        return None
    title = _title(text[match.end() :])
    if title is None:
        problems.add(path, "the first line after the frontmatter must be the title, as `# Title`.")
        return None
    return Page(path=path, rel=rel, kind=rel.split("/", 1)[0], meta=meta, title=title)


def page_files(root: Path) -> list[tuple[Path, str]]:
    """Returns the Markdown files of the knowledge base that are pages or should be, with their relative paths."""
    directory = root / KB
    files = []
    for path in sorted(directory.rglob("*.md")):
        rel = path.relative_to(directory).as_posix()
        if rel in NOT_PAGES or rel.startswith("templates/"):
            continue
        files.append((path, rel))
    return files


def load(root: Path, problems: Problems) -> KnowledgeBase:
    """Reads the schema and the pages of the knowledge base, adding a problem for each page that can't be read."""
    schema = load_schema(root)
    pages = {}
    types = schema.get("page_types", {})
    for path, rel in page_files(root):
        if "/" not in rel or rel.split("/", 1)[0] not in types:
            problems.add(path, f"not in the directory of a page type. Move it into one of: {', '.join(types)}.")
            continue
        page = read_page(path, rel, problems)
        if page is not None:
            pages[rel] = page
    return KnowledgeBase(root=root, schema=schema, pages=pages)


# Checks of a single page.


def _is_date(value: object) -> bool:
    if isinstance(value, dt.date):
        return True
    if isinstance(value, str):
        try:
            dt.date.fromisoformat(value)
        except ValueError:
            return False
        return True
    return False


def check_fields(kb: KnowledgeBase, page: Page, problems: Problems) -> None:
    """Checks that the page has the fields its type requires, and no others."""
    required = list(kb.schema["page_types"][page.kind])
    if page.kind == "studies" and page.meta.get("progress") == "complete":
        required += ["obtained_with", "date"]  # and `revision`, which check_study asks for with its value
    for name in required:
        if page.meta.get(name) in (None, "", []):
            problems.add(page.path, f"`{name}` is missing. A page in {page.kind}/ needs it: see templates/.")
    allowed = set(required) | set(kb.schema.get("optional_fields", [])) | {"progress", "confidence"}
    for name in page.meta:
        if name not in allowed:
            problems.add(page.path, f"`{name}` is not a field of the knowledge base. Check its spelling in README.md.")
    for name in ("progress", "confidence"):
        if name in page.meta and name not in kb.schema["page_types"][page.kind]:
            problems.add(
                page.path, f"`{name}` belongs to the pages of {'studies' if name == 'progress' else 'findings'}."
            )


def check_values(kb: KnowledgeBase, page: Page, problems: Problems) -> None:
    """Checks the summary, the reason a page is outdated, the enumerations, the terms and the dates of the page."""
    summary = page.meta.get("summary")
    if summary is not None and (not isinstance(summary, str) or "\n" in summary.strip() or len(summary) > 160):
        problems.add(page.path, "`summary` must be one line of at most 160 characters.")
    outdated = page.meta.get("outdated")
    if "outdated" in page.meta and (
        not isinstance(outdated, str) or not outdated.strip() or "\n" in outdated.strip() or len(outdated) > 160
    ):
        problems.add(
            page.path,
            "`outdated` says why the page no longer describes the current versions, in one line of at most "
            "160 characters.",
        )
    for name, values in kb.schema.get("enumerations", {}).items():
        if name in page.meta and page.meta[name] not in values:
            problems.add(page.path, f"`{name}: {page.meta[name]}` is not one of: {', '.join(values)}.")
    for name in ("models", "components", "platforms", "tags"):
        value = page.meta.get(name, [])
        if not isinstance(value, list):
            problems.add(page.path, f"`{name}` must be a list, such as `{name}: [a, b]`.")
            continue
        for term in value:
            if term not in kb.vocabulary(name):
                problems.add(page.path, f"`{term}` is not one of the {name} of schema.yaml. Use one, or add it there.")
    if "date" in page.meta and not _is_date(page.meta["date"]):
        problems.add(page.path, "`date` must be a date, written YYYY-MM-DD.")


def _ref(configuration: str) -> str:
    return configuration.rsplit("@", 1)[-1]


def _is_unknown(entry: dict) -> bool:
    return entry.get("model_version") == "unknown" or str(entry.get("configuration", "")).split("@")[-1] == "unknown"


def _check_version(page: Page, entry: dict, problems: Problems) -> None:
    for key in entry:
        if key not in ("configuration", "branch", "model_version", "note"):
            problems.add(
                page.path, f"`{key}` is not a key of `obtained_with`: use configuration, branch, model_version or note."
            )
    configuration = entry.get("configuration")
    if not isinstance(configuration, str) or not (configuration == "unknown" or CONFIGURATION.fullmatch(configuration)):
        problems.add(
            page.path,
            f"`configuration: {configuration}` must be written owner/repository@tag or owner/repository@commit.",
        )
    elif "branch" in entry and not COMMIT.fullmatch(_ref(configuration)):
        problems.add(
            page.path, f"`branch` is only for a commit of an untagged branch, and `{configuration}` is not a commit."
        )
    if not isinstance(entry.get("model_version"), str) or not entry["model_version"].strip():
        problems.add(
            page.path, f"the entry for `{configuration}` needs a `model_version`, such as access-om3/2025.08.001."
        )


def check_versions(page: Page, problems: Problems) -> None:
    """Checks the entries of `obtained_with`."""
    if "obtained_with" in page.meta and not isinstance(page.meta["obtained_with"], list):
        problems.add(page.path, "`obtained_with` must be a list of entries, each with a `configuration`.")
        return
    for entry in page.versions:
        if isinstance(entry, dict):
            _check_version(page, entry, problems)
        else:
            problems.add(page.path, "each entry of `obtained_with` needs `configuration:` and `model_version:`.")


def non_permalink(url: str) -> str | None:
    """Returns the branch a GitHub file link names, or None if it names a commit or a tag, or is no file link."""
    match = GITHUB_REF.search(url)
    if match is None:
        return None
    ref = match.group(1) or match.group(2)
    if ref.startswith("refs/tags/"):
        return None
    ref = ref.removeprefix("refs/heads/")
    if COMMIT.fullmatch(ref) or TAG_LIKE.search(ref):
        return None
    return ref


def hides_lines(url: str) -> bool:
    """Returns whether a link to lines of a file that GitHub renders, such as Markdown, lacks `?plain=1`."""
    match = RENDERED_LINES.search(url)
    return match is not None and "plain=1" not in (match.group(1) or "")


def _check_person(page: Page, entry: dict, problems: Problems) -> None:
    for key in ("person", "date", "how"):
        if not entry.get(key):
            problems.add(page.path, f"the evidence of `person: {entry.get('person')}` needs `{key}:` too.")
    if entry.get("date") and not _is_date(entry["date"]):
        problems.add(page.path, f"the date of `person: {entry.get('person')}` must be written YYYY-MM-DD.")
    for key in entry:
        if key not in ("person", "date", "how"):
            problems.add(page.path, f"`{key}` is not a key of a person's evidence: use person, date and how.")


def _check_evidence_string(kb: KnowledgeBase, page: Page, entry: str, problems: Problems) -> None:
    if URL.match(entry):
        branch = non_permalink(entry)
        if branch is not None:
            problems.add(
                page.path, f"{entry} links the branch `{branch}`. Link a commit or a tag (a permalink) instead."
            )
    elif PIN.fullmatch(entry):
        target = PIN.fullmatch(entry).group(1)
        if target not in kb.pages or kb.pages[target].kind != "studies":
            problems.add(page.path, f"`{entry}` pins `{target}`, which is not a study page.")
    elif "@" in entry and entry.startswith("studies/"):
        problems.add(page.path, f"`{entry}` must pin a study as studies/<path>.md@<the 12 characters of its revision>.")
    elif not (kb.root / entry).exists() or not (kb.root / entry).resolve().is_relative_to(kb.root.resolve()):
        problems.add(page.path, f"the evidence `{entry}` is not a link, a pinned study, or a path in the repository.")


def check_evidence(kb: KnowledgeBase, page: Page, problems: Problems) -> None:
    """Checks that each entry of `evidence` takes one of the four forms of README.md."""
    if "evidence" in page.meta and not isinstance(page.meta["evidence"], list):
        problems.add(page.path, "`evidence` must be a list.")
        return
    for entry in page.evidence:
        if isinstance(entry, dict) and "person" in entry:
            _check_person(page, entry, problems)
        elif isinstance(entry, str):
            _check_evidence_string(kb, page, entry, problems)
        else:
            problems.add(page.path, f"`{entry}` is not evidence: see the four forms in README.md.")


def _pinned_studies(kb: KnowledgeBase, page: Page) -> list[Page]:
    studies = []
    for entry in page.evidence:
        match = PIN.fullmatch(entry) if isinstance(entry, str) else None
        if match and match.group(1) in kb.pages:
            studies.append(kb.pages[match.group(1)])
    return studies


def check_unknown(kb: KnowledgeBase, page: Page, problems: Problems) -> None:
    """Checks that `unknown` versions come from a person, or from an external study's source with a note."""
    unknown = [entry for entry in page.versions if isinstance(entry, dict) and _is_unknown(entry)]
    if not unknown:
        return
    if page.has_person() or any(study.has_person() for study in _pinned_studies(kb, page)):
        if page.kind == "findings" and page.meta.get("confidence") != "low":
            problems.add(page.path, "a finding with an `unknown` version has `low` confidence.")
        return
    if study_source(kb, page)[0] == "external":
        for entry in unknown:
            if not entry.get("note"):
                problems.add(
                    page.path, "an `unknown` version needs a `note:` that says what the source does not state."
                )
        return
    problems.add(page.path, "a version may be `unknown` only with a `person:` entry in the evidence. Find the version.")


def check_name(page: Page, problems: Problems) -> None:
    """Checks that the file name is lowercase kebab-case, except for study pages, which mirror their notebooks."""
    if page.kind != "studies" and not KEBAB_FILE.fullmatch(page.path.name):
        problems.add(page.path, "the file name must be lowercase kebab-case, such as `coupled-load-balance.md`.")


def is_outdated(page: Page) -> bool:
    """Returns whether the page no longer describes the current versions: it says why, or another page replaces it."""
    return bool(page.meta.get("outdated")) or bool(page.meta.get("superseded_by"))


def check_superseded(kb: KnowledgeBase, page: Page, problems: Problems) -> None:
    """Checks that only a study or a finding is superseded, and by another page of its kind."""
    target = page.meta.get("superseded_by")
    if target is None:
        return
    if page.kind not in ("studies", "findings"):
        problems.add(page.path, "only studies and findings are superseded. Set `outdated:` to say why instead.")
    elif not isinstance(target, str) or target not in kb.pages:
        problems.add(
            page.path, f"`superseded_by: {target}` is not a page. Give its path, such as {page.kind}/<name>.md."
        )
    elif target == page.rel or kb.pages[target].kind != page.kind:
        problems.add(page.path, f"`superseded_by: {target}` must be another page of {page.kind}/.")


# Studies, their notebooks and their revisions.


def study_source(kb: KnowledgeBase, page: Page) -> tuple[str, str]:
    """Returns ("own", <model>) or ("external", <source>) for a study page, or ("", "") for anything else."""
    parts = page.rel.split("/")
    if page.kind != "studies" or len(parts) < 3:
        return ("", "")
    if parts[1] in kb.vocabulary("models"):
        return ("own", parts[1])
    if parts[1] in kb.external_sources():
        return ("external", parts[1])
    return ("", "")


def notebook_hash(path: Path) -> str:
    """Returns the revision of a notebook of this repository: the first 12 characters of its SHA-256."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def _check_own_study(kb: KnowledgeBase, page: Page, problems: Problems) -> None:
    notebook = page.rel.split("/", 1)[1][: -len(".md")] + ".ipynb"
    path = kb.root / notebook
    if not path.exists():
        problems.add(page.path, f"its notebook {notebook} does not exist. Every study has one, beside its page.")
        return
    if notebook not in page.evidence:
        problems.add(page.path, f"`evidence` must include its notebook, `{notebook}`.")
    revision, current = page.meta.get("revision"), notebook_hash(path)
    if page.meta.get("progress") != "complete":
        return
    if not revision:
        problems.add(
            page.path, f'`revision` is missing. Its notebook is at `revision: "{current}"`, if the page describes it.'
        )
    elif revision != current:
        problems.add(
            page.path,
            f"`revision: {revision}`, but the notebook is now at {current}. If it was revised, update the page (the "
            "revise-study task guide) and set that revision; while the revision is under way, set `progress: running`.",
        )


def own_permalinks(kb: KnowledgeBase, page: Page, source: str) -> tuple[str, list[str]]:
    """Returns the notebook of an external study page, and the commits of the permalinks to it in its evidence."""
    repository = kb.external_sources()[source]["repository"].rstrip("/")
    notebook = page.rel.split("/", 2)[2][: -len(".md")] + ".ipynb"
    pattern = re.compile(re.escape(repository) + r"/blob/([0-9a-f]{12,40})/" + re.escape(notebook))
    commits = [m.group(1) for entry in page.evidence if isinstance(entry, str) for m in [pattern.fullmatch(entry)] if m]
    return notebook, commits


def _check_external_study(kb: KnowledgeBase, page: Page, source: str, problems: Problems) -> None:
    notebook, commits = own_permalinks(kb, page, source)
    if not commits:
        repository = kb.external_sources()[source]["repository"].rstrip("/")
        problems.add(page.path, f"`evidence` must include the permalink {repository}/blob/<commit>/{notebook}.")
        return
    if len(commits) > 1:
        problems.add(
            page.path,
            f"`evidence` has {len(commits)} permalinks to {notebook}. Keep the one of the revision the page describes; "
            'the earlier ones go under "Revisions" (revise-study).',
        )
    revision = page.meta.get("revision")
    if page.meta.get("progress") == "complete" and not revision:
        problems.add(
            page.path, f'`revision` is missing. Set `revision: "{commits[0][:12]}"`, the commit of its permalink.'
        )
    elif revision and revision != commits[0][:12]:
        problems.add(page.path, f"`revision: {revision}` must be the commit of its permalink, {commits[0][:12]}.")


def check_study(kb: KnowledgeBase, page: Page, problems: Problems) -> None:
    """Checks a study page against its notebook."""
    kind, name = study_source(kb, page)
    if kind == "own":
        _check_own_study(kb, page, problems)
    elif kind == "external":
        _check_external_study(kb, page, name, problems)
    else:
        problems.add(
            page.path,
            "a study page sits under studies/<model>/ for a notebook of this repository, or under "
            "studies/<source>/ for a source of schema.yaml.",
        )
    revision = page.meta.get("revision")
    if revision is not None and not (isinstance(revision, str) and re.fullmatch(r"[0-9a-f]{12}", revision)):
        problems.add(
            page.path, "`revision` must be 12 lowercase hexadecimal characters, quoted if YAML would read a number."
        )


def tracked_notebooks(root: Path) -> list[str] | None:
    """Returns the notebooks that git tracks in the repository, or None if it is not a git repository."""
    try:
        listed = _git("-C", root, "ls-files", "-z", "--", "*.ipynb")
    except (OSError, subprocess.CalledProcessError):
        return None
    return sorted(name for name in listed.split("\0") if name)


def check_notebooks(kb: KnowledgeBase, problems: Problems) -> None:
    """Checks that each notebook of this repository is in the directory of a model, and has its study page.

    In a git repository only the notebooks it tracks count, so that a notebook still being written does not fail
    every commit: pre-commit leaves untracked files in place.
    """
    models = kb.vocabulary("models")
    notebooks = tracked_notebooks(kb.root)
    if notebooks is None:
        found = [path for model in models if (kb.root / model).is_dir() for path in (kb.root / model).rglob("*.ipynb")]
        notebooks = sorted(path.relative_to(kb.root).as_posix() for path in found)
    for notebook in notebooks:
        path = kb.root / notebook
        if ".ipynb_checkpoints" in path.parts:
            continue
        if notebook.split("/", 1)[0] not in models:
            problems.add(path, "a study notebook goes in the directory of its model, <Model>/, a model of schema.yaml.")
            continue
        rel = "studies/" + notebook[: -len(".ipynb")] + ".md"
        if rel not in kb.pages:
            problems.add(path, f"it has no study page. Write {KB}/{rel} from templates/study.md.")


def check_pins(kb: KnowledgeBase, page: Page, problems: Problems) -> None:
    """Checks that a finding that is not outdated is pinned to the current revision of each study it cites.

    While a study's revision is under way (`progress: running`), its findings wait for it, so that the study and
    each finding can be committed on their own.
    """
    if page.kind != "findings" or is_outdated(page):
        return
    for entry in page.evidence:
        match = PIN.fullmatch(entry) if isinstance(entry, str) else None
        if not match or match.group(1) not in kb.pages:
            continue
        study = kb.pages[match.group(1)]
        if study.meta.get("progress") == "running":
            continue
        current = study.meta.get("revision")
        if current != match.group(2):
            problems.add(
                page.path,
                f"it is pinned to {match.group(1)}@{match.group(2)}, but that study is now at revision {current}. "
                "Check the finding against the new revision, then pin it again (adding the new versions to "
                "`obtained_with`), supersede it, or set `outdated:` to say why. While its findings are checked, the "
                "study can stay at `progress: running`.",
            )


# Links, the index and the skills.


def _strip_code(text: str) -> str:
    return CODE_SPAN.sub("", FENCE.sub("", COMMENT.sub("", text)))


def link_files(root: Path) -> list[Path]:
    """Returns the Markdown files whose links are checked."""
    files = [path for path, _ in page_files(root)]
    files += [root / KB / name for name in sorted(NOT_PAGES) if (root / KB / name).exists()]
    files += [root / name for name in ("README.md", "AGENTS.md", "CLAUDE.md") if (root / name).exists()]
    if (root / "skills").is_dir():
        files += sorted((root / "skills").glob("*/*.md"))
    return files


def check_links(root: Path, problems: Problems) -> None:
    """Checks that relative links lead to files that exist, and that links of the knowledge base are permalinks."""
    for path in link_files(root):
        in_kb = path.is_relative_to(root / KB)
        for match in LINK.finditer(_strip_code(path.read_text(encoding="utf-8"))):
            target = match.group(1) or match.group(2)
            if URL.match(target) or target.startswith("mailto:"):
                branch = non_permalink(target) if in_kb else None
                if branch is not None:
                    problems.add(path, f"{target} links the branch `{branch}`. Link a commit or a tag instead.")
                if in_kb and hides_lines(target):
                    problems.add(path, f"{target} links lines that GitHub does not show. Add `?plain=1` before `#L`.")
                continue
            local = urllib.parse.unquote(target.split("#", 1)[0].split("?", 1)[0])
            # GitHub resolves a link that starts with / from the root of the repository.
            base = root if local.startswith("/") else path.parent
            if local and not (base / local.lstrip("/")).exists():
                problems.add(path, f"the link to `{target}` leads nowhere.")


def _format_version(entry: dict) -> str:
    configuration = str(entry.get("configuration", ""))
    name, _, ref = configuration.rpartition("@")
    if COMMIT.fullmatch(ref):
        configuration = f"{name}@{ref[:12]}"
    branch = f" ({entry['branch']})" if entry.get("branch") else ""
    return f"{configuration}{branch}, {entry.get('model_version', '')}"


def index_line(page: Page) -> str:
    """Returns the line of a page in the index."""
    state = []
    if page.kind == "studies":
        state.append(str(page.meta.get("progress")))
    if page.kind == "findings":
        state.append(f"{page.meta.get('confidence')} confidence")
    if page.meta.get("date"):
        state.append(str(page.meta["date"]))
    line = f"- [{page.title}]({page.rel}): {str(page.meta.get('summary', '')).strip()}"
    if state:
        line += f" ({', '.join(state)})"
    if page.kind in ("studies", "findings") and page.versions:
        line += " · versions: " + "; ".join(_format_version(e) for e in page.versions if isinstance(e, dict))
    terms = [str(t) for name in ("models", "components", "platforms", "tags") for t in page.meta.get(name) or []]
    if terms:
        line += " · applies to: " + ", ".join(terms)
    if page.meta.get("superseded_by"):
        line += f" · superseded by {page.meta['superseded_by']}"
    if page.meta.get("outdated"):
        line += f" · outdated: {str(page.meta['outdated']).strip()}"
    return line


def _section(lines: list[str], heading: str, pages: list[Page]) -> None:
    lines += ["", heading, ""]
    lines += [index_line(page) for page in sorted(pages, key=lambda p: p.rel)] or ["None yet."]


def index_text(kb: KnowledgeBase) -> str:
    """Returns the text of INDEX.md, which depends only on the pages."""
    current = [p for p in kb.pages.values() if not is_outdated(p)]
    lines = [
        "# Index",
        "",
        "<!-- Generated by `python scripts/kb.py index`: edit the pages, not this file. -->",
        "",
        "Every page of the knowledge base, one line each: its title and summary; in brackets, a study's progress, a "
        "finding's confidence and the date; the versions it was obtained with; and what it applies to. Outdated "
        "pages are listed last, with why. On `main` every page has been reviewed; on a branch, the pages it changes "
        "are drafts until it merges. [README.md](README.md) explains the conventions.",
    ]
    names = {"models": "Models", "components": "Components", "platforms": "Platforms", "tools": "Tools"}
    names |= {"methodology": "Methodology", "optimisation": "Optimisation", "studies": "Studies"}
    for kind, name in names.items():
        _section(lines, f"## {name}", [p for p in current if p.kind == kind])
    lines += ["", "## Findings"]
    findings = [p for p in current if p.kind == "findings"]
    for model in kb.vocabulary("models"):
        _section(lines, f"### Findings: {model}", [p for p in findings if model in (p.meta.get("models") or [])])
    _section(lines, "### Findings: any model", [p for p in findings if not p.meta.get("models")])
    _section(lines, "## Outdated", [p for p in kb.pages.values() if is_outdated(p)])
    return "\n".join(lines) + "\n"


def check_index(kb: KnowledgeBase, problems: Problems) -> None:
    """Checks that INDEX.md is the one the pages give."""
    path = kb.directory / INDEX
    if not path.exists() or path.read_text(encoding="utf-8") != index_text(kb):
        problems.add(path, "it is out of date. Run `python scripts/kb.py index` and commit the result.")


def _skill_meta(path: Path) -> object:
    match = FRONTMATTER.match(path.read_text(encoding="utf-8"))
    try:
        return _yaml().load(match.group(1)) if match else None
    except YAMLError:
        return None


def check_skills(root: Path, problems: Problems) -> None:
    """Checks the task guides in skills/ and the links that let agents find them."""
    skills = root / "skills"
    if not skills.is_dir():
        return
    for directory in sorted(p for p in skills.iterdir() if p.is_dir()):
        path = directory / "SKILL.md"
        if not path.exists():
            problems.add(directory, "a task guide is a directory with a SKILL.md.")
            continue
        meta = _skill_meta(path)
        if not isinstance(meta, dict):
            problems.add(path, "it needs frontmatter with `name` and `description`.")
            continue
        name, description = meta.get("name"), meta.get("description")
        if name != directory.name or not SKILL_NAME.fullmatch(str(name)) or len(str(name)) > 64:
            problems.add(
                path, f"`name` must be the name of its directory, `{directory.name}`, in lowercase kebab-case."
            )
        if not isinstance(description, str) or not 1 <= len(description) <= 1024:
            problems.add(path, "`description` must be text of 1 to 1024 characters.")
    for link in SKILL_LINKS:
        path = root / link
        if not path.is_symlink() or path.resolve() != skills.resolve():
            problems.add(path, "it must be a symbolic link to ../skills, so that agents find the task guides.")


def check(root: Path) -> list[str]:
    """Returns the problems of the knowledge base, as `<path>: <problem>` lines."""
    problems = Problems(root)
    kb = load(root, problems)
    for page in kb.pages.values():
        check_fields(kb, page, problems)
        check_values(kb, page, problems)
        check_versions(page, problems)
        check_evidence(kb, page, problems)
        check_unknown(kb, page, problems)
        check_name(page, problems)
        check_superseded(kb, page, problems)
        check_pins(kb, page, problems)
        if page.kind == "studies":
            check_study(kb, page, problems)
    check_notebooks(kb, problems)
    check_links(root, problems)
    check_index(kb, problems)
    check_skills(root, problems)
    return problems.lines


def write_index(root: Path) -> list[str]:
    """Writes INDEX.md, and returns the problems of the pages it could not read."""
    problems = Problems(root)
    kb = load(root, problems)
    (kb.directory / INDEX).write_text(index_text(kb), encoding="utf-8")
    return problems.lines


# The external sources.


def _glob(pattern: str) -> re.Pattern:
    expression = ""
    for token in re.split(r"(\*\*/|\*\*|\*|\?)", pattern):
        expression += {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*", "?": "[^/]"}.get(token, re.escape(token))
    return re.compile(expression)


def _git(*args: str | Path) -> str:
    result = subprocess.run(["git", *map(str, args)], capture_output=True, text=True, check=True)
    return result.stdout


def _blobs(repository: Path, commit: str) -> dict[str, str] | None:
    """Returns the blob of each file at a commit, by path, or None if the repository does not have the commit."""
    try:
        entries = _git("-C", repository, "ls-tree", "-r", "-z", commit).split("\0")
    except subprocess.CalledProcessError:
        return None
    return {entry.split("\t", 1)[1]: entry.split()[2] for entry in entries if entry}


def _archived(paths: dict[str, str], notebook: str) -> str | None:
    """Returns the path under archived/ that most likely holds a notebook that left its place, or None."""
    parts = notebook.split("/")
    for start in range(len(parts)):
        tail = "/" + "/".join(parts[start:])
        moved = sorted(p for p in paths if p.startswith("archived/") and p.endswith(tail))
        if moved:
            return moved[0]
    return None


def _pinned(kb: KnowledgeBase, source: str, include_outdated: bool = True) -> dict[str, tuple[Page, str]]:
    """Returns the notebooks of a source that have study pages, with their pages and pinned commits.

    A page pins its own notebook only, at the permalink that `check` takes for its revision: a permalink to another
    notebook, cited as evidence, does not make it that notebook's page.
    """
    pinned = {}
    for page in kb.pages.values():
        if study_source(kb, page) != ("external", source) or (is_outdated(page) and not include_outdated):
            continue
        notebook, commits = own_permalinks(kb, page, source)
        if commits:
            pinned[notebook] = (page, commits[0])
    return pinned


def _report_pinned(kb: KnowledgeBase, source: str, clone: Path, head: str, problems: Problems) -> None:
    """Reports the pinned notebooks of a source that changed, moved or disappeared since their commits.

    Outdated pages are left out: they keep the record of what their versions gave, whatever became of their notebooks.
    """
    current = _blobs(clone, head)
    for notebook, (page, commit) in sorted(_pinned(kb, source, include_outdated=False).items()):
        then = _blobs(clone, commit)
        if then is None:
            problems.add(
                page.path, f"its pinned commit {commit[:12]} is not in {source}. Pin a commit of that repository."
            )
        elif notebook not in current:
            moved = _archived(current, notebook)
            where = f"archived as {moved}" if moved else "removed"
            problems.add(
                page.path,
                f"its notebook was {where} upstream, at {head[:12]}. "
                "Supersede the study, or mark it outdated (revise-study).",
            )
        elif current[notebook] != then.get(notebook):
            problems.add(
                page.path,
                f"its notebook changed upstream since {commit[:12]}, at {head[:12]}. Update the page (revise-study).",
            )


def _report_new(kb: KnowledgeBase, source: str, clone: Path, head: str, problems: Problems) -> None:
    """Reports the notebooks of a source that should have a study page and do not."""
    spec = kb.external_sources()[source]
    include = [_glob(p) for p in spec.get("include", ["**/*.ipynb"])]
    exclude = [_glob(p) for p in spec.get("exclude", [])]
    known = _pinned(kb, source)
    for notebook in sorted(_blobs(clone, head) or {}):
        wanted = any(p.fullmatch(notebook) for p in include) and not any(p.fullmatch(notebook) for p in exclude)
        if wanted and notebook not in known:
            rel = f"{KB}/studies/{source}/{notebook[: -len('.ipynb')]}.md"
            problems.add(kb.root / rel, f"{source} has a new notebook, {notebook}, at {head[:12]}, with no study page.")


def sources(root: Path) -> list[str]:
    """Returns the changes upstream that the external study pages do not reflect yet."""
    problems = Problems(root)
    kb = load(root, problems)
    for source, spec in kb.external_sources().items():
        with tempfile.TemporaryDirectory() as tmp:
            clone = Path(tmp) / "source"
            try:
                _git("clone", "--quiet", "--filter=blob:none", "--no-checkout", spec["repository"], clone)
            except subprocess.CalledProcessError as error:
                problems.add(kb.directory / SCHEMA, f"could not clone {spec['repository']}: {error.stderr.strip()}")
                continue
            head = _git("-C", clone, "rev-parse", "HEAD").strip()
            _report_pinned(kb, source, clone, head, problems)
            _report_new(kb, source, clone, head, problems)
    return problems.lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["check", "index", "sources"])
    parser.add_argument("--root", type=Path, default=ROOT_DEFAULT, help="the root of the repository")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    index = root / KB / INDEX
    before = index.read_text(encoding="utf-8") if args.command == "index" and index.exists() else None
    commands = {"check": check, "index": write_index, "sources": sources}
    lines = commands[args.command](root)
    for line in lines:
        print(line)
    if args.command == "index" and index.read_text(encoding="utf-8") != before:
        print(f"{KB}/{INDEX} was out of date, and is now regenerated: add it to your commit.")
    if args.command == "check" and not lines:
        print("The knowledge base passes every check.")
    return 1 if lines else 0


if __name__ == "__main__":
    sys.exit(main())
