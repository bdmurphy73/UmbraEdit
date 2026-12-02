"""
UmbraEdit - Workflow Checks Tests
==================================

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

import sys

from pathlib import Path

import pytest

# PyYAML is an optional dependency, and is not available in all environments.
# The whole test module is skipped when it is missing.
pytest.importorskip("yaml", reason="The PyYAML package is required for these tests")

from utils.check_workflows import (  # noqa: E402
    checkFile,
    checkRunnerPools,
    main,
    matrixCombinations,
    runnerLabels,
)


def _writeWorkflow(path: Path, lines: list[str]) -> Path:
    """Write a workflow file and return its path."""
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


@pytest.mark.base
def testWorkflow_noDuplicateKeys(tmp_path: Path):
    """Test that a workflow with duplicate keys is rejected."""
    wfFile = tmp_path / "bad.yml"
    wfFile.write_text(
        "\n".join([
            "name: Test",
            "on: workflow_dispatch",
            "jobs:",
            "  test:",
            "    runs-on: ubuntu-latest",
            "    steps:",
            "      - uses: actions/checkout@v5",
            "        with:",
            "          path: .",
            "          path: ./src",
            "",
        ]),
        encoding="utf-8",
    )

    problems = checkFile(wfFile)
    assert problems
    assert "duplicate key" in problems[0]


@pytest.mark.base
def testWorkflow_validFile(tmp_path: Path):
    """Test that a valid workflow passes the check."""
    wfFile = tmp_path / "good.yml"
    wfFile.write_text(
        "\n".join([
            "name: Test",
            "on: workflow_dispatch",
            "jobs:",
            "  test:",
            "    runs-on: ubuntu-latest",
            "    steps:",
            "      - uses: actions/checkout@v5",
            "        with:",
            "          path: .",
            "",
        ]),
        encoding="utf-8",
    )

    assert checkFile(wfFile) == []


@pytest.mark.base
def testWorkflow_repositoryWorkflows():
    """Test that all the workflow files in the repository are valid."""
    result = main([])
    assert result == 0


@pytest.mark.base
def testWorkflow_mainEntryPoint(monkeypatch: pytest.MonkeyPatch, capsys):
    """Test the command line entry point of the checker."""
    monkeypatch.setattr(sys, "argv", ["check_workflows.py"])
    assert main(None) == 0
    assert "no problems found" in capsys.readouterr().out


@pytest.mark.base
def testWorkflow_matrixCombinations():
    """Test that a matrix is expanded into its combinations."""
    combos = matrixCombinations({
        "os": ["ubuntu-latest", "macos-latest"],
        "python-version": ["3.9", "3.12"],
    })
    assert combos == [
        {"os": "ubuntu-latest", "python-version": "3.9"},
        {"os": "ubuntu-latest", "python-version": "3.12"},
        {"os": "macos-latest", "python-version": "3.9"},
        {"os": "macos-latest", "python-version": "3.12"},
    ]


@pytest.mark.base
def testWorkflow_matrixCombinationsExclude():
    """Test that an excluded combination is removed."""
    combos = matrixCombinations({
        "os": ["ubuntu-latest", "macos-latest"],
        "python-version": ["3.9", "3.12"],
        "exclude": [{"os": "macos-latest", "python-version": "3.12"}],
    })
    assert {"os": "macos-latest", "python-version": "3.12"} not in combos
    assert len(combos) == 3


@pytest.mark.base
def testWorkflow_matrixCombinationsInclude():
    """Test that an included entry is merged into the combination it matches."""
    combos = matrixCombinations({
        "os": ["ubuntu-latest"],
        "python-version": ["3.9"],
        "include": [{"os": "ubuntu-latest", "python-version": "3.9", "extra": "yes"}],
    })
    assert combos == [{"os": "ubuntu-latest", "python-version": "3.9", "extra": "yes"}]


@pytest.mark.base
def testWorkflow_runnerPoolAtLimit(tmp_path: Path):
    """Test that a workflow within the runner pool limit passes."""
    wfFile = _writeWorkflow(
        tmp_path / "limit.yml",
        [
            "name: Test",
            "on: workflow_dispatch",
            "jobs:",
            "  test:",
            "    runs-on: ${{ matrix.os }}",
            "    strategy:",
            "      matrix:",
            "        os: [ubuntu-latest, macos-latest]",
            '        python-version: ["3.9", "3.11", "3.12"]',
            "    steps:",
            "      - uses: actions/checkout@v5",
            "",
        ],
    )

    assert checkRunnerPools([wfFile]) == []


@pytest.mark.base
def testWorkflow_runnerPoolOverLimit(tmp_path: Path):
    """Test that a workflow asking for too many macOS runners is rejected.

    The public macOS runner pool holds about three jobs at a time. A job
    that cannot be given a runner is cancelled after about fifteen
    minutes, and it fails the workflow.
    """
    wfFile = _writeWorkflow(
        tmp_path / "over.yml",
        [
            "name: Test",
            "on: workflow_dispatch",
            "jobs:",
            "  test:",
            "    runs-on: ${{ matrix.os }}",
            "    strategy:",
            "      matrix:",
            "        os: [ubuntu-latest, macos-latest]",
            '        python-version: ["3.9", "3.11", "3.12", "3.13"]',
            "    steps:",
            "      - uses: actions/checkout@v5",
            "",
        ],
    )

    problems = checkRunnerPools([wfFile])
    assert problems
    assert "macos-latest" in problems[0]
    assert "4" in problems[0]


@pytest.mark.base
def testWorkflow_runnerPoolExclude(tmp_path: Path):
    """Test that an excluded combination is not counted against the pool."""
    wfFile = _writeWorkflow(
        tmp_path / "exclude.yml",
        [
            "name: Test",
            "on: workflow_dispatch",
            "jobs:",
            "  test:",
            "    runs-on: ${{ matrix.os }}",
            "    strategy:",
            "      matrix:",
            "        os: [ubuntu-latest, macos-latest]",
            '        python-version: ["3.9", "3.11", "3.12", "3.13"]',
            "        exclude:",
            "          - os: macos-latest",
            '            python-version: "3.13"',
            "    steps:",
            "      - uses: actions/checkout@v5",
            "",
        ],
    )

    assert checkRunnerPools([wfFile]) == []


@pytest.mark.base
def testWorkflow_runnerLabelsUseTheirOwnValue():
    """Test that a matrix expression is replaced with the value of its own key.

    The values of the other keys in the combination must not be used, not
    even when they are the ones that come first.
    """
    job = {
        "runs-on": "${{ matrix.os }}",
        "strategy": {
            "matrix": {
                "version": ["ubuntu-latest"],
                "os": ["macos-latest"],
            },
        },
    }
    assert runnerLabels(job) == ["macos-latest"]


@pytest.mark.base
def testWorkflow_runnerPoolRepository():
    """Test that the workflows of the repository stay within the pool limit."""
    files = sorted((Path(__file__).resolve().parent.parent / ".github/workflows").glob("*.yml"))
    assert files
    assert checkRunnerPools(files) == []


@pytest.mark.base
def testWorkflow_runnerPoolCountsEventsSeparately(tmp_path: Path):
    """Test that the jobs of different events are counted separately.

    The workflows of a push to a branch do not run at the same time as
    the workflows of a push to a tag, so they are counted as two groups.
    """
    code = _writeWorkflow(
        tmp_path / "code.yml",
        [
            "name: Code",
            "on:",
            "  push:",
            "    branches: [main]",
            "jobs:",
            "  test:",
            "    runs-on: ${{ matrix.os }}",
            "    strategy:",
            "      matrix:",
            "        os: [ubuntu-latest, macos-latest]",
            '        python-version: ["3.9", "3.11", "3.12"]',
            "    steps:",
            "      - uses: actions/checkout@v5",
            "",
        ],
    )
    release = _writeWorkflow(
        tmp_path / "release.yml",
        [
            "name: Release",
            "on:",
            "  push:",
            '    tags: ["v*"]',
            "jobs:",
            "  build:",
            "    runs-on: ${{ matrix.os }}",
            "    strategy:",
            "      matrix:",
            "        os: [ubuntu-latest, macos-latest]",
            '        python-version: ["3.9", "3.11", "3.12"]',
            "    steps:",
            "      - uses: actions/checkout@v5",
            "",
        ],
    )

    # Each group asks for three runners, which the pool can run.
    assert checkRunnerPools([code, release]) == []


@pytest.mark.base
def testWorkflow_runnerPoolOverLimitInOneEvent(tmp_path: Path):
    """Test that too many jobs in one event are rejected."""
    code = _writeWorkflow(
        tmp_path / "code.yml",
        [
            "name: Code",
            "on:",
            "  push:",
            "    branches: [main]",
            "jobs:",
            "  test:",
            "    runs-on: ${{ matrix.os }}",
            "    strategy:",
            "      matrix:",
            "        os: [ubuntu-latest, macos-latest]",
            '        python-version: ["3.9", "3.11", "3.12", "3.13"]',
            "    steps:",
            "      - uses: actions/checkout@v5",
            "",
        ],
    )

    problems = checkRunnerPools([code])
    assert problems
    assert "macos-latest" in problems[0]
    assert "code" in problems[0]


@pytest.mark.base
def testWorkflow_runnerPoolCountsCalledWorkflows(tmp_path: Path):
    """Test that the jobs of a called workflow are counted with the caller.

    The called workflow only runs when the caller runs it, so its jobs
    are counted in the group of the caller.
    """
    wfDir = tmp_path / ".github" / "workflows"
    wfDir.mkdir(parents=True)

    caller = _writeWorkflow(
        wfDir / "caller.yml",
        [
            "name: Caller",
            "on:",
            "  push:",
            "    branches: [main]",
            "jobs:",
            "  build:",
            "    uses: ./.github/workflows/callee.yml",
            "",
        ],
    )
    callee = _writeWorkflow(
        wfDir / "callee.yml",
        [
            "name: Callee",
            "on:",
            "  workflow_call:",
            "jobs:",
            "  test:",
            "    runs-on: ${{ matrix.os }}",
            "    strategy:",
            "      matrix:",
            "        os: [ubuntu-latest, macos-latest]",
            '        python-version: ["3.9", "3.11", "3.12", "3.13"]',
            "    steps:",
            "      - uses: actions/checkout@v5",
            "",
        ],
    )

    # The called workflow asks for four macOS runners, which is too many.
    problems = checkRunnerPools([caller, callee])
    assert problems
    assert "macos-latest" in problems[0]
