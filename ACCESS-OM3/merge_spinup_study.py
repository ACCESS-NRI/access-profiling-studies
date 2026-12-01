"""Merges the spin-up of the CICE6 cores and block sizes study into the study of its experiments.

The study used to run with two managers: one for the spin-up and one for the experiments, each with directories of
its own. The notebook now runs both with one manager. This script moves what is on disk to that layout, so that the
manager of the notebook finds the spin-up and every experiment, and plans nothing that already exists:

- The spin-up becomes the next experiment of the study, labelled `{"stage": "spin-up"}`. Its archive is copied to the
  archive directory of the study, with its record updated. The spin-up study itself is left untouched.
- The experiments used to repeat their runs from the spin-up through control options, which the records do not hold.
  The notebook now gives `repeat` and `restart` as changes of the experiments, which are part of what identifies them,
  so they are added to every record, with the restart path the notebook computes.
- The history of the spin-up study is added to the study file, together with an entry for this merge.

Every file rewritten is first copied under `pre-merge-backup` in the directory of the study. Run it once without
arguments to see what it would do, and then with `--apply` to do it. Running it again completes a merge that was
stopped part way, and does nothing once the merge is complete.

It needs the version of access-profiling the notebook uses, from ACCESS-NRI/access-profiling#123 onwards.
"""

import argparse
import copy
import io
import json
import os
import shutil
import sys
import tarfile
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from access.profiling import PayuManager
from access.profiling.experiment import RECORD_FILENAME, read_archived_record, read_record, read_versioned
from access.profiling.manager import _STUDY_KEYS, STUDY_FILENAME, STUDY_VERSION
from access.profiling.models.om3 import OM3_MC_100KM
from access.profiling.payu_manager import _study_laboratory

# The directories of the notebook. The study holds work/ and archive/, and the spin-up spinup/work/ and spinup/archive/.
STUDY_DIR = Path("/g/data/tm70/mo1833/profiling/ACCESS-OM3/dev-MC_100km_jra_ryf-cice6_block_sizes")
LAB_DIR = Path("/scratch/tm70/mo1833/profiling/lab")

# As in the notebook
SPINUP_LABELS = {"stage": "spin-up"}
BLOCKS_LABEL = "blocks per rank"
MERGE_CALL = "merge_spinup_study.py"


def read_study(work_dir: Path, archive_dir: Path) -> dict:
    """Returns the study file of a study, from its working directory or else from the copy in its archive."""
    for directory in (work_dir, archive_dir):
        study_file = directory / STUDY_FILENAME
        if study_file.is_file():
            return read_versioned(study_file.read_text(), study_file, "study file", STUDY_VERSION, _STUDY_KEYS)
    raise FileNotFoundError(f"No {STUDY_FILENAME} in '{work_dir}' or '{archive_dir}'.")


def experiments(work_dir: Path, archive_dir: Path) -> dict[str, dict]:
    """Returns where each experiment of a study is recorded, as the manager finds them.

    Returns:
        dict[str, dict]: For each experiment, its record (from the archive where there is one) and the files that hold
            a record: "archive" and "work", each a Path or None.
    """
    found = {}
    for record_file in sorted(work_dir.glob(f"*/{RECORD_FILENAME}")):
        found[record_file.parent.name] = {"record": read_record(record_file), "work": record_file, "archive": None}
    for archive_file in sorted(archive_dir.glob("*.tar.gz")):
        name = archive_file.name.removesuffix(".tar.gz")
        record = read_archived_record(archive_file)
        if record is None:
            raise ValueError(f"The archive '{archive_file}' holds no record, so the manager cannot tell what it is.")
        entry = found.setdefault(name, {"work": None})
        entry.update(record=record, archive=archive_file)
    return found


def experiment_number(name: str) -> int | None:
    """Returns the number of an experiment named `exp-<digits>`, or None."""
    digits = name.removeprefix("exp-")
    return int(digits) if name.startswith("exp-") and digits.isdigit() else None


def old_restart_path(history: list[dict]) -> str | None:
    """Returns the restart path the experiments were generated with, from the control options of the history."""
    for entry in history:
        options = entry.get("engine", {}).get("control_options") or {}
        restart = options.get("config.yaml", {}).get("restart")
        if restart is not None:
            return restart
    return None


def backup(file: Path, study_dir: Path, dry_run: bool) -> None:
    """Copies a file under pre-merge-backup, keeping the copy made by an earlier run, which holds the original."""
    target = study_dir / "pre-merge-backup" / file.relative_to(study_dir)
    if dry_run or target.exists():
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(file, target)


def write_whole(path: Path, data: bytes, mode_from: Path | None = None) -> None:
    """Writes a file whole or not at all, through a hidden temporary file beside it."""
    partial = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        partial.write_bytes(data)
        if mode_from is not None:
            shutil.copymode(mode_from, partial)
        os.replace(partial, path)
    except BaseException:
        partial.unlink(missing_ok=True)
        raise


def rewrite_archive(source: Path, target: Path, record: dict) -> None:
    """Writes the archive `source` to `target` with another record, whole or not at all.

    The record is the first member of an archive, which is how the manager reads it without extracting the rest. Every
    other member is copied as it is.
    """
    partial = target.with_name(f".{target.name}.{os.getpid()}.tmp")
    try:
        with tarfile.open(source) as old, tarfile.open(partial, "w:gz") as new:
            members = old.getmembers()
            if not members or members[0].name != RECORD_FILENAME:
                raise ValueError(f"The first member of '{source}' is not its record.")
            data = json.dumps(record, indent=2).encode()
            info = copy.copy(members[0])
            info.size = len(data)
            new.addfile(info, io.BytesIO(data))
            for member in members[1:]:
                new.addfile(member, old.extractfile(member) if member.isfile() else None)
        shutil.copymode(source, partial)
        os.replace(partial, target)
    except BaseException:
        partial.unlink(missing_ok=True)
        raise


def update_record(entry: dict, record: dict, study_dir: Path, dry_run: bool) -> None:
    """Writes a record of an experiment wherever the experiment has one: in its archive and in its directory."""
    if entry["archive"] is not None:
        backup(entry["archive"], study_dir, dry_run)
        if not dry_run:
            rewrite_archive(entry["archive"], entry["archive"], record)
    if entry["work"] is not None:
        backup(entry["work"], study_dir, dry_run)
        if not dry_run:
            write_whole(entry["work"], (json.dumps(record, indent=2) + "\n").encode(), mode_from=entry["work"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--apply", action="store_true", help="Make the changes. Without it, only say what they are.")
    parser.add_argument("--study-dir", type=Path, default=STUDY_DIR, help=f"Study directory. Default: {STUDY_DIR}")
    parser.add_argument("--lab-dir", type=Path, default=LAB_DIR, help=f"lab_dir of the managers. Default: {LAB_DIR}")
    args = parser.parse_args()
    dry_run = not args.apply
    study_dir, lab_dir = args.study_dir, args.lab_dir
    work_dir, archive_dir = study_dir / "work", study_dir / "archive"
    spinup_work_dir, spinup_archive_dir = study_dir / "spinup" / "work", study_dir / "spinup" / "archive"
    if dry_run:
        print("Dry run: nothing is changed. Run again with --apply to make these changes.\n")

    study = read_study(work_dir, archive_dir)
    held = experiments(work_dir, archive_dir)
    merged = any(entry["call"] == MERGE_CALL for entry in study["history"])

    # The spin-up: already in the study if an earlier run copied it, and otherwise the one experiment of its own study
    in_study = [name for name, entry in held.items() if entry["record"]["labels"] == SPINUP_LABELS]
    if merged and not in_study:
        raise ValueError(f"The study file records the merge, but no experiment is labelled {SPINUP_LABELS}.")
    spinup_study = None if merged else read_study(spinup_work_dir, spinup_archive_dir)
    spinup_held = {} if merged else experiments(spinup_work_dir, spinup_archive_dir)
    if not merged and len(spinup_held) != 1:
        raise ValueError(f"The spin-up study should have one experiment, but it has {list(spinup_held)}.")
    (spinup_old_name,) = spinup_held or (None,)
    if in_study:
        (spinup_name,) = in_study
    else:
        spinup_name = f"exp-{max([study['last_number'], *filter(None, map(experiment_number, held))]) + 1:04d}"
        if (work_dir / spinup_name).exists() or (archive_dir / f"{spinup_name}.tar.gz").exists():
            raise FileExistsError(f"'{spinup_name}' is already taken in '{work_dir}' or '{archive_dir}'.")
    if spinup_old_name is None:
        print(f"Spin-up: already merged, as '{spinup_name}'.")
    else:
        print(f"Spin-up: '{spinup_old_name}' of {spinup_work_dir.parent} becomes '{spinup_name}'.")

    # The restart path the notebook gives the experiments
    laboratory = _study_laboratory(lab_dir, OM3_MC_100KM.model_type, work_dir)
    restart = str(laboratory / "archive" / spinup_name / "restart000")
    old_restart = old_restart_path(study["history"])
    print(f"Restart path of the experiments: {restart}")
    print(f"Restart path the runs used:      {old_restart}\n")

    # 1. Add repeat and restart to the changes of every experiment of a block size
    repeating, updated = [], []
    for name, entry in held.items():
        record = entry["record"]
        if name == spinup_name:
            continue
        if record["layout"] is None or BLOCKS_LABEL not in record["labels"]:
            print(f"  {name}: no layout or no '{BLOCKS_LABEL}' label, left as it is.")
            continue
        repeating.append(name)
        config = record["changes"].get("config.yaml", {})
        wanted = {"repeat": True, "restart": restart}
        if all(config.get(key) == value for key, value in wanted.items()):
            continue
        if any(key in config for key in wanted):
            raise ValueError(f"The record of '{name}' already has another repeat or restart: {config}.")
        record = copy.deepcopy(record)
        record["changes"]["config.yaml"] = {**config, **wanted}
        update_record(entry, record, study_dir, dry_run)
        updated.append(name)
    print(
        f"Experiments of a block size: {len(repeating)}. Given repeat and restart in their records now: "
        f"{len(updated)}{f' ({updated[0]} to {updated[-1]})' if updated else ''}."
    )

    # 2. Copy the spin-up into the study, with its new name and its label
    if in_study:
        print(f"The spin-up is already in the study, as '{spinup_name}'.")
    else:
        source = spinup_held[spinup_old_name]
        record = source["record"]
        if source["archive"] is None:
            raise ValueError(f"The spin-up '{spinup_old_name}' is not archived. Archive it before merging it.")
        if record["layout"] is not None or record["changes"] != {}:
            raise ValueError(f"The spin-up '{spinup_old_name}' is not the control as it is: {record}.")
        record = {**record, "path": spinup_name, "labels": SPINUP_LABELS}
        target = archive_dir / f"{spinup_name}.tar.gz"
        print(f"Spin-up archive: {source['archive']} -> {target}")
        if not dry_run:
            rewrite_archive(source["archive"], target, record)

    # 3. Make the restart path of the records lead to the restart files the runs used
    link = laboratory / "archive" / spinup_name
    if old_restart is not None and Path(old_restart).parent.is_dir() and link.parent.is_dir():
        if link.is_symlink() or link.exists():
            print(f"Laboratory link: {link} already exists.")
        else:
            print(f"Laboratory link: {link} -> {Path(old_restart).parent}")
            if not dry_run:
                link.symlink_to(Path(old_restart).parent)
    else:
        print(f"Laboratory link: not made, since '{old_restart}' or '{link.parent}' does not exist any more.")

    # 4. The study file: the history of the spin-up, renamed, and this merge
    if merged:
        print("The study file already records the merge.")
    else:
        history = copy.deepcopy(spinup_study["history"])
        for entry in history:
            entry["experiments"] = [spinup_name if name == spinup_old_name else name for name in entry["experiments"]]
        history.append(
            {
                "when": datetime.now(UTC).isoformat(timespec="seconds"),
                "call": MERGE_CALL,
                "access_profiling_version": version("access-profiling"),
                "manager": PayuManager.__name__,
                "application": study["history"][0]["application"],
                "control": None,
                "engine": {},
                "experiments": [spinup_name, *repeating],
                "note": (
                    f"The spin-up '{spinup_old_name}' of {spinup_work_dir.parent} became '{spinup_name}', labelled "
                    f"{SPINUP_LABELS}. Its history is the entries naming it. The other experiments repeat their runs "
                    f"from its restart files, which they were given as the control options {{'repeat': True, "
                    f"'restart': '{old_restart}'}}, and are now stated as their changes."
                ),
            }
        )
        study = {
            **study,
            "last_number": max(study["last_number"], experiment_number(spinup_name)),
            "history": sorted(study["history"] + history, key=lambda entry: entry["when"]),
        }
        for directory in (work_dir, archive_dir):
            study_file = directory / STUDY_FILENAME
            print(f"Study file: {study_file}")
            if not dry_run and directory.is_dir():
                if study_file.exists():
                    backup(study_file, study_dir, dry_run)
                write_whole(study_file, (json.dumps(study, indent=2, default=str) + "\n").encode())

    if dry_run:
        return 0

    # 5. Check that the manager of the notebook finds it all as the notebook expects
    manager = PayuManager(work_dir, archive_dir, OM3_MC_100KM, lab_dir=lab_dir)
    status = manager.status()
    (found,) = status.index[status["stage"] == "spin-up"]
    expected = {"repeat": True, "restart": str(manager.laboratory / "archive" / found / "restart000")}
    wrong = []
    for name, experiment in manager.experiments.items():
        config = experiment.changes["config.yaml"] if BLOCKS_LABEL in experiment.labels else expected
        if any(config.get(key) != value for key, value in expected.items()):
            wrong.append(name)
    if wrong:
        raise RuntimeError(f"These experiments do not repeat from '{expected['restart']}': {wrong}.")
    print(
        f"\nThe study has {len(manager.experiments)} experiments, with the spin-up '{found}'. Every experiment of a "
        f"block size repeats from {expected['restart']}."
    )
    print(status.groupby("status").size().to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
