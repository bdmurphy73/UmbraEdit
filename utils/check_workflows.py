"""
UmbraEdit - Workflow Checks
============================

This file is a part of UmbraEdit.

Copyright (C) 2026 B.D. Murphy and UmbraEdit contributors.

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful, but
WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program. If not, see <https://www.gnu.org/licenses/>.
"""  # noqa

from __future__ import annotations

import itertools
import re
import sys

from functools import partial
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:  # pragma: no cover
    # PyYAML is an optional dependency, and is not available in all
    # environments. The checks cannot run when it is missing.
    yaml = None  # type: ignore[assignment]

ROOT_DIR = Path(__file__).resolve().parent.parent
WORKFLOW_DIR = ROOT_DIR / ".github" / "workflows"


def _buildStrictLoader() -> Any:
    """Build a YAML loader that rejects duplicate mapping keys."""
    if yaml is None:
        return None

    class StrictLoader(yaml.SafeLoader):
        """A YAML loader that rejects duplicate mapping keys."""

    def _construct_mapping(loader: Any, node: Any) -> dict:
        """Construct a mapping and fail on duplicate keys."""
        mapping: dict = {}
        for keyNode, valueNode in node.value:
            key = loader.construct_object(keyNode, deep=True)
            if key in mapping:
                raise yaml.constructor.ConstructorError(
                    "while constructing a mapping",
                    node.start_mark,
                    f"found duplicate key {key!r}",
                    keyNode.start_mark,
                )
            mapping[key] = loader.construct_object(valueNode, deep=True)
        return mapping

    StrictLoader.add_constructor(
        yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
        _construct_mapping,
    )
    return StrictLoader


STRICT_LOADER = _buildStrictLoader() if yaml is not None else None

# The macOS runner images. The public pools hold about three jobs at a
# time. A job that cannot be given a runner is cancelled after about
# fifteen minutes, and it fails the workflow even though nothing was
# wrong with the code.
MACOS_IMAGES = (
    "macos-13",
    "macos-14",
    "macos-15",
    "macos-15-intel",
    "macos-latest",
)

MACOS_POOL_SIZE = 3

# The expression that selects the runner for a matrix job.
MATRIX_EXPR = re.compile(r"\$\{\{\s*matrix\.([A-Za-z0-9_-]+)\s*\}\}")

# The reference to a workflow file that another workflow calls.
WORKFLOW_REF = re.compile(r"^\./\.github/workflows/([A-Za-z0-9_.-]+\.ya?ml)$")


def matrixCombinations(matrix: dict[str, Any]) -> list[dict[str, Any]]:
    """Expand a workflow matrix into the list of job combinations.

    This follows the rules GitHub uses. The dimensions are expanded into
    every combination, the excluded combinations are removed, and the
    included entries are either merged into a combination they match, or
    added as a combination of their own.
    """
    keys = [key for key in matrix if key not in ("include", "exclude")]
    combos: list[dict[str, Any]] = []
    if keys:
        values = []
        for key in keys:
            value = matrix[key]
            values.append(value if isinstance(value, list) else [value])
        combos.extend(dict(zip(keys, combo)) for combo in itertools.product(*values))
    else:
        combos = [{}]

    for exclude in matrix.get("exclude", []):
        combos = [combo for combo in combos if not all(combo.get(key) == value for key, value in exclude.items())]

    for include in matrix.get("include", []):
        # An entry that matches a combination on all the dimensions it
        # shares with that combination is merged into it.
        merged = False
        for combo in combos:
            shared = [key for key in include if key in combo]
            if shared and all(combo[key] == include[key] for key in shared):
                combo.update(include)
                merged = True
        if not merged:
            combos.append(dict(include))

    return combos


def matrixValue(combo: dict[str, Any], match: re.Match) -> str:
    """Return the value of a matrix expression in a combination."""
    return str(combo.get(match.group(1), match.group(0)))


def runnerLabels(job: dict[str, Any]) -> list[str]:
    """Return the runner labels a workflow job asks for."""
    runsOn = job.get("runs-on")
    if not isinstance(runsOn, str):
        return []

    strategy = job.get("strategy") or {}
    matrix = strategy.get("matrix")
    if not isinstance(matrix, dict):
        return [runsOn]

    labels = []
    for combo in matrixCombinations(matrix):
        label = MATRIX_EXPR.sub(partial(matrixValue, combo), runsOn)
        if "${{" not in label:
            labels.append(label)
    return labels


def macOSLabels(data: dict[str, Any]) -> list[str]:
    """Return the macOS runner labels the jobs of a workflow ask for."""
    labels = []
    for job in (data.get("jobs") or {}).values():
        if not isinstance(job, dict):
            continue
        labels.extend(runnerLabels(job))
    return labels


def workflowGroups(data: dict[str, Any]) -> set[str]:
    """Return the events that make a workflow run.

    The workflows of one event can run at the same time. A push to a
    branch and a push to a tag are different events, because they never
    happen at the same time. A workflow that is run by hand is a group of
    its own, because it only runs when someone asks for it.
    """
    # The YAML parser reads the "on" key as the boolean True.
    trigger = data.get("on", data.get(True))
    if trigger is None:
        return set()
    if isinstance(trigger, str):
        trigger = {trigger: None}
    elif isinstance(trigger, list):
        trigger = {str(name): None for name in trigger}
    if not isinstance(trigger, dict):
        return set()

    groups = set()
    for name in trigger:
        if name == "pull_request":
            groups.add("code")
        elif name == "push":
            value = trigger.get("push")
            if isinstance(value, dict) and value.get("tags"):
                groups.add("release")
            else:
                groups.add("code")
        elif name == "workflow_dispatch":
            groups.add("manual")
    return groups


def calledWorkflows(data: dict[str, Any]) -> list[str]:
    """Return the workflow files that a workflow calls."""
    called = []
    for job in (data.get("jobs") or {}).values():
        if not isinstance(job, dict):
            continue
        uses = job.get("uses")
        if not isinstance(uses, str):
            continue
        match = WORKFLOW_REF.match(uses)
        if match:
            called.append(match.group(1))
    return called


def resolveWorkflow(file: Path, name: str) -> Path | None:
    """Resolve the name of a workflow file that another one calls.

    The reference is relative to the root of the repository, which is the
    folder above the ".github" folder the workflow file is in.
    """
    for parent in file.parents:
        if parent.name == ".github":
            return (parent.parent / ".github" / "workflows" / name).resolve()
    return None


def checkRunnerPools(files: list[Path]) -> list[str]:
    """Check that no runner pool is asked for more jobs than it can run.

    The workflows are sorted into the events that make them run. The
    workflows of one event can run at the same time, so their jobs are
    counted together. The workflows of a push to a branch do not run at
    the same time as the workflows of a push to a tag, so they are
    counted separately.
    """
    if yaml is None or STRICT_LOADER is None:
        return ["the PyYAML package is required for this check"]

    docs: dict[Path, dict[str, Any]] = {}
    for file in files:
        try:
            data = yaml.load(file.read_text(encoding="utf-8"), Loader=STRICT_LOADER)
        except (OSError, yaml.YAMLError):
            # The file is checked by the caller.
            continue
        if isinstance(data, dict):
            docs[file] = data

    groups = {file: workflowGroups(data) for file, data in docs.items()}

    # A workflow that is called by another one runs with it.
    for _ in range(len(docs)):
        changed = False
        for file, data in docs.items():
            for called in calledWorkflows(data):
                target = resolveWorkflow(file, called)
                if target is None or target not in docs:
                    continue
                if not groups[file] <= groups[target]:
                    groups[target] = groups[target] | groups[file]
                    changed = True
        if not changed:
            break

    counts: dict[tuple[str, str], int] = {}
    for file, data in docs.items():
        labels = [label for label in macOSLabels(data) if label in MACOS_IMAGES]
        for group in groups[file]:
            for label in labels:
                key = (group, label)
                counts[key] = counts.get(key, 0) + 1

    problems = []
    for (group, label), count in sorted(counts.items()):
        if count > MACOS_POOL_SIZE:
            problems.append(
                f"{label} is asked for {count} runners by the {group} workflows, but "
                f"the pool holds about {MACOS_POOL_SIZE}. The jobs would be cancelled "
                f"before they are given a runner. Spread them over the other runner "
                f"images."
            )
    return problems


def checkFile(path: Path) -> list[str]:
    """Check a single workflow file and return a list of problems."""
    problems = []
    if yaml is None or STRICT_LOADER is None:
        return [f"{path.name}: the PyYAML package is required for this check"]

    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return [f"{path.name}: could not read file: {exc}"]

    try:
        yaml.load(text, Loader=STRICT_LOADER)
    except yaml.YAMLError as exc:
        problems.append(f"{path.name}: {exc}")

    return problems


def main(paths: list[str] | None = None) -> int:
    """Run the workflow checks."""
    if paths:
        files = [Path(p).resolve() for p in paths]
    else:
        files = sorted(WORKFLOW_DIR.glob("*.yml"))

    problems = []
    for file in files:
        problems.extend(checkFile(file))

    problems.extend(checkRunnerPools(files))

    if problems:
        for problem in problems:
            print(f"[er]{problem}")
        return 1

    print(f"Checked {len(files)} workflow files, no problems found")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or None))
