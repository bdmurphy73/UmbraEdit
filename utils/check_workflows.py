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


def checkRunnerPools(files: list[Path]) -> list[str]:
    """Check that no runner pool is asked for more jobs than it can run.

    The count is deliberately conservative. The jobs of all the workflow
    files are counted together, even though they do not all run at the
    same time. The workflows that run on a push to main and the ones that
    run for a release are therefore treated as one, which is the same as
    the busiest moment the project has.
    """
    counts: dict[str, int] = {}
    for file in files:
        if yaml is None or STRICT_LOADER is None:
            return ["the PyYAML package is required for this check"]
        try:
            data = yaml.load(file.read_text(encoding="utf-8"), Loader=STRICT_LOADER)
        except (OSError, yaml.YAMLError):
            # The file is checked by the caller.
            continue
        if not isinstance(data, dict):
            continue
        for job in (data.get("jobs") or {}).values():
            if not isinstance(job, dict):
                continue
            for label in runnerLabels(job):
                if label in MACOS_IMAGES:
                    counts[label] = counts.get(label, 0) + 1

    problems = []
    for label, count in sorted(counts.items()):
        if count > MACOS_POOL_SIZE:
            problems.append(
                f"{label} is asked for {count} runners, but the pool holds about "
                f"{MACOS_POOL_SIZE}. The jobs would be cancelled before they are "
                f"given a runner. Spread them over the other runner images."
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
