# Exploration validation

- Generate a top-view robot video with recorded coverage for every live exploration validation attempt, including early algorithm failures. This does not apply to unit-test invocations.
- Use `scripts/validate_exploration.py` for fresh live attempts. It saves diagnostics, then exports and verifies `top-view.mp4` before declaring the attempt complete.
- Keep each attempt in a new output directory. Preserve unsuccessful traces and videos. If simulation or video export fails, retain the artifacts and report the missing video explicitly.
- After each live attempt finishes, tell the user where its video is with a clickable path. Include the latest video links in the final response.
- Commit changes in small, logical commits. Keep validation notes clear about actual end times, coverage, and remaining failures.

# GPU acceleration

- Choose acceleration case by case. Review architecture, end-to-end speed, and long-term maintenance and reproducibility before selecting a GPU. Keep a supported CPU path or reference. GPU availability by itself does not establish a need to change the backend.
- Profile the current workflow first. Use a GPU when the workload can benefit after initialization, data transfers, synchronization, and memory costs. Compare representative inputs and outputs against the reference, and record measured speed and memory separately from estimates.
- Keep experimental GPU dependencies and backend changes opt-in. Treat changes in renderer, precision, physics, or determinism as changes to the evidence domain. Verify the affected contracts before relying on earlier results, and preserve refusal behavior for unsupported inputs.
- Keep personal hardware details in local diagnostics. Use hardware-neutral guidance and report only the environment details needed to interpret published results, with approval before disclosing personal machine specifics.

# Algorithm provenance

- Maintain [the research provenance catalogue](docs/provenance/README.md) when changing algorithms, numerical assumptions, maps, sensing, control, metrics, models, or their wiring. Record actual primary sources, implementation differences, assumptions and missing evidence; label project heuristics and conditional derivations honestly. A related paper does not certify the implementation or its composition.
- Assign new in-scope files explicitly in `docs/provenance/catalogue.json`. After reviewing changed components, record their current content with `scripts/check_provenance.py --record-review COMPONENT --reviewed-revision FULL_COMMIT --render`; repeat the component flag for multiple affected records. Do not refresh receipts merely to silence drift without reviewing the change and dependent assumptions.
- Run `python scripts/check_provenance.py --check` and `python -m unittest tests.test_provenance -v` before completing relevant work. Use the supported project Python interpreter. Keep actual validation results separate from links to existing tests; never equate inventory coverage with peer review, successful behavior or a safety guarantee.

# Issue writing

- When creating or substantially rewriting an issue, include these sections:
  - **Explain it to me like I'm 10:** explain the problem in respectful, everyday language for someone learning robotics. Define necessary terms, use a simple example where helpful, and keep claims conservative. Distinguish observed failures from hypotheses and missing evidence.
  - **How the current system works:** explain the actual sensor-to-decision flow in easy-to-understand terms. Reference the relevant files and functions, and include a small existing-code excerpt or symbolic algorithmic pseudocode where useful. Label abridged excerpts and pseudocode; separate current behavior from proposed behavior.
  - **Implementation plan:** give a concrete, ordered starting plan, with specific code locations/snippets to inspect, proposed changes at those locations, dependencies, and important assumptions or open design decisions. Do not present an untested design as an established solution.
  - **Subtasks and completion criteria:** use actionable checkboxes covering investigation, implementation, meaningful regression tests, and the evidence needed to declare completion. Make acceptance criteria measurable and freeze them before live validation; state remaining limitations and exclusions explicitly.
- For every subissue, link the parent and include a concise **How this helps the parent issue (like I'm 10)** explanation. State the part it contributes, what remains for the parent, and any dependency on another subissue.
- Keep issues independently reviewable and appropriately scoped. Check for existing issues before creating duplicates; link related work and use native parent/subissue relationships when available. Keep the parent open while its core acceptance criteria or blocking subissues remain unresolved.
- Preserve relevant reproduction details, baseline references, units, revisions, and validation artifacts. Distinguish empirical estimates from certified bounds, artifact completion from successful behavior, and a conservative stop from useful exploration. Follow the exploration validation rules above whenever an issue calls for live attempts.

# Issue resolution

- When resolving or clearing an issue, update its GitHub record with completion field notes as part of the work; do not leave the resolution only in chat or local documentation. Preserve the original problem, reproduction details, and acceptance criteria.
- Include **Explain it to me like I'm 10: before and after**: explain the former behavior and the change in respectful, everyday language. Add a side-by-side table showing the ordered algorithm events before and after. Use **bold text** in the table to identify changed behavior; distinguish predictions from actual execution and explain important terms.
- Include **Code changes (TL;DR)**: summarize concrete files/functions and why each changed, linking implementation commits and relevant code. Prefer small, representative diffs that match the actual commits. Label abridged diffs, omitted context, and illustrative pseudocode clearly; do not present invented code as a literal diff. Make this section useful as a short pull-request review summary.
- Include **Validation and completion evidence**: map each original completion criterion to its tests or measured results, record the validated revision, and update completed checkboxes. Link validation notes and available artifacts; identify local-only artifacts honestly rather than inventing public URLs. State actual durations, regressions, unresolved failures, and validation exclusions. Do not rerun expensive live tests for a documentation-only closure unless evidence is missing or the implementation changed.
- Include **Follow-ups and remaining limits**: link specific existing issues for remaining work, explain what each owns, and state dependencies. Check for existing follow-ups before creating duplicates. Clearly distinguish completion at the validated revision from later changes that may block or regress the same behavior on the current branch.
- Mark the issue **completed** only when its stated scope and acceptance criteria have supporting evidence. Keep incomplete parent issues open, and do not silently narrow criteria to justify closure. If only part is resolved, record that progress and the remaining work instead of closing the whole issue.
- After updating the issue, verify the saved notes, checklist, and final state; report the issue link and any remaining blockers to the user. Commit repository documentation changes in small logical commits.
