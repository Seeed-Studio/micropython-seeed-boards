# Seeed MicroPython development guidelines

## Repository purpose

This repository provides ready-to-use MicroPython firmware for Seeed Studio boards. Developers should be able to use familiar MicroPython code to access onboard hardware and features specific to Seeed products.

## Before starting

- Identify the requested outcome and what must remain compatible.
- Check the current branch and working tree before editing. Preserve unrelated changes and any existing user work.
- Keep investigations, design discussions and code reviews read-only unless the user also requests changes.
- Identify the board, hardware revision, MicroPython port and build environment relevant to the task. For firmware builds or low-level behavior, verify the SDK, RTOS and toolchain versions actually used.
- Read the relevant documentation, implementation, board configuration, build workflows, tests and history to determine where the change belongs. Check how the code is used before drawing conclusions from filenames.

## Design and implementation

- Reuse upstream MicroPython, the underlying SDK or RTOS and existing repository code where possible. Add custom behavior only when existing capabilities cannot meet a concrete requirement.
- Keep the pinned upstream MicroPython sources unchanged, including during builds. Maintain Seeed customizations in this repository. Before changing firmware or build logic, confirm which source files the build selects and where they come from.
- Keep board configuration, port adaptations, Python and C modules, and release logic in their respective layers. Keep board-specific differences out of unrelated shared code.
- For a bug, reproduce the failure when possible. Trace it to the first unexpected result and fix the code that determines that result.
- Make changes reproducible from the repository and its declared dependencies without manual cache edits, prebuilt firmware or machine-specific paths. Keep build directories, generated firmware and local tool paths out of commits unless explicitly requested.
- Make board, hardware revision and SDK or RTOS constraints explicit in the configuration and build logic. Avoid relying on undeclared defaults from a developer's machine.
- Keep changes focused. Avoid unrelated refactoring or formatting. Explain the reason and impact of any user-visible behavior change.

## Current code map

- `lib/micropython/` holds the pinned upstream MicroPython submodule.
- `boards/seeed/` contains Seeed board definitions, including Zephyr board files, DTS, Kconfig and RA4M1 board configuration.
- `boards/config/` groups build inputs by board, including `.conf` files, overlays, memory layouts and frozen module manifests.
- `boards/micropython/` contains board-level Python modules, public interfaces and hardware mappings.
- `ports/` contains Seeed's MicroPython port adaptations and the build logic that selects local and upstream sources.
- `src/cmodules/` contains C extensions integrated through MicroPython's user C module mechanism.
- `example/` contains common and board-specific examples, plus smoke tests for firmware and hardware.
- `release/` contains packaging scripts, flashing tools, package metadata and release notes.
- `.github/workflows/` automates builds, validation, packaging and releases.
- `README.md` introduces the development environment, build steps and firmware usage.

## Commit history

- Commit history records the final design intent, not the chronology of edits. If implementation or review changes the approach, amend, fix up, or rebase so abandoned approaches and revert-then-redo sequences do not remain in the final history.
- Keep one coherent intent per commit. Split work only when each commit is a meaningful part of the final design and leaves the repository in a valid state.
- Use a concise Conventional Commit subject that states the outcome. Use the body to explain why and record validation that was actually run, including relevant checks that remain unverified.
- When an authorized history rewrite requires a force push, use `--force-with-lease`.

## Validation

- Start with the smallest check that exercises the change, then expand coverage to match its impact.
- For build changes, verify a clean build of the target board. For shared build logic, identify every affected target and verify a clean build of each. Validation remains incomplete until all affected targets pass.
- For changes to examples, tests or release tools, run the relevant scripts or repository tests.
- For documentation changes, check the affected paths, commands and links against the current checkout.
- Distinguish local and CI builds, simulations or script checks, and on-device tests. A successful build alone does not establish hardware behavior.
- If a missing SDK, toolchain, device or other prerequisite blocks validation, identify what is missing, which targets or checks remain unverified and what risks remain. Do not report those checks as passed.

## Before finishing

- Review the final diff and working tree against the requested scope. Confirm that all required changes are present and unrelated work is intact.
- Summarize what changed, what you verified and what remains unverified.
- For device work, report compilation, flashing and observed device behavior separately. Mark hardware validation as unperformed unless tool output or developer-provided results establish that it took place.
