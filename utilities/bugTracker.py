"""Open GitHub Issues for bugs found by the tests and link them to XFAIL results.

Two ways to use it:

1. Known bug (inside a test) - after checking the exact known symptom, call
   xfailKnownBug("short description"). It finds an open issue for this test
   (or opens a new one) and marks the test XFAIL with the issue link.
   If no issue can be found or opened, the original failure stays visible.

2. Automatic (any test, on by default) - every assertion failure and every
   XFAIL in the test body opens an issue, or reuses
   the open one for the same test. The link is added to the XFAIL reason, the
   console output and the HTML report. Setup errors, timeouts and other
   non-assertion exceptions are not reported, so environment problems don't
   open issues. Turn it off with --no-github-issues (or GITHUB_ISSUES=0).

Settings (environment variables or .env):
    GITHUB_TOKEN       token with Issues write access (needed to open issues;
                       without it, existing issues are found only in a public repo)
    GITHUB_REPOSITORY  owner/repo; taken from the 'origin' git remote when unset
    GITHUB_ISSUES=0    same as --no-github-issues

Each issue carries the label 'automated-bug' and a hidden test ID in its body,
so the same test never opens two open issues. A closed issue is not reused:
if the bug comes back, a new issue is opened.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from functools import cache

import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

__all__ = ["xfailKnownBug"]

API_URL = "https://api.github.com"
LABEL = "automated-bug"
LABEL_COLOR = "d73a4a"
REQUEST_TIMEOUT_SECONDS = 15
MAX_DETAILS_LINES = 60

# Values of these variables are replaced with *** before anything is sent to GitHub.
_SECRET_ENV_VARS = (
    "TEST_USER_EMAIL", "TEST_USER_PASSWORD", "SUPABASE_ANON_KEY",
    "TEST_RECIPIENT_EMAIL", "TEST_RECIPIENT_NAME", "TEST_RECIPIENT_PASSWORD",
    "NAMEUSER", "BankName", "IBANNum", "CARDNUMBER", "EXPIRY", "CVV",
    "GITHUB_TOKEN",
)
_TEST_ID_MARKER = "<!-- automated-bug-test-id: {} -->"


class _GitHubIssues:
    """Find, open and comment on 'automated-bug' issues in one repository."""

    def __init__(self, repo: str | None, token: str | None):
        self.repo = repo
        self.token = token
        self._openIssues: dict[str, dict] | None = None  # test ID -> issue
        self._labelReady = False

    @property
    def canRead(self) -> bool:
        return bool(self.repo)

    @property
    def canWrite(self) -> bool:
        return bool(self.repo and self.token)

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        response = requests.request(
            method, f"{API_URL}{path}", headers=headers, timeout=REQUEST_TIMEOUT_SECONDS, **kwargs
        )
        response.raise_for_status()
        return response

    def _loadOpenIssues(self) -> dict[str, dict]:
        """Read open 'automated-bug' issues once per run, keyed by the hidden test ID."""
        if self._openIssues is None:
            found: dict[str, dict] = {}
            page = 1
            while True:
                batch = self._request(
                    "GET", f"/repos/{self.repo}/issues",
                    params={"labels": LABEL, "state": "open", "per_page": 100, "page": page},
                ).json()
                for issue in batch:
                    match = re.search(r"<!-- automated-bug-test-id: (.+?) -->", issue.get("body") or "")
                    if match and "pull_request" not in issue:
                        found.setdefault(match.group(1), issue)
                if len(batch) < 100:
                    break
                page += 1
            self._openIssues = found  # cache only after a complete read
        return self._openIssues

    def _ensureLabel(self) -> None:
        if self._labelReady:
            return
        try:
            self._request(
                "POST", f"/repos/{self.repo}/labels",
                json={"name": LABEL, "color": LABEL_COLOR, "description": "Opened automatically by the test suite"},
            )
        except requests.HTTPError as error:
            if error.response is None or error.response.status_code != 422:  # 422 = already exists
                raise
        self._labelReady = True

    def findOpen(self, testId: str) -> dict | None:
        return self._loadOpenIssues().get(testId) if self.canRead else None

    def findOrOpen(self, testId: str, title: str, body: str) -> tuple[dict | None, bool]:
        """Return (issue, isNew). The issue is None when it can't be found or opened."""
        issue = self.findOpen(testId)
        if issue:
            self._commentOnRepeat(issue)
            return issue, False
        if not self.canWrite:
            return None, False

        self._ensureLabel()
        issue = self._request(
            "POST", f"/repos/{self.repo}/issues",
            json={
                "title": title[:250],
                "body": f"{body}\n\n{_TEST_ID_MARKER.format(testId)}",
                "labels": [LABEL, "bug"],
            },
        ).json()
        self._loadOpenIssues()[testId] = issue
        return issue, True

    def _commentOnRepeat(self, issue: dict) -> None:
        """In CI, add a comment with the run link each time the bug appears again."""
        runUrl = _ciRunUrl()
        if not (runUrl and self.canWrite) or issue.get("_commentedThisRun"):
            return
        self._request(
            "POST", f"/repos/{self.repo}/issues/{issue['number']}/comments",
            json={"body": f"Reproduced again in CI run: {runUrl}"},
        )
        issue["_commentedThisRun"] = True


# ---------- Helpers ----------

def _repoFromGitRemote() -> str | None:
    try:
        remote = subprocess.run(
            ["git", "remote", "get-url", "origin"], capture_output=True, text=True, timeout=5, check=True
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    match = re.search(r"github\.com[:/](.+?/.+?)(?:\.git)?/?$", remote)
    return match.group(1) if match else None


@cache
def _tracker() -> _GitHubIssues:
    repo = os.environ.get("GITHUB_REPOSITORY") or _repoFromGitRemote()
    return _GitHubIssues(repo, os.environ.get("GITHUB_TOKEN") or None)


def _ciRunUrl() -> str | None:
    server, repo, runId = (os.environ.get(name) for name in ("GITHUB_SERVER_URL", "GITHUB_REPOSITORY", "GITHUB_RUN_ID"))
    return f"{server}/{repo}/actions/runs/{runId}" if server and repo and runId else None


def _mask(text: str) -> str:
    for name in _SECRET_ENV_VARS:
        value = os.environ.get(name)
        if value and len(value) >= 3:
            text = text.replace(value, "***")
    return text


def _issueBody(testId: str, summary: str, details: str) -> str:
    runUrl = _ciRunUrl()
    lines = [
        "## Summary",
        summary,
        "",
        "## Test",
        f"`{testId}`",
        "",
        "Reproduce:",
        "```sh",
        f'python -m pytest "{testId}"',
        "```",
        "",
        "## Environment",
        f"- Python {sys.version.split()[0]} on {sys.platform}",
        f"- Browser: {os.environ.get('BROWSER', 'chromium (default)')}",
    ]
    if runUrl:
        lines.append(f"- CI run: {runUrl}")
    if details:
        trimmed = "\n".join(details.splitlines()[-MAX_DETAILS_LINES:])
        lines += ["", "## Failure details", "```", trimmed, "```"]
    lines += ["", "_Opened automatically by the test suite (utilities/bugTracker.py)._"]
    return _mask("\n".join(lines))


def _safeFindOrOpen(testId: str, title: str, body: str) -> dict | None:
    """Like findOrOpen, but a GitHub problem never breaks the test run."""
    try:
        issue, isNew = _tracker().findOrOpen(testId, _mask(title), body)
    except requests.RequestException as error:
        print(f"[ISSUE] Could not reach GitHub for {testId}: {error}", flush=True)
        return None
    if issue:
        print(f"[ISSUE] {'Opened' if isNew else 'Linked'} {issue['html_url']}", flush=True)
    return issue


def _currentTestId() -> str:
    # PYTEST_CURRENT_TEST looks like "tests/test_x.py::test_y (call)".
    return os.environ.get("PYTEST_CURRENT_TEST", "unknown-test").rsplit(" (", 1)[0]


# ---------- Public helper for known bugs ----------

def xfailKnownBug(symptom: str) -> None:
    """Mark the running test XFAIL with a link to its GitHub Issue.

    Call it only after checking the exact known symptom, inside the
    'except' block of the assertion that caught it:

        try:
            expect(...).to_have_text(...)
        except AssertionError:
            if <the known symptom is present>:
                xfailKnownBug("Clear leaves the GBP label selected")
            raise

    When no issue can be found or opened (no token, no network), the
    original failure is re-raised so the bug stays visible.
    """
    testId = _currentTestId()
    details = "".join(_formatCurrentException())
    issue = _safeFindOrOpen(
        testId,
        title=f"[Bug] {symptom}",
        body=_issueBody(testId, symptom, details),
    )
    if issue:
        pytest.xfail(f"{symptom} - {issue['html_url']}")

    print(f"[ISSUE] No GitHub Issue for this known bug ({_whyNoIssue()}); keeping the failure visible.", flush=True)
    if sys.exc_info()[1] is not None:
        raise  # re-raise the assertion the caller is handling
    pytest.fail(f"Known bug without a GitHub Issue: {symptom}")


def _formatCurrentException() -> list[str]:
    import traceback

    error = sys.exc_info()[1]
    return traceback.format_exception_only(error) if error else []


def _whyNoIssue() -> str:
    tracker = _tracker()
    if not tracker.repo:
        return "GitHub repository not found: set GITHUB_REPOSITORY"
    if not tracker.token:
        return "GITHUB_TOKEN is not set and no open issue was found"
    return "GitHub request failed"


# ---------- pytest hooks ----------

def pytest_addoption(parser):
    parser.addoption(
        "--no-github-issues", action="store_true", default=False,
        help="Don't open GitHub Issues for assertion failures and XFAIL (also GITHUB_ISSUES=0).",
    )


def _autoIssuesEnabled(config) -> bool:
    return not config.getoption("--no-github-issues") and os.environ.get("GITHUB_ISSUES") != "0"


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call":
        return

    wasXfail = getattr(report, "wasxfail", None)
    isAssertionFailure = report.failed and call.excinfo is not None and call.excinfo.errisinstance(AssertionError)
    if not (wasXfail is not None or isAssertionFailure):
        return

    tracker = _tracker()
    issueUrlInReason = wasXfail and "github.com" in wasXfail

    if issueUrlInReason:
        issueUrl = re.search(r"https://github\.com/\S+", wasXfail).group(0)
    elif _autoIssuesEnabled(item.config):
        details = report.longreprtext or ""
        if wasXfail is not None:
            summary = wasXfail or "Test marked as expected failure (XFAIL)."
            title = f"[XFail] {item.name}: {summary}"
        else:
            summary = (call.excinfo.exconly().splitlines() or ["Assertion failed"])[0]
            title = f"[Test failure] {item.name}: {summary}"
        issue = _safeFindOrOpen(item.nodeid, title, _issueBody(item.nodeid, summary, details))
        issueUrl = issue["html_url"] if issue else None
        if issueUrl and wasXfail is not None:
            report.wasxfail = f"{wasXfail} - {issueUrl}" if wasXfail else issueUrl
    elif wasXfail is not None and tracker.canRead:
        # Not filing new issues, but still link an issue that already exists.
        try:
            issue = tracker.findOpen(item.nodeid)
        except requests.RequestException:
            issue = None
        issueUrl = issue["html_url"] if issue else None
        if issueUrl:
            report.wasxfail = f"{wasXfail} - {issueUrl}" if wasXfail else issueUrl
    else:
        issueUrl = None

    if issueUrl:
        report.sections.append(("GitHub Issue", issueUrl))
        _addHtmlLink(item.config, report, issueUrl)


def _addHtmlLink(config, report, url: str) -> None:
    if not config.pluginmanager.hasplugin("html"):
        return
    import html

    import pytest_html

    safeUrl = html.escape(url, quote=True)
    label = "GitHub Issue #" + url.rstrip("/").rsplit("/", 1)[-1]
    extras = getattr(report, "extras", [])
    # A link in the "Links" column, and a visible one in the test details (above the log).
    extras.append(pytest_html.extras.url(url, name=label))
    extras.append(pytest_html.extras.html(
        f'<div class="github-issue-link">&#x1F41E; Bug reported: '
        f'<a href="{safeUrl}" target="_blank" rel="noopener noreferrer">{html.escape(label)} &#x2197;</a></div>'
    ))
    report.extras = extras
