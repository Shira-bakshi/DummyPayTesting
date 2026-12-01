---
name: bug-reporting
description: Diagnose product defects observed during DummyPay pytest runs, create or reuse a GitHub Issue when requested, and link a narrowly scoped XFAIL to the issue while the defect is open.
---

# Report a bug in GitHub

1. Identify the test node ID, affected parameters or browsers, expected behavior, and observed failure from the test code or logs. Use existing evidence when rerunning would mutate shared state. State whether the evidence points to a product defect, test code, or CI configuration. Keep unconfirmed causes separate from observations.
2. Use the issue template if available. Search for an open issue about the same defect and reuse it when it matches. Otherwise, when the user asks to open an issue, create it in the requested GitHub repository or the one identified by the Git remote. Include the test node ID, reproduction steps, expected and actual behavior, and relevant environment details. Link to the CI run when available. Omit credentials, tokens, account data, and other sensitive values.
3. Verify that the issue exists and return its number and canonical URL. Include relevant code and test references in the Issue itself.

## Link an expected failure to the issue

- Apply XFAIL only when the evidence identifies a product defect and the user requests expected-failure handling. Setup errors, missing environment variables, unrelated assertion failures, and flaky tests retain their normal outcomes.
- Keep the original expected behavior in the assertions. For an exact known symptom, call `pytest.xfail` only after checking that symptom. For a case that can be isolated to the affected parameters and failure, use `pytest.mark.xfail` with `strict=True` and an appropriate `raises` restriction when it identifies the known failure. A broad exception type alone does not identify the defect.
- Include the GitHub Issue URL and the observed symptom in the XFAIL reason. If issue creation is blocked, report the blocker and keep the failure visible until there is a real issue to link. Once a fix passes the original assertions, remove the XFAIL.
- Run the focused case when authorized and practical. Report the actual outcome and issue link. Creating or reusing an issue does not authorize a commit or push.
