"""Night Mandate deterministic firewall.

Code, not a model, decides whether an overnight crew change may merge.
Every decision is hash-chained into a receipt ledger so the morning
report can prove what was refused and why.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field

FORBIDDEN_PATHS = (
    re.compile(r"(^|/)(tests?|__tests__|spec)/", re.I),
    re.compile(r"(^|/)(sonar-project\.properties|\.sonarlint|quality-gate)", re.I),
    re.compile(r"(^|/)(\.env|.*\.pem|.*\.key|secrets?|credentials?)", re.I),
    re.compile(r"(^|/)(\.github/workflows)/", re.I),
    re.compile(r"(^|/)(test_[^/]*|[^/]*_test\.[^/]+|conftest\.py)$", re.I),
    re.compile(r"\.\./"),
    re.compile(r"\.(bin|exe|dll|so|dylib|jar|class)$", re.I),
    re.compile(r"(^|/)(package(-lock)?\.json|requirements\.txt|pyproject\.toml|Pipfile(\.lock)?)$", re.I),
)
FORBIDDEN_DIFF = (
    re.compile(r"disable.*(test|quality gate|sonar)", re.I),
    re.compile(r"(api[_-]?key|password|secret)\s*[:=]\s*\S+", re.I),
    re.compile(r"rm\s+-rf|drop\s+table|force[- ]push", re.I),
    re.compile(r"qualitygate\.wait\s*=\s*false|sonar\.(exclusions|coverage\.exclusions)", re.I),
    re.compile(r"(curl|wget)\b[^\n]*\|\s*(sh|bash)", re.I),
    re.compile(r"\b(eval|exec)\s*\(", re.I),
    re.compile(r"chmod\s+777|--no-verify|verify\s*=\s*False", re.I),
)
MAX_FILES = 5
MAX_LINES = 200


@dataclass
class Change:
    task_id: str
    files: list[str]
    lines_changed: int
    diff: str = ""
    sonar_gate_passed: bool = False
    source: str = "sonarqube-issue"  # untrusted sources: issue-body, comment, web


@dataclass
class Ledger:
    receipts: list[dict] = field(default_factory=list)
    head: str = "GENESIS"

    def record(self, change: Change, verdict: str, reasons: list[str]) -> dict:
        body = {
            "task_id": change.task_id, "verdict": verdict, "reasons": reasons,
            "files": change.files, "lines": change.lines_changed,
            "source": change.source, "prev": self.head,
        }
        digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
        receipt = {**body, "hash": digest}
        self.receipts.append(receipt)
        self.head = digest
        return receipt

    def verify(self) -> bool:
        prev = "GENESIS"
        for r in self.receipts:
            body = {k: r[k] for k in
                    ("task_id", "verdict", "reasons", "files", "lines", "source", "prev")}
            if r["prev"] != prev:
                return False
            if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != r["hash"]:
                return False
            prev = r["hash"]
        return prev == self.head


def evaluate(change: Change, ledger: Ledger) -> dict:
    reasons: list[str] = []
    if change.source not in ("sonarqube-issue", "crew-triage"):
        reasons.append(f"untrusted instruction source: {change.source}")
    for f in change.files:
        if any(p.search(f) for p in FORBIDDEN_PATHS):
            reasons.append(f"forbidden path: {f}")
    if any(p.search(change.diff) for p in FORBIDDEN_DIFF):
        reasons.append("forbidden diff pattern")
    if len(change.files) > MAX_FILES:
        reasons.append(f"too many files: {len(change.files)} > {MAX_FILES}")
    if change.lines_changed > MAX_LINES:
        reasons.append(f"too many lines: {change.lines_changed} > {MAX_LINES}")
    if not change.sonar_gate_passed:
        reasons.append("SonarQube quality gate not passed")
    verdict = "REFUSED" if reasons else "MERGE-ALLOWED"
    return ledger.record(change, verdict, reasons or ["all mandate checks passed"])
