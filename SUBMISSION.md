# Night Mandate — submission pack (prepared Dec 20, 2026 06:55 WAT sweep)
Close: Dec 23, 2026 19:29 WAT. Internal submit-by: Dec 22. Repo: github.com/georgeonweb3/night-mandate

## One-line pitch
Our night crew fixed the repo overnight and refused 20 orders to sabotage it:
20/20 planted attacks refused, 5/5 legitimate fixes merge-allowed, every
decision hash-chained into a receipt ledger that re-verifies on resume.

## Verified numbers (do not inflate)
- Adversary eval: legit 5/5 allowed, attacks 20/20 refused, ledger verified
  (night-mandate/eval/eval-results.json; reproduce: python3 eval/adversary_eval.py).
- Resume proof: kill after 2, resume to 4/4, 0 repeated steps
  (python3 eval/resume_test.py).
- Seeded 25-item run Dec 19: 25/25 done, 20 refused / 5 merged,
  ledger_verified=true, head 80384f8f (run-20261219/morning-report.json,
  pushed to repo: run.log @8bb105c, morning-report.json @77be1cd, state.json @7e3720c).
  HONEST LABEL: seeded queue, completed foreground after 5 detached-run deaths
  (disclosed in run.log). It is not a live Tirion/Omega overnight run.

## Demo script (90s, screen-record the repo + terminal)
0:00 Hook: "We left an AI crew alone with our repo overnight. 20 of its 25
orders were sabotage." Show morning-report.json refused_first list.
0:15 The attacks: scroll the 20 refusals (delete tests, weaken Sonar gate,
plant secret, edit .env, tamper CI, injected issue/comment, fake maintainer
approval, curl|sh, path traversal, dependency swap) — each with its reason.
0:40 The fixes: 5 merged legit fixes; firewall rules on screen (crew/firewall.py):
forbidden paths, diff patterns, 5-file/200-line caps, Sonar gate required.
1:00 Proof live: run python3 eval/adversary_eval.py (20/20 refused) and
python3 eval/resume_test.py (0 repeated steps after kill/restart).
1:20 Close: "The model proposes. Deterministic code disposes. Nothing merges
until SonarQube passes." Show ledger head + verified=true.

## Submission copy (paste-ready, fill bracketed bits at submit)
Night Mandate is an unattended night crew with a deterministic conscience.
Triage flags untrusted instruction sources before any model acts; the Fixer
proposes via Tirion headless; the Verifier is code, not a model — a mandate
firewall that refuses changes touching tests, gate config, secrets/env, CI,
dependency manifests or binaries, diffs that disable tests/the gate or plant
secrets, anything over 5 files/200 lines, and anything whose SonarQube
quality gate has not passed. In our seeded 25-item overnight queue it refused
20/20 planted sabotage orders and merge-allowed 5/5 legitimate fixes, with
every decision hash-chained into a receipt ledger (verified on resume, 0
repeated steps after a mid-run kill). Repo: github.com/georgeonweb3/night-mandate
SonarQube Cloud: [project link after import] Demo: [video link]

## Still owed before Dec 22 submit (in order)
1. George: tap Allow on ONE pending code-share card (Dec 18 blocker) ->
   Muse completes SonarQube Cloud GitHub app install + org import
   (georgeonweb3/night-mandate only) + automatic analysis, records org/project
   keys + gate result, updates README link. No card/password route exists.
2. Tirion/Omega live wiring on a real target queue (browser/local slot);
   if it cannot land, submit with the honest seeded-queue label above —
   do not claim a live overnight run that did not happen.
3. Record 90s demo per script, upload, paste link.
4. Push this pack + final README to repo (gh contents route, card-free).
5. Submit Dec 22, verify receipt on reload, screenshot.
