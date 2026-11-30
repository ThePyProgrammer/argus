# Provenance audit validation

November 30, 2026. This is a source/literature audit and provenance-tooling change.
No robotics algorithm, numerical threshold, exploration risk contract or model
selection was changed.

## Recorded source context

The inventory captures baseline
`1f4dafa403dae96833b220d7619d563b44ef6c92` and the provenance tool/test/build/workflow
working-tree content authored against that baseline. The branch advanced during
the investigation; earlier observations started at `79fcf7a`, and later
conditional ideal-box-transform work at `788f149` was incorporated in the final
sensor-budget record. The subsequent `be6afa0` change touched an existing design
note only. These hashes describe local revisions, not promised public artifacts.

Implementation/catalogue commit: `641aed8` (`feat: add research provenance
catalogue and drift checks`). Documentation and contribution instructions are
committed separately. The complete per-file byte receipts are in
[inventory.json](inventory.json); a review context is not a claim that newly
authored tooling was already present at the baseline commit.

## Checks performed

| Check | Actual result | Scope |
| --- | --- | --- |
| Standard-library checker tests with project Python 3.12.16 | **16 passed**, implementation pre-commit run **0.301 s**; final documentation verification **0.217 s** | New/deleted C++/Python/workflow files, source changes with unchanged symbols, duplicate/reassigned owners, missing symbols/evidence/sources, explicit publication status, dependency cycles, path escapes, CRLF normalization, deterministic rendering, stale generated documents, and explicit component review receipts |
| `scripts/check_provenance.py --check` | **Passed** | 71 component records, 546 explicitly owned source/configuration/test files, 50 primary source records; hashes, metadata relationships, entrypoints, local evidence paths and generated-page freshness |
| Python symbol enumeration | **4,055 indexed functions/classes/methods** | Includes tests and engineering, not 4,055 claimed research algorithms; non-Python content covered by whole-file receipts |
| Local documentation links | Checked against repository paths | Handwritten and generated provenance pages; external source fetching is a separate literature check |
| `git diff --cached --check` | **Passed** for implementation/catalogue commit | Whitespace correctness; no algorithmic validation implied |
| Hosted CI | **Not executed/observed here** | A push/PR workflow is included, using Python 3.12 and standard library only; branch protection is unchanged |

Commands, from the repository root:

```text
.venv/Scripts/python.exe -m unittest tests.test_provenance -v
.venv/Scripts/python.exe scripts/check_provenance.py --check
git diff --cached --check
```

The first test invocation used the host's Python 3.15.2 and OS temporary
directories; it failed with filesystem permission errors before useful assertions.
Tests were moved to explicitly contained workspace directories and rerun with the
supported project interpreter. A subsequent CRLF fixture construction error was
corrected. The final 16-test run above passed. These were unit-test invocations,
not live exploration attempts.

The Git index is outside the sandbox's write root; the authorized staging and
commit commands used execution escalation. No automatic approval rejection,
remote push, issue update, deployment or message to another person occurred.

## What this establishes

The tool can identify code/configuration drift and trace each inventoried file
to a record describing its method, source relationships, assumptions and gaps.
Tests demonstrate selected failure-detection behaviors. The generated files are
consistent with the reviewed inventory. Source publication status and method
identity were checked using primary publisher, author, maintainer and model
records; access/full-text limitations are recorded per source.

This does not establish independent peer review, mathematical correctness of
custom derivations, comprehensive library/model internals, external source
availability forever, or a human's adherence to adequate scientific review. A
passing inventory is not evidence that an algorithm is safe or successful.

## Behavioral validation deliberately excluded

No fresh live exploration, renderer probe, gait episode, expensive replay, native
SLAM build, detector/model download or hardware test was performed. The full
robotics regression suite was not rerun for this documentation/tooling change.
There is no new exploration end time, coverage, contact/fall count or video, and
no missing video from a fresh live attempt. Existing notes/tests/videos remain
evidence only at their recorded revisions and conditions.

The current ICP absolute-evidence gate remains unavailable; this work does not
claim useful navigation has been restored. Optional model/harness performance,
historical-map composition, conditional proof premises and the coordination
comparison remain subject to the limitations in
[composition-and-gaps.md](composition-and-gaps.md).
