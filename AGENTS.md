# Commit history

- Commit history records the final design intent, not the chronology of edits. If implementation or review changes the approach, amend, fix up, or rebase so abandoned approaches and revert-then-redo sequences do not remain in the final history.
- Keep one coherent intent per commit. Split work only when each commit is a meaningful part of the final design and leaves the repository in a valid state.
- Use a concise Conventional Commit subject that states the outcome. Use the body to explain why and record validation that was actually run, including relevant checks that remain unverified.
- When an authorized history rewrite is needed, use `--force-with-lease`.
