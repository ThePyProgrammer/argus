# Exploration validation

- Generate a top-view robot video with recorded coverage for every live exploration validation attempt, including early algorithm failures. This does not apply to unit-test invocations.
- Use `scripts/validate_exploration.py` for fresh live attempts. It saves diagnostics, then exports and verifies `top-view.mp4` before declaring the attempt complete.
- Keep each attempt in a new output directory. Preserve unsuccessful traces and videos. If simulation or video export fails, retain the artifacts and report the missing video explicitly.
- After each live attempt finishes, tell the user where its video is with a clickable path. Include the latest video links in the final response.
- Commit changes in small, logical commits. Keep validation notes clear about actual end times, coverage, and remaining failures.

# Issue writing

- When creating or substantially rewriting an issue, include these sections:
  - **Explain it to me like I'm 10:** explain the problem in respectful, everyday language for someone learning robotics. Define necessary terms, use a simple example where helpful, and keep claims conservative. Distinguish observed failures from hypotheses and missing evidence.
  - **How the current system works:** explain the actual sensor-to-decision flow in easy-to-understand terms. Reference the relevant files and functions, and include a small existing-code excerpt or symbolic algorithmic pseudocode where useful. Label abridged excerpts and pseudocode; separate current behavior from proposed behavior.
  - **Implementation plan:** give a concrete, ordered starting plan, with specific code locations/snippets to inspect, proposed changes at those locations, dependencies, and important assumptions or open design decisions. Do not present an untested design as an established solution.
  - **Subtasks and completion criteria:** use actionable checkboxes covering investigation, implementation, meaningful regression tests, and the evidence needed to declare completion. Make acceptance criteria measurable and freeze them before live validation; state remaining limitations and exclusions explicitly.
- For every subissue, link the parent and include a concise **How this helps the parent issue (like I'm 10)** explanation. State the part it contributes, what remains for the parent, and any dependency on another subissue.
- Keep issues independently reviewable and appropriately scoped. Check for existing issues before creating duplicates; link related work and use native parent/subissue relationships when available. Keep the parent open while its core acceptance criteria or blocking subissues remain unresolved.
- Preserve relevant reproduction details, baseline references, units, revisions, and validation artifacts. Distinguish empirical estimates from certified bounds, artifact completion from successful behavior, and a conservative stop from useful exploration. Follow the exploration validation rules above whenever an issue calls for live attempts.
