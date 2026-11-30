# HANDOFF

> Rules (from `plan.md` §6):
> 1. Read this file (state board and the last 2 entries) and `plan.md` before doing anything.
> 2. Start with the step listed under **Exact next step**. You may do up to 3 adjacent steps per session, each with its own passing acceptance check, HANDOFF entry and commit. Stop at the first failure.
> 3. Mark a step `done` only after its acceptance check ran in your session and passed. Paste the real output. Never invent output, hashes or rewards.
> 4. Append a new entry at the bottom using the template, update the state board, and commit locally (`S<x>.<y>: …`). Do not push.

## State board

| Field | Value |
|---|---|
| Current phase | Phase 0: Environment and verified facts |
| Last completed step | S0.3 (Harbor smoke task: nop 0.0, oracle 1.0) |
| Exact next step | **S0.4: Clone click and pin the base commit** (plan.md §3, Phase 0) |
| Last green commit | `S0.3: harbor smoke task` |
| Base commit (verified in Docker) | not yet verified (planning observation: 8.5.1 → `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`) |
| Harbor version (verified) | `0.25.0` (`.venv/bin/harbor --version`, S0.2) |
| Manual fixes to date | 0 |
| Open blockers | none. Note: `docs/submission_template/` and `docs/google_doc_notes.md` were not present at 2026-11-30 (needed by S0.2) |
| Target dates | P0 MVP within about 3.5 working days; submission page ending date `06/12/2026 11:55 PM IST` (read as Dec 6, unconfirmed) is slack only |

### Step status
| Step | Status | Entry |
|---|---|---|
| S0.1 | done | Entry 2 |
| S0.2 | done | Entry 3 |
| S0.3 | done | Entry 4 |
| S0.4–S0.5 | todo | |
| S1.1–S1.4 | todo | |
| S2.1–S2.8 | todo | |
| S3.1–S3.7 | todo | |
| S4.1–S4.6 | todo | |
| S5.1–S5.4 | todo | |
| S6.1–S6.3 | todo | |
| S7.x (P2) | todo | |

Statuses: `todo` · `in-progress` · `done` (acceptance pasted) · `partial` · `blocked`. Split rows per step as work starts.

---

## Entry template (copy and fill in for every step)

~~~markdown
### Entry <n>: S<x>.<y> <step title>. <YYYY-MM-DD HH:MM> (<assistant/model>)
**Status:** done | partial | blocked
**What was done:**
- …
**Files changed:**
- path/to/file (created | modified | deleted): short reason
**Commands run and real results:**
```text
$ <command>
<trimmed real output>
```
**Acceptance check:** `<exact command from plan.md>`. PASSED | FAILED
```text
<pasted output proving it>
```
**Deviations from plan / amendments:**
- none | "Amendment: changed X in plan.md §Y because Z"
**PDF conflicts or new Harbor facts discovered:**
- none | … (also recorded in plan.md §1.4 / docs/harbor-notes.md)
**Manual fixes to generated outputs:**
- none | … (also appended to evidence/manual_fixes.jsonl)
**Open issues:**
- …
**Exact next step:** S<x>.<y>: <title>. <one-line pointer to what to do first>
~~~

---

## Log

### Entry 0: S-1 Planning. 2026-11-30 (GitHub Copilot)
**Status:** done
**What was done:**
- Read the full PDF (4 pages) and wrote `plan.md` and this `HANDOFF.md`. No project code was written.
- Checked a few facts to ground the plan (read-only network queries).
**Files changed:**
- plan.md (created)
- HANDOFF.md (created)
**Commands run and real results:**
```text
$ /tmp/pdfenv/bin/python -c "<pypdf extract>"   # temp venv outside the workspace
PAGES 4   (text reviewed in full)

$ git ls-remote --tags https://github.com/pallets/click | grep 8.5.1
57292a92a56908efe3fd1e5bfaaea4a658181aa8        refs/tags/8.5.1
cf19179e8e2fd54c601378cec9e0d21bb12b6fb1        refs/tags/8.5.1^{}

$ curl -s https://pypi.org/pypi/harbor/json   # summarized
latest 0.27.0; requires_python >=3.12; 0.25.x stable releases: 0.25.0 only (others are 0.25.1.dev*)
```
**Acceptance check:** n/a (planning step)
**Deviations from plan / amendments:** none
**PDF conflicts or new Harbor facts discovered:** see plan.md §1.4 (C1–C8) and §1.6 (H1–H8 to verify). Most important: the web docs say the "separate" verifier mode does not inherit the agent's changes, so we must use shared mode (A6).
**Manual fixes to generated outputs:** none
**Open issues:** plan.md §1.5 open questions 1–7 (deadline, Google Doc task.toml fields, F2P/P2P format, judge host arch, LLM provider/quota, video format, allowed patch paths).
**Exact next step:** S0.1: Project skeleton. Create `pyproject.toml`, `Makefile`, `src/specforge/cli.py` and the rest per plan.md Phase 0, then run `make setup && .venv/bin/specforge --version && make test`.

### Entry 1: S-0.5 Amendments. 2026-11-30 (GitHub Copilot)
**Status:** done
**What was done:**
- Applied six user-requested amendments to `plan.md`. Plan-only session, no project code.
- Initialised the local git repo and committed `plan.md` and `HANDOFF.md`.
**Files changed:**
- plan.md (modified): amendments below
- HANDOFF.md (modified): rules item 2, state board, this entry
**Commands run and real results:**
```text
$ ls docs docs/submission_template
ls: cannot access 'docs': No such file or directory
ls: cannot access 'docs/submission_template': No such file or directory
$ git status
fatal: not a git repository (or any of the parent directories): .git
```
**Acceptance check:** n/a (planning step). The commit `S-0.5: amendments` was created; see `git log -1`.
**Deviations from plan / amendments:**
- Amendment 1: §1.5 Q1 now records the submission-page ending date `06/12/2026 11:55 PM IST` (read as Dec 6, unconfirmed). The P0 MVP target stays at about 3.5 working days, and Dec 6 is slack only. Also added to the state board.
- Amendment 2: §6 (plus the audience line, §8 item 1 and HANDOFF rule 2) now allows up to 3 adjacent steps per session, each with its own acceptance check, HANDOFF entry and commit, and a stop at the first failure.
- Amendment 3: Phase 4 now has an ordering rule: when time is short, S5.1 kind 1 (hunk-revert mutation) runs before S4.5 (docs). Mirrored in §5 cut line.
- Amendment 4: S2.5 test lint limits the exact-string rule to message-like literals (more than 3 chars and containing a space or punctuation). Added as assumption A13 in §1.3, plus unit cases for the predicate.
- Amendment 5: S4.1 accepts 3 categories when fewer than 4 can be validated and logs the reason under "Diversity exceptions" in `evidence/REPORT.md` instead of blocking. Updated the S4.1 acceptance and the §7.1 Phase 4 checklist.
- Amendment 6: added §1.5 Q8 (the submission template in `docs/submission_template/` and the Google Doc notes in `docs/google_doc_notes.md`). S0.2 must read both, reconcile A7/A8 and log PDF conflicts in §1.4. S0.2 files and acceptance updated.
**PDF conflicts or new Harbor facts discovered:** none
**Manual fixes to generated outputs:** none
**Open issues:**
- `docs/submission_template/` and `docs/google_doc_notes.md` do not exist in the workspace yet. The user must add them before S0.2. Otherwise S0.2 logs "source missing" and keeps A7/A8.
- The date `06/12/2026` is read as DD/MM (Dec 6); unconfirmed.
- The PDF and its `:Zone.Identifier` file are left untracked (not committed).
**Exact next step:** S0.1: Project skeleton. Create `pyproject.toml`, `Makefile`, `src/specforge/cli.py` and the rest per plan.md Phase 0, then run `make setup && .venv/bin/specforge --version && make test`.

### Entry 2: S0.1 Project skeleton. 2026-11-30 (GitHub Copilot, Claude Opus 5.5)
**Status:** done
**What was done:**
- Created the Python package skeleton (src layout, setuptools, console script `specforge`), an argparse CLI with `--version`, a smoke unit test, and Makefile targets `setup test lint check-env clean docker-clean` (`lint`, `check-env`, `docker-clean` are stubs, extended in S0.2/S1.4).
- `.gitignore` covers `work/ runs/ .venv/ .env` plus `__pycache__`, `*.egg-info`, `.pytest_cache`, `*:Zone.Identifier`. The existing local `.env` is now ignored and was not committed or printed (only key names inspected).
- Fixed a setuptools `project.license` deprecation warning by using the SPDX string `license = "MIT"` and `setuptools>=77`.
**Files changed:**
- pyproject.toml (created): package metadata, `dev` extra with `pytest==8.3.4`, console script
- Makefile (created): setup/test/lint/check-env/clean/docker-clean
- src/specforge/__init__.py (created): `__version__ = "0.1.0"`
- src/specforge/cli.py (created): argparse entry point with `--version`
- tests/test_smoke.py (created): `--version` output and no-arg help
- .gitignore, .env.example (key names only), LICENSE (MIT, A11), README.md (stub) (created)
- HANDOFF.md (modified): state board, step table, this entry
**Commands run and real results:**
```text
$ which python3.12 docker git make; python3.12 --version
/usr/bin/python3.12 /usr/bin/docker /usr/bin/git /usr/bin/make
Python 3.12.3
$ make lint check-env
.venv/bin/python -m compileall -q src tests
Python 3.12.3
git version 2.43.0
Docker version 29.9.1, build dfc520d
```
**Acceptance check:** `make setup && .venv/bin/specforge --version && make test` (run after `rm -rf .venv`). PASSED
```text
python3.12 -m venv .venv
.venv/bin/pip install --quiet --upgrade pip
.venv/bin/pip install --quiet -e ".[dev]"
specforge 0.1.0
.venv/bin/python -m pytest -q
..                                                                       [100%]
2 passed in 0.01s
EXIT=0
```
**Deviations from plan / amendments:**
- none. `make lint` is a `compileall` stub because no linter is pinned yet.
**PDF conflicts or new Harbor facts discovered:**
- none
**Manual fixes to generated outputs:**
- none
**Open issues:**
- `docs/` (PDF and `innodata_hackathon_reference.md`) is still untracked; not committed in this step. Decide whether to commit `docs/innodata_hackathon_reference.md` so fresh clones have it.
- `docs/submission_template/` and `docs/google_doc_notes.md` are still missing (needed by S0.2; otherwise logged as "source missing").
**Exact next step:** S0.2: Install and interrogate Harbor 0.25.0. Add `harbor==0.25.0` to deps, extend `make check-env`, then read `harbor --help` and `site-packages/harbor/**` for H1–H8 into `docs/harbor-notes.md`.

### Entry 3: S0.2 Install and interrogate Harbor 0.25.0. 2026-11-30 (GitHub Copilot, Claude Opus 5.5)
**Status:** done
**What was done:**
- Added `harbor==0.25.0` as a dependency, wrote `requirements.lock` (`pip freeze --exclude-editable`, 95 lines) and made `make setup` install with `-c requirements.lock`.
- `make check-env` now prints python/git/docker/harbor versions and fails if python < 3.12, the Docker daemon is down (`docker info`), or harbor is not 0.25.x. Added `make lock`.
- Captured `harbor --help`, `harbor run --help`, `harbor task --help`, `harbor tasks --help`, `harbor lint --help`, `harbor check --help` (raw copies in gitignored `work/harbor-help/`). Read the installed source for H1–H8 and recorded each with file:line evidence in `docs/harbor-notes.md`.
- Ran a `harbor lint` probe on two scratch tasks (gitignored `work/lintprobe/`) to confirm how `base_commit` placement and shared mode are treated.
**Files changed:**
- pyproject.toml (modified): `dependencies = ["harbor==0.25.0"]`
- Makefile (modified): real `check-env`, new `lock`, setup uses the lock as constraints
- requirements.lock (created)
- docs/harbor-notes.md (created): H1–H8 table, lint probe, consequences, reconciliation section
- plan.md (modified): §1.4 C9 and C10, §1.6 verification pointer
- HANDOFF.md (modified): state board, step table, this entry
**Commands run and real results:**
```text
$ make lock && grep -iE "^(harbor|pytest|litellm|pydantic|typer)==" requirements.lock
harbor==0.25.0
litellm==1.111.1
pydantic==2.14.4
pytest==8.3.4
typer==0.29.3
$ grep -ciE "flask|django" requirements.lock
0
$ harbor lint work/lintprobe/top work/lintprobe/meta --json   (both: [verifier] environment_mode="shared")
shared-verifier       .../meta/task.toml
shared-verifier       .../top/task.toml
unknown-config-field  .../top/task.toml  "Unknown field 'base_commit'; remove or correct it."
EXIT=1
$ python -c "TaskConfig.model_validate_toml(<top>)"
top-level loads OK; dump has base_commit: False
$ rm -rf .venv && make setup && make test
2 passed in 0.01s
```
**Acceptance check:** `.venv/bin/harbor --version` = 0.25.0; every H1–H8 has a verified value in `docs/harbor-notes.md`; reconciliation states A7/A8; `make check-env` exits 0. PASSED
```text
0.25.0
H1 rows: 8
H2 rows: 9
H3 rows: 3
H4 rows: 6
H5 rows: 5
H6 rows: 3
H7 rows: 1
H8 rows: 2
| A7 (task.toml fields) | **source missing**, default kept | ...
| A8 (F2P/P2P format) | **source missing**, default kept | ...
python 3.12.3
git version 2.43.0
Docker version 29.9.1, build dfc520d
docker server 29.9.1 (linux/x86_64)
harbor 0.25.0
EXIT=0
```
**Deviations from plan / amendments:**
- Amendment: plan.md §1.4 gains C9 (lint `shared-verifier` vs A6) and C10 (`base_commit` location), and §1.6 gains a pointer to the verified notes. A6 and A7 are unchanged.
- `make setup` now installs with `-c requirements.lock` (reproducibility; not in the plan text, no behaviour change).
**PDF conflicts or new Harbor facts discovered:**
- Default verifier mode in 0.25.0 is **shared** (`verifier_mode.py:29-31`), unlike the `harbor task init` scaffold described in the web docs. We still write it explicitly.
- `harbor lint` (static, free) exists and flags shared mode by default; `harbor check` is an LLM rubric check (costs money; not used for now).
- `-o` is `--jobs-dir`; results land in `<-o>/<timestamp job_name>/<task[:32]>__<7 chars>/result.json`, reward at `.verifier_result.rewards.reward`.
- C10: the PDF's "under `base_commit`" vs Harbor dropping unknown top-level keys. Kept under `[metadata]`.
**Manual fixes to generated outputs:**
- none
**Open issues:**
- `docs/submission_template/` and `docs/google_doc_notes.md` still missing; A7/A8 remain defaults ("source missing").
- H7 (`--ae` reaching `solve.sh`) is only read from source, not tested at runtime (P2 only).
- `docs/` reference files (PDF, `innodata_hackathon_reference.md`) remain untracked.
**Exact next step:** S0.3: Harbor smoke task. Create `fixtures/harbor_smoke/` (python-slim, `[verifier] environment_mode = "shared"`, `solve.sh` writes a file, `test.sh` checks it and writes `/logs/verifier/reward.txt`), then run the PDF nop/oracle commands with `-o runs/smoke/{nop,oracle}` and read `.verifier_result.rewards.reward` from the trial `result.json`.

### Entry 4: S0.3 Harbor smoke task. 2026-11-30 (GitHub Copilot, Claude Opus 5.5)
**Status:** done
**What was done:**
- Created the hand-built fixture `fixtures/harbor_smoke/`: `python:3.12-slim` pinned by manifest-list digest, `WORKDIR /app`, explicit `[verifier] environment_mode = "shared"`, `solve.sh` writes `/app/hello.txt`, `test.sh` checks it and always writes `/logs/verifier/reward.txt`.
- Ran the PDF nop and oracle commands verbatim and read the rewards from each trial's `result.json`.
- Recorded the runtime layout (H5) and the real `--no-delete` behaviour (H6) in `docs/harbor-notes.md`.
**Files changed:**
- fixtures/harbor_smoke/{task.toml, instruction.md, environment/Dockerfile, solution/solve.sh, tests/test.sh} (created; scripts chmod +x)
- docs/harbor-notes.md (modified): H5 runtime layout row, H6 `--no-delete` row, "Smoke task (S0.3)" section
- plan.md (modified): S1.4 acceptance wording (amendment below)
- HANDOFF.md (modified): state board, step table, this entry
**Commands run and real results:**
```text
$ docker buildx imagetools inspect python:3.12-slim --format '{{json .Manifest.Digest}}'
"sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016"
$ .venv/bin/harbor lint --ignore shared-verifier fixtures/harbor_smoke
LINT_EXIT=0
$ docker ps -a   (after both runs; Harbor containers)
(none)
$ docker images | grep -iE "smoke"
harbor_smoke__yqal6er__env-main:latest  6eafa43a9207
harbor_smoke__jvubsxh__env-main:latest  739d35f03c49
$ job result.json keys (oracle)
['finished_at', 'id', 'n_total_trials', 'started_at', 'stats', 'updated_at']
stats.evals.oracle__adhoc: n_trials 1, n_errors 0, metrics [{"mean": 1.0}], reward_stats {"reward": {"1.0": ["harbor_smoke__jvubsxh"]}}
```
**Acceptance check:** `harbor run -p fixtures/harbor_smoke -a nop -k 1 -o runs/smoke/nop --no-delete -y` gives 0.0 and the same with `-a oracle` gives 1.0, read from the H5 files. PASSED
```text
$ .venv/bin/harbor run -p fixtures/harbor_smoke -a nop -k 1 -o runs/smoke/nop --no-delete -y
│      1 │          0 │ 0.000 │
Results written to runs/smoke/nop/2026-11-30__17-00-13/result.json
RUN_EXIT=0
$ .venv/bin/harbor run -p fixtures/harbor_smoke -a oracle -k 1 -o runs/smoke/oracle --no-delete -y
│ 1.0    │     1 │
Results written to runs/smoke/oracle/2026-11-30__17-00-54/result.json
RUN_EXIT=0
== nop trial dir: runs/smoke/nop/2026-11-30__17-00-13/harbor_smoke__YQaL6eR/
verifier: reward.txt  test-stdout.txt      agent: (empty)
reward = 0.0 | mode = shared | exception = None
0.0
smoke verifier: reward=0.0
== oracle trial dir: runs/smoke/oracle/2026-11-30__17-00-54/harbor_smoke__jvubsxh/
verifier: reward.txt  test-stdout.txt      agent: oracle.txt
reward = 1.0 | mode = shared | exception = None
1.0
smoke verifier: reward=1.0
```
**Deviations from plan / amendments:**
- Amendment: plan.md S1.4 acceptance now says `make docker-clean` removes leftover containers **and `<trial>__env-main` images**, checked with `docker ps -a` and `docker images`. Reason: in 0.25.0 `--no-delete` runs `docker compose down` (containers gone) and keeps images (`docker.py:1187-1220`), so the original "containers" check would be vacuous.
**PDF conflicts or new Harbor facts discovered:**
- `harbor run` exits 0 whether the reward is 0.0 or 1.0; the runner must parse `result.json`.
- Trial dir names keep the task's case (`harbor_smoke__YQaL6eR`) but the compose project/image names are lowercased (`harbor_smoke__yqal6er__env-main`).
- Shared mode works: the verifier saw the oracle's `/app/hello.txt` (confirms A6/H3 at runtime).
**Manual fixes to generated outputs:**
- none (the fixture is hand-built by design, C1)
**Open issues:**
- Two smoke images remain locally (`harbor_smoke__*__env-main`); kept as input for the S1.4 `docker-clean` before/after check.
- `docs/submission_template/` and `docs/google_doc_notes.md` still missing; `docs/` reference files remain untracked.
**Exact next step:** S0.4: Clone click and pin the base commit. Write `scripts/clone_repo.sh` (clone to `work/click`, fetch tags and `main`, resolve `8.5.1^{commit}`) and `config/click.toml` (`tag`, 40-hex `base_commit`, `upstream_main_commit`, `upstream_checked_at`, `license` from `LICENSE.txt`), then run the plan's `test ... && echo OK` check.
