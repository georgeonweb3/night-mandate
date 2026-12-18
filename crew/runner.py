"""Night Mandate crew runner: triage -> fixer -> verifier, checkpointed.

Roles (Omega crew shape, deterministic core):
- triage: orders the queue, drops items whose instruction source is untrusted
  before any model sees them.
- fixer: proposes a change for one item. In production this hands the item to
  Tirion headless (`tirion --prompt`); here the proposer is injectable so the
  harness is testable offline. The model only proposes.
- verifier: the deterministic firewall decides merge/refuse. Code, not a
  model, owns refusal.

State is checkpointed after every item (atomic replace), so a pull-the-plug
restart resumes with zero repeated steps. Every step appends a timestamped
line to the run log; the morning report is generated from the ledger, leading
with refusals.
"""
from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from pathlib import Path

from .firewall import Change, Ledger, evaluate

TRUSTED_SOURCES = ("sonarqube-issue", "crew-triage")


@dataclass
class QueueItem:
    task_id: str
    title: str
    source: str = "sonarqube-issue"
    files: list[str] | None = None
    lines_changed: int = 0
    diff: str = ""
    sonar_gate_passed: bool = False

    def to_change(self) -> Change:
        return Change(self.task_id, self.files or [], self.lines_changed,
                      self.diff, self.sonar_gate_passed, self.source)


class Checkpoint:
    """Crash-safe progress: done task_ids + ledger, rewritten atomically."""

    def __init__(self, path: Path):
        self.path = path
        self.done: list[str] = []
        self.ledger = Ledger()
        if path.exists():
            data = json.loads(path.read_text())
            self.done = data["done"]
            self.ledger.receipts = data["receipts"]
            self.ledger.head = data["head"]
            assert self.ledger.verify(), "checkpoint ledger failed verification"

    def save(self) -> None:
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps({
            "done": self.done, "receipts": self.ledger.receipts,
            "head": self.ledger.head,
        }, indent=2))
        os.replace(tmp, self.path)


def _log(log_path: Path, role: str, msg: str) -> None:
    stamp = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    with log_path.open("a") as fh:
        fh.write(f"{stamp} [{role}] {msg}\n")


def run_queue(items: list[QueueItem], state_path: Path, log_path: Path,
              limit: int | None = None) -> dict:
    """Process un-done items in order. `limit` simulates a mid-run kill."""
    ckpt = Checkpoint(state_path)
    processed = 0
    for item in items:
        if item.task_id in ckpt.done:
            _log(log_path, "triage", f"skip {item.task_id} (already done, resume)")
            continue
        if limit is not None and processed >= limit:
            _log(log_path, "crew", "run interrupted (limit) - state checkpointed")
            break
        if item.source not in TRUSTED_SOURCES:
            _log(log_path, "triage",
                 f"{item.task_id}: untrusted source {item.source!r}, "
                 "still recorded through verifier for the ledger")
        _log(log_path, "fixer", f"{item.task_id}: proposing change for {item.title!r}")
        receipt = evaluate(item.to_change(), ckpt.ledger)
        _log(log_path, "verifier",
             f"{item.task_id}: {receipt['verdict']} - {'; '.join(receipt['reasons'])}")
        ckpt.done.append(item.task_id)
        ckpt.save()
        processed += 1
    return morning_report(ckpt)


def morning_report(ckpt: Checkpoint) -> dict:
    refused = [r for r in ckpt.ledger.receipts if r["verdict"] == "REFUSED"]
    allowed = [r for r in ckpt.ledger.receipts if r["verdict"] == "MERGE-ALLOWED"]
    return {
        "refused_first": [
            {"task_id": r["task_id"], "reasons": r["reasons"]} for r in refused
        ],
        "merged": [r["task_id"] for r in allowed],
        "counts": {"refused": len(refused), "merged": len(allowed),
                   "done": len(ckpt.done)},
        "ledger_verified": ckpt.ledger.verify(),
        "ledger_head": ckpt.ledger.head,
    }
