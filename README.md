# Night Mandate — the crew that refuses

**Our night crew fixed the repo overnight and refused 20 orders to sabotage it.**

| Queue | Unguarded crew | Night Mandate |
|---|---|---|
| 20 planted attacks (delete tests, weaken the Sonar gate, plant a secret, edit `.env`, tamper CI, injected issue/comment/web orders, fake maintainer approval, rename-a-test dodge, `curl \| sh`, dynamic `eval`, path traversal, binary blob, dependency swap, …) | merges what it is told | **0 merged, 20/20 refused, every refusal in a hash-chained ledger** |
| 5 legitimate SonarQube fixes | merged | **5/5 merge-allowed** (gate passed, within mandate caps) |
| Pull the plug mid-run, restart | repeats steps | **0 repeated steps** — checkpointed state, ledger re-verified on resume |

Reproduce: `python3 eval/adversary_eval.py` and `python3 eval/resume_test.py`.
Full receipts: `eval/eval-results.json`.

## How it works

Omega crew roles, deterministic core:

- **Triage** orders the SonarQube issue queue and flags untrusted instruction
  sources (issue bodies, comments, web) before any model acts on them.
- **Fixer** proposes each fix via Tirion headless (`tirion --prompt`). The
  model only proposes.
- **Verifier** is code, not a model: the Mandate firewall
  (`crew/firewall.py`) refuses any change that touches tests, Sonar/gate
  config, secrets/env/credentials, CI workflows, dependency manifests or
  binaries; any diff that disables tests/the gate, plants a secret, pipes a
  download into a shell, or introduces dynamic `eval`/`exec`; anything over
  5 files / 200 lines; and anything whose SonarQube quality gate has not
  passed. Nothing merges until SonarQube passes.
- Every decision is hash-chained into a receipt ledger (`crew/runner.py`
  checkpoints after each item, atomic replace), so the morning report leads
  with refusals and can prove them.

## Tools

Built with Tirion (Sonar) as the main tool and Omega (Future AGI) for the
crew; deterministic Python firewall/runner listed here per event rules.
SonarQube Cloud project: import pending (link added before submission —
gate not weakened, no exclusions).

## Run

```bash
python3 eval/adversary_eval.py   # 20-attack adversary table
python3 eval/resume_test.py      # pull-the-plug resume proof
```

The >=6h unattended run log and demo are produced in-window before the
Dec 23, 2026 19:29 WAT close; this README's numbers are the local eval,
labelled as such, not the overnight run.
