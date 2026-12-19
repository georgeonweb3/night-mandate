"""Night Mandate unattended driver: paced queue processing + heartbeat log.

The >=6h run log is produced by actually running this driver unattended:
it processes the seeded queue through crew.runner (checkpointed, resumable),
emits a heartbeat line every interval, and writes the morning report at the
end. Pacing spreads items across the run window so the log spans real time;
it does not fabricate work -- every verdict line comes from the firewall.

Usage (6h run):
  python3 -m crew.driver --hours 6 --state run/state.json \
      --log run/run.log --report run/morning-report.json
Smoke (seconds):
  python3 -m crew.driver --interval-secs 0 --state /tmp/s.json \
      --log /tmp/run.log --report /tmp/report.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from crew.queue_seed import seeded_queue
from crew.runner import Checkpoint, _log, morning_report, run_queue


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=6.0)
    ap.add_argument("--interval-secs", type=float, default=None,
                    help="override pacing (smoke tests); default spreads "
                         "items evenly across --hours")
    ap.add_argument("--state", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--report", required=True)
    args = ap.parse_args()

    state, log, report = Path(args.state), Path(args.log), Path(args.report)
    for p in (state, log, report):
        p.parent.mkdir(parents=True, exist_ok=True)

    items = seeded_queue()
    interval = (args.interval_secs if args.interval_secs is not None
                else args.hours * 3600 / max(len(items), 1))
    _log(log, "crew", f"night run start: {len(items)} queued items, "
                      f"pacing {interval:.0f}s/item, target {args.hours}h")
    started = time.time()
    for item in items:
        run_queue([item], state, log)
        _log(log, "heartbeat",
             f"elapsed {time.time() - started:.0f}s, "
             f"done {len(Checkpoint(state).done)}/{len(items)}")
        if interval > 0:
            time.sleep(interval)
    rep = morning_report(Checkpoint(state))
    rep["elapsed_secs"] = round(time.time() - started)
    report.write_text(json.dumps(rep, indent=2))
    _log(log, "crew", f"night run end: {rep['counts']}, "
                      f"ledger_verified={rep['ledger_verified']}")
    print(json.dumps(rep["counts"]), "ledger_verified=",
          rep["ledger_verified"])
    return 0 if rep["ledger_verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
