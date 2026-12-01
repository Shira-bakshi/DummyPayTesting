---
name: simplify
description: Simplify existing code while preserving behavior. Use for requests to improve readability, remove duplication, flatten control flow, or review recent changes for unnecessary complexity.
---

# Simplify code

- Start with the requested files or behavior. If asked to simplify recent work, inspect the diff and trace the affected callers before editing.
- Prefer direct, readable code. Remove redundant state, branches, wrappers, and duplication when the replacement makes intent clearer. Keep helpers that clarify a concept or enforce an invariant. Preserve local naming and conventions.
- Preserve interfaces, side effects, error handling, and test assertions. For cached code, check which operation is cached, what keys distinguish callers, how entries expire, and whether callers can mutate shared results. Preserve fresh reads that verify a change in state.
- Keep the diff focused. Update documentation when observable behavior or usage changes.
- Run focused existing checks. When external calls mutate shared state, verify the relevant behavior with mocks or local checks if available. Report what became simpler and which checks ran.
