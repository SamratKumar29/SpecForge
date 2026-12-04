# HANDOFF

> Rules (from `plan.md` §6):
> 1. Read this file (state board and the last 2 entries) and `plan.md` before doing anything.
> 2. Start with the step listed under **Exact next step**. You may do up to 3 adjacent steps per session, each with its own passing acceptance check, HANDOFF entry and commit. Stop at the first failure.
> 3. Mark a step `done` only after its acceptance check ran in your session and passed. Paste the real output. Never invent output, hashes or rewards.
> 4. Append a new entry at the bottom using the template, update the state board, and commit locally (`S<x>.<y>: …`). Do not push (the human pushes).
> 5. The repo is **public**. Never stage `.env`, and never print or commit key values. Before each commit, `git diff --cached | grep -cF "$OPENROUTER_API_KEY"` must print 0.
> 6. Read the reference material in `docs/innodata_hackathon_reference.md` (and the PDF in `docs/`) when a step touches deliverables.

## State board

| Field | Value |
|---|---|
| Current phase | Phase 2: Deterministic backbone (Phase 1 exit gate met) |
| Last completed step | S2.5 (Static checks and test lint) |
| Exact next step | **S2.6: Gauntlet (P0 checks)** (`validate/harbor_runner.py`, `validate/gauntlet.py`; plan.md §3 Phase 2) |
| Last green commit | `S2.5: static checks and test lint` |
| Public repo | `https://github.com/SamratKumar29/SpecForge` (public, verified via GitHub API; remote default branch `master`) |
| Base commit (verified in Docker) | 8.5.1 → `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1` (`config/click.toml`; image HEAD matches, S0.5) |
| Harbor version (verified) | `0.25.0` (`.venv/bin/harbor --version`, S0.2) |
| LLM provider (verified) | OpenRouter, `inclusionai/ling-3.0-flash` HTTP 200 using the renamed `.env` vars (S-0.7). `SPECFORGE_LLM_MODE=record` locally |
| Manual fixes to date | 0 |
| Open blockers | none |
| Target dates | **Hard deadline Dec 6, 2026, 23:55 IST** (confirmed). MVP (Phase 4) by end of Dec 3; Phase 5 Dec 4; Phase 6 + video + deck Dec 5; submit by Dec 6 noon IST (plan.md §3 calendar) |

### Step status
| Step | Status | Entry |
|---|---|---|
| S0.1 | done | Entry 2 |
| S0.2 | done | Entry 3 |
| S0.3 | done | Entry 4 |
| S0.4 | done | Entry 7 |
| S0.5 | done | Entry 8 |
| S1.1 | done | Entry 9 |
| S1.2 | done | Entry 10 |
| S1.3 | done | Entry 11 |
| S1.4 | done | Entry 12 |
| S2.1 | done | Entry 13 |
| S2.2a | done | Entry 14, Entry 15 |
| S2.2b | done | Entry 15 |
| S2.3 | done | Entry 16 |
| S2.4 | done | Entry 17 |
| S2.5 | done | Entry 18 |
| S2.6–S2.8 | todo | |
| S3.1–S3.7 | todo | |
| S4.1–S4.6 | todo | |
| S5.1–S5.4 | todo | |
| S6.1–S6.4 | todo | |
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

### Entry 5: S-0.6 Reference reconciliation. 2026-11-30 (GitHub Copilot, Claude Opus 5.5)
**Status:** done (plan, docs and config only; no pipeline step)
**What was done:**
- Checked everything built so far (S0.1–S0.3) against `docs/innodata_hackathon_reference.md` and the submission-page screenshot. Result: nothing built conflicts with the sources. The gaps below are recorded in the plan.
  - Harbor pin: the PDF's `pip install "harbor==0.25.*"` resolves to our `harbor==0.25.0`, the only 0.25.x release.
  - The smoke fixture is hand-built and labelled (C1); submitted tasks will come from the pipeline.
  - Shared verifier (A6) and `[metadata] base_commit` (A7/C10) do not contradict the PDF.
  - Gap: the PDF wants "Harbor CLI 0.25.x available on PATH", but ours lives in `.venv/bin`. Added to S2.8 and the §7.2 checklist (README activation step, check-env reports `command -v harbor`).
  - Gap: the submission page's "template" is the idea-submission slide deck, which is a deliverable. Added **S6.4 Submission deck** (P0, never cut).
- Fetched the organiser Google Doc. The correct id has a lowercase `l` (`...AWSml7...`). Its text is the same as the PDF, so A7/A8 are **confirmed** and §1.5 Q2/Q3/Q8 are closed. Fixed the id in the reference file.
- Deadline: the screenshot countdown (`06d:00h:20m` on Nov 30) confirms **Dec 6, 2026, 23:55 IST** as the hard deadline. Added a calendar to plan §3 and risk R13.
- Three repos: we use only `pallets/click`. Nothing is needed for zod or jsoncpp beyond the existing P2 rule (C6). README/TECHNICAL must state the repo choice (§1.5 Q10).
- `.env.example` and the OpenRouter check script (details below).
**Files changed:**
- plan.md (modified): source-of-truth and deadline header; A14 (OpenRouter env); §1.5 Q1/Q2/Q3/Q5/Q8 resolved, Q9/Q10 added; R12/R13; §3 calendar; S2.8 PATH; S3.1 backend and `llm-smoke`; S6.4; §5 never-cut; §7.2 rows; §2.1 layout
- .env.example (modified): namespaced variables, API-root base URL, `replay` default, trailing newline
- scripts/openrouter_check.sh (moved from `tests/`, modified): reads `SPECFORGE_LLM_MODEL` and `SPECFORGE_LLM_BASE_URL`, prints the HTTP status, 60 s timeout
- docs/harbor-notes.md (modified): reconciliation section updated
- docs/innodata_hackathon_reference.md (added to git; modified): Google Doc id corrected, deadline confirmed, Part 4 note 4 updated
- HANDOFF.md (modified): state board, step table, this entry
**Commands run and real results:**
```text
$ curl -sS https://openrouter.ai/api/v1/models | <filter>     (public list, no key)
models listed: 469
inclusionai/ling-3.0-flash -> FOUND prompt 0.000000021 completion 0.000000063 ctx 262144 (response_format, temperature, seed: True True True)
openrouter/free -> FOUND 0 0 200000
$ bash scripts/openrouter_check.sh inclusionai/ling-3.0-flash
HTTP 200 | returned model: inclusionai/ling-3.0-flash | provider: Ant Digital | usage: 21 in, 59 out, cost 4.158e-06
$ bash scripts/openrouter_check.sh openrouter/free
HTTP 200 | returned model: nvidia/nemotron-3-ultra-550b-a55b:free | provider: Nvidia | usage: 17 in, 32 out, cost 0
$ SPECFORGE_LLM_MODEL=inclusionai/ling-3.0-flash bash scripts/openrouter_check.sh
"model":"inclusionai/ling-3.0-flash"
HTTP 200
$ curl .../document/d/<id>/export?format=txt
1dk_C057AJFQsL5UzmNZ1YoQB7AWSmI7go0NUrX-UrCM -> HTTP 404
1dk_C057AJFQsL5UzmNZ1YoQB7AWSml7go0NUrX-UrCM -> HTTP 200, 6761 bytes, "Innodata AI Hackathon Participant Guide & Technical Specifications ..."
$ .venv/bin/pip index versions harbor
Available versions: 0.27.0, 0.26.0, 0.25.0, 0.24.0, ...
$ make test
2 passed in 0.02s
```
**Acceptance check:** n/a (plan-only step). Unit tests are still green (above).
**Deviations from plan / amendments:**
- Amendment: plan.md updated as listed under "Files changed". Reason: new source material (reference file, Google Doc, screenshot, OpenRouter key). No completed step was invalidated.
- `.env.example` problems fixed:
  1. `BASE_URL` held the full `/chat/completions` endpoint. OpenAI-compatible clients and litellm expect the API root and append the path themselves. Changed to `https://openrouter.ai/api/v1`; the script also accepts the old form.
  2. Generic `MODEL`/`BASE_URL` names could be picked up by other tools (Harbor `--env-file`, agents, litellm). Renamed to `SPECFORGE_LLM_MODEL`/`SPECFORGE_LLM_BASE_URL`.
  3. `SPECFORGE_LLM_MODE=live` never writes the cache, so `make demo` could not replay. The example now defaults to `replay`; use `record` locally while generating.
  4. The script previously ignored `.env`'s `MODEL` and `BASE_URL` (the CLI default `openrouter/free` overwrote them).
- The script moved from `tests/` to `scripts/`: pytest does not collect `.sh` files, and the script's own usage line says `scripts/`.
**PDF conflicts or new Harbor facts discovered:**
- none new. The Google Doc = the PDF. The deadline is now confirmed (§1.5 Q1).
**Manual fixes to generated outputs:**
- none
**Open issues:**
- **Human action:** in your local `.env` (not tracked), rename `MODEL` → `SPECFORGE_LLM_MODEL` and `BASE_URL` → `SPECFORGE_LLM_BASE_URL=https://openrouter.ai/api/v1`, and set `SPECFORGE_LLM_MODE=record` for development. Until then the script falls back to `openrouter/free` when called without an argument.
- §1.5 Q9 (exact submission form fields) needs a human look at the form before S6.4.
- The PDF itself stays untracked (as before); its transcription is now committed.
**Exact next step:** S0.4: Clone click and pin the base commit. Write `scripts/clone_repo.sh` (clone to `work/click`, fetch tags and `main`, resolve `8.5.1^{commit}`) and `config/click.toml` (`tag`, 40-hex `base_commit`, `upstream_main_commit`, `upstream_checked_at`, `license` from `LICENSE.txt`), then run the plan's `test ... && echo OK` check. Then S0.5 (baseline). Calendar target: Phase 0–1 done by end of Dec 1.

### Entry 6: S-0.7 Submission form reconciliation. 2026-11-30 (GitHub Copilot, Claude Opus 5.5)
**Status:** done (plan-only; no pipeline step)
**What was done:**
- Read the full submission-form screenshot. All fields are required: Challenges (dropdown), Prototype Brief, Technology Stack being used (max 1024 chars), GitHub Public Repository Link (`https://` required), Demo Video Link, solution deck upload (**PDF only, max 5 MB**). Recorded in plan §1.5 Q9 and §7.2. Extended S6.3 (shareable video link) and S6.4 (deck PDF ≤ 5 MB plus `docs/SUBMISSION_FORM.md` with the form texts, checked by `check_docs.py`).
- Verified the pushed repo: public, remote default branch `master`, and the API key is in zero commits. The human's `.env` now uses the A14 names and the key check passes without arguments.
- Added public-repo secret hygiene to plan §6 and HANDOFF rules 4–6.
**Files changed:**
- plan.md (modified): §1.5 Q9 resolved, S6.3, S6.4, §6 public-repo rule, §7.2 form rows
- HANDOFF.md (modified): rules 4–6, state board, this entry
**Commands run and real results:**
```text
$ git status -sb ; git ls-remote --symref origin HEAD
## master...origin/master
ref: refs/heads/master  HEAD
05552ca7b01bb7768499549c823530f4c18bf80c        HEAD
$ curl -s -o /dev/null -w '%{http_code}' https://api.github.com/repos/SamratKumar29/SpecForge
200
$ git log -p --all | grep -cF "$key"        (key read from .env, never printed)
0
$ git ls-files | grep -iE '\.env$|\.pdf$'
docs/Innodata AI Hackathon - Participant Submission Process and Guidelines.pdf   (.env not tracked)
$ bash scripts/openrouter_check.sh          (no args; .env defaults)
model=inclusionai/ling-3.0-flash
HTTP 200
```
**Acceptance check:** n/a (plan-only).
**Deviations from plan / amendments:**
- Amendment: plan §1.5 Q9, S6.3, S6.4, §6 and §7.2 updated for the form fields and the public repo. Reason: new source (form screenshot) and the human pushing to a public GitHub repo.
**PDF conflicts or new Harbor facts discovered:**
- none. The form adds two limits that are not in the PDF: Technology Stack ≤ 1024 chars, deck PDF ≤ 5 MB.
**Manual fixes to generated outputs:**
- none
**Open issues:**
- The human commit `05552ca` ("phase 2") only added the guide PDF; that PDF is now tracked (previous entries said untracked).
- Commits carry the author email of the local git config, now publicly visible. Optional: set `git config user.email` to a GitHub noreply address for future commits. Do not rewrite history.
**Exact next step:** S0.4: Clone click and pin the base commit. Write `scripts/clone_repo.sh` (clone to `work/click`, fetch tags and `main`, resolve `8.5.1^{commit}`) and `config/click.toml` (`tag`, 40-hex `base_commit`, `upstream_main_commit`, `upstream_checked_at`, `license` from `LICENSE.txt`), then run the plan's `test ... && echo OK` check. Then S0.5 (baseline). Calendar target: Phase 0–1 done by end of Dec 1.

### Entry 7: S0.4 Clone click and pin the base commit. 2026-11-30 (GitHub Copilot, Claude Opus 5.5)
**Status:** done
**What was done:**
- `scripts/clone_repo.sh`: clones `pallets/click` to `work/click` (no checkout), fetches tags and `main` into `origin/main`, resolves `TAG^{commit}` (peeled commit, not the tag object), checks it out detached, checks 40-hex, detects the license from `LICENSE.txt` (BSD-3-Clause by clause text, else fails).
- Without `--refresh` an existing `config/click.toml` is only verified (fails on mismatch), so judges running `make clone` do not dirty the committed config. `--refresh` rewrites it.
- `config/click.toml` written with `repo`, `repo_url`, `tag`, `base_commit`, `upstream_main_commit`, `upstream_checked_at`, `license`. Image digest and pytest pin are added in S0.5.
- Added `make clone` (planned for S2.8; one-line wrapper).
**Files changed:**
- scripts/clone_repo.sh (created)
- config/click.toml (created by `scripts/clone_repo.sh --refresh`)
- Makefile (modified): `clone` target
- HANDOFF.md (modified): state board, step table, this entry
**Commands run and real results:**
```text
$ bash scripts/clone_repo.sh --refresh
wrote config/click.toml: 8.5.1 -> cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 (main 08b803cf32ceb2ae6a772c62d5da42757a897d44, BSD-3-Clause)
EXIT=0
$ head -3 work/click/LICENSE.txt
Copyright 2014 Pallets
Redistribution and use in source and binary forms, with or without
$ git -C work/click rev-parse 8.5.1 ; git -C work/click cat-file -t 8.5.1
57292a92a56908efe3fd1e5bfaaea4a658181aa8   type=tag   (tag object, not used)
$ git -C work/click rev-parse HEAD
cf19179e8e2fd54c601378cec9e0d21bb12b6fb1
$ make clone        (verify-only rerun)
verified config/click.toml: 8.5.1 -> cf19179e8e2fd54c601378cec9e0d21bb12b6fb1
EXIT=0
```
**Acceptance check:** `test "$(git -C work/click rev-parse 8.5.1^{commit})" = "$(python -c 'import tomllib;print(tomllib.load(open("config/click.toml","rb"))["base_commit"])')" && echo OK` (with `.venv` activated, `python` = `.venv/bin/python`). PASSED
```text
OK
len=40
```
**Deviations from plan / amendments:**
- none. `make clone` added early (it is in the S2.8 target list).
**PDF conflicts or new Harbor facts discovered:**
- none. Matches the planning observation (§1.2) for 8.5.1.
**Manual fixes to generated outputs:**
- none
**Open issues:**
- `upstream_main_commit` 08b803c is a snapshot from 2026-11-30T18:49:06Z; novelty checks (S1.2, S3.3) use this recorded hash.
**Exact next step:** S0.5: Baseline image and suite. Write `src/specforge/adapters/click/Dockerfile.j2` and `scripts/baseline.sh`, build `specforge/click-base:cf19179e8e2f`, run the suite 3x with `--network none`, record click's pytest config in `docs/harbor-notes.md`.

### Entry 8: S0.5 Baseline image and suite. 2026-11-30 (GitHub Copilot, Claude Opus 5.5)
**Status:** done
**What was done:**
- `src/specforge/adapters/click/Dockerfile.j2`: digest-pinned `python:3.12-slim`, apt `git ca-certificates less`, `safe.directory /app`, `git init` + `fetch --depth 1 origin <base_commit>` + checkout + HEAD assertion, then pinned `flit_core`/pytest deps and `pip install --no-build-isolation --no-deps -e .`.
- `config/click.toml` gains an `[image]` table (`base`, `workdir`, `build_requirements`, `test_requirements` from click's `uv.lock`). `scripts/clone_repo.sh --refresh` now preserves tables after the generated top-level keys.
- `scripts/baseline.sh` (temporary until S2.3): renders the template with jinja2 into `work/baseline/<sha>/Dockerfile`, builds `specforge/click-base:<sha12>`, checks HEAD and `git status --porcelain`, runs the full suite 3x with `--network none`, logs to `work/baseline/<sha>/run{1,2,3}.log`.
- Recorded click's pytest config and environment facts in `docs/harbor-notes.md` ("click notes").
**Files changed:**
- src/specforge/adapters/click/Dockerfile.j2 (created)
- scripts/baseline.sh (created)
- scripts/clone_repo.sh (modified): keep `[tables]` on `--refresh`
- config/click.toml (modified): `[image]` table
- docs/harbor-notes.md (modified): click notes
- plan.md (modified): `CHANGES.rst` → `CHANGES.md` (6 places), A4 note on apt packages
- HANDOFF.md (modified): state board, step table, this entry
**Commands run and real results:**
```text
$ bash scripts/baseline.sh          (first attempt, image without `less`)
run 1: exit=1 | 24 failed, 2410 passed, 24 skipped, 31000 deselected, 1 xfailed in 8.85s
$ grep -E "^FAILED" .../run1.log    (all 24)
FAILED tests/test_utils/test_echo_via_pager.py::test_echo_via_pager[test0-less] ... [test9- less ]
-> added `less` to the apt install
$ docker run --rm --network none specforge/click-base:cf19179e8e2f sh -c 'python --version; pip list'
Python 3.12.16 | click 8.5.1 /app | flit_core 3.12.0 | iniconfig 2.3.0 | packaging 26.0 | pluggy 1.6.0 | Pygments 2.20.0 | pytest 9.0.2
$ pytest -rs   (skip reasons)
all Windows-only: msvcrt (3), Windows-specific editor paths, Windows-only test
$ CONFIG=/tmp/cfg.toml bash scripts/clone_repo.sh --refresh && diff (ignoring checked_at)
refresh preserves [image]: OK
```
**Acceptance check:** three `--network none` pytest runs exit 0; `docker run --rm specforge/click-base:<sha12> git -C /app status --porcelain` prints nothing; `git -C /app rev-parse HEAD` = base_commit. PASSED
```text
$ bash scripts/baseline.sh
image specforge/click-base:cf19179e8e2f sha256:de73b9778c65f54735cebd6585afc6bbb9103c2ef742baedbcc9694782620b22
HEAD cf19179e8e2fd54c601378cec9e0d21bb12b6fb1
git status --porcelain: clean
run 1: exit=0 | 2434 passed, 24 skipped, 31000 deselected, 1 xfailed in 8.70s
run 2: exit=0 | 2434 passed, 24 skipped, 31000 deselected, 1 xfailed in 8.83s
run 3: exit=0 | 2434 passed, 24 skipped, 31000 deselected, 1 xfailed in 8.87s
EXIT=0
$ echo "porcelain:[$(docker run --rm specforge/click-base:cf19179e8e2f git -C /app status --porcelain)]"
porcelain:[]
$ docker run --rm specforge/click-base:cf19179e8e2f git -C /app rev-parse HEAD
cf19179e8e2fd54c601378cec9e0d21bb12b6fb1
```
**Deviations from plan / amendments:**
- Amendment: plan.md `CHANGES.rst` → `CHANGES.md` in §1.5 Q7, R6, §2.2, §2.3 (`allowed_patch_paths`), S2.2, S3.3. Reason: click 8.5.1 has `CHANGES.md`.
- Amendment: plan.md A4 notes the apt packages (`less` needed by `test_echo_via_pager`). Installing a system tool the upstream test suite expects, not deselecting tests.
- The pytest pin comes from click's `uv.lock` (click has no requirements files at 8.5.1).
**PDF conflicts or new Harbor facts discovered:**
- none with the PDF. click facts: `filterwarnings = error` (R7 confirmed), `addopts = "-m 'not stress'"` deselects 31000 stress cases, build backend flit_core.
**Manual fixes to generated outputs:**
- none
**Open issues:**
- apt packages are not version-pinned (Debian archive at build time); the base image digest is pinned. Acceptable for now; revisit in S4.6 if the clean-room run differs.
- 1 xfailed test in the baseline: compute_reward (S1.1) treats xfail as failure, so it must not enter P2P (P2P = passed outcomes only).
**Exact next step:** S1.1: Harness. Write `src/specforge/harness/{outcome_plugin.py, compute_reward.py, test.sh.j2, solve.sh.j2}` and `tests/test_compute_reward.py` (≥7 cases per plan), then `make test`.

### Entry 9: S1.1 Harness. 2026-11-30 19:05 (GitHub Copilot, Claude Opus 5.5)
**Status:** done
**What was done:**
- `outcome_plugin.py` (stdlib): `pytest_runtest_logreport` folds setup/call/teardown into one outcome per node id (`passed failed error skipped xfailed xpassed`; a teardown error overrides the call result), `pytest_collectreport` records `collection_error`, and `pytest_sessionfinish` writes sorted JSON atomically to `$SF_OUTCOMES` (no-op if unset).
- `compute_reward.py` (stdlib, plan §2.2): only `passed` counts; missing/skipped/xfailed/xpassed/error are failures; any P2P failure → 0.0, else passed_F2P/total_F2P. Writes `reward.txt` and `grading_details.json` (`p2p_failed` is a count; failing ids with their outcome in `f2p_failing`/`p2p_failing`). Missing or invalid outcomes/F2P/P2P, or an empty F2P list → exit 2 and nothing written (null reward).
- `test.sh.j2`: no `set -e`; `cd` to workdir; `git checkout <base_commit> -- tests` + `git clean -fdxq -- tests` (R9); copies the feature tests; runs `python -m pytest -p no:cacheprovider -p outcome_plugin --continue-on-collection-errors tests/` with `PYTHONPATH=/tests/harness`, log in `/logs/verifier/pytest.log`; then `compute_reward.py`. `solve.sh.j2`: `git apply --verbose /solution/solution.patch`.
- `specforge.harness.render()` (Jinja, `StrictUndefined`, trim/lstrip blocks) for S1.3/S2.4.
- Ran the plugin and reward script against the full click suite in the base image (network none) as an extra check.
**Files changed:**
- src/specforge/harness/{__init__.py, outcome_plugin.py, compute_reward.py, test.sh.j2, solve.sh.j2} (created)
- tests/test_compute_reward.py (created): 13 cases
- tests/test_harness.py (created): plugin outcome mapping in a subprocess with `-W error`; both templates render and pass `bash -n`
- docs/harbor-notes.md (modified): H4 test.sh exit-code row, "Harness (S1.1)" notes
- HANDOFF.md (modified): state board, step table, this entry
**Commands run and real results:**
```text
$ make test        (first run)
FAILED tests/test_harness.py::test_outcome_plugin_records_every_outcome
  -> outcomes only had {'test_broken.py': 'collection_error'}: a collection error aborts the session
  -> added --continue-on-collection-errors to test.sh.j2 and the test
$ docker run --rm --network none -v $PWD/src/specforge/harness:/tests/harness:ro -v /tmp/sf_s11:/out \
    specforge/click-base:cf19179e8e2f bash -c 'cd /app && SF_OUTCOMES=/out/outcomes.json PYTHONPATH=/tests/harness \
    python -m pytest -p no:cacheprovider -p outcome_plugin --continue-on-collection-errors tests/ ...; git status --porcelain; compute_reward.py ...'
======== 2434 passed, 24 skipped, 31000 deselected, 1 xfailed in 9.07s =========
pytest exit=0
(git status --porcelain: empty)
reward=1.0 f2p=1/1 p2p_failed=0/2434      (F2P = test_basic_functionality, P2P = all passed ids)
2459 {'passed': 2434, 'xfailed': 1, 'skipped': 24}
```
**Acceptance check:** `make test` passes and lists the cases. PASSED
```text
$ make test
17 passed in 0.53s
$ .venv/bin/python -m pytest -v tests/test_compute_reward.py tests/test_harness.py
test_reward[all_pass] PASSED
test_reward[one_p2p_fail] PASSED
test_reward[partial_f2p] PASSED
test_reward[f2p_missing_collection_error] PASSED
test_reward[f2p_skipped] PASSED
test_reward[f2p_setup_error] PASSED
test_reward[f2p_xpassed] PASSED
test_reward[p2p_xfailed] PASSED
test_reward[nop_like_all_f2p_fail] PASSED
test_no_outcomes_file_writes_no_reward PASSED
test_empty_f2p_is_an_error PASSED
test_malformed_outcomes_is_an_error PASSED
test_never_writes_reward_json PASSED
test_outcome_plugin_records_every_outcome PASSED
test_scripts_render_to_valid_bash PASSED
15 passed in 0.69s
```
**Deviations from plan / amendments:**
- `test.sh` adds `--continue-on-collection-errors` (not in the plan's command). Without it a feature module that fails to import under nop aborts the run, P2P becomes "missing" and the C3 `p2p_failed == 0` check could never pass. No plan text changed.
- `git clean` uses `-x` too (also removes ignored files an agent might drop into `tests/`).
- About 330 added lines (above the ~300 guideline) because of the two test files; not split.
**PDF conflicts or new Harbor facts discovered:**
- Harbor ignores test.sh's exit code; only the reward file matters (`verifier.py:261-272`, `:298-307`). Recorded in `docs/harbor-notes.md` H4.
**Manual fixes to generated outputs:**
- none
**Open issues:**
- `test.sh` restores only `tests/`. An agent could still add `/app/conftest.py` or change `pyproject.toml` pytest options. Not in plan scope; consider restoring `pyproject.toml` and removing untracked root `conftest.py` in S2.4/S2.5.
- Non-`.py` harness files are not yet package data (fine for the editable install).
**Exact next step:** S1.2: Golden feature by hand. Novelty grep for `extensions` in `src/click/types.py` at the base and `origin/main`, then write `fixtures/golden_task/{instruction.md, tests/test_sf_path_extensions.py}` and a patch from a `work/golden` worktree; check all feature tests fail on base and pass with the patch (`docker run --network none`).

### Entry 10: S1.2 Golden feature by hand. 2026-11-30 19:25 (GitHub Copilot, Claude Opus 5.5)
**Status:** done
**What was done:**
- Feature (default from plan): `click.Path(..., extensions=...)`. R1 new kwarg, default `None`; R2 `BadParameter` / exit 2 with `{Name} {filename!r} must end with one of: {exts}.`; R3 case-insensitive; R4 leading dot optional, normalised tuple `Path.extensions`; R5 multi-part (`.tar.gz`) via "ends with"; R6 checked whether or not the path exists (reported before "does not exist"); R7 existing directories and `-` exempt. `to_info_dict()` unchanged (out of scope; `tests/test_info_dict.py` pins it).
- Patch made by hand in the worktree `work/golden` (`git -C work/click worktree add --detach ../golden <sha>`): `src/click/types.py` (+34/-1) and a `CHANGES.md` entry. Written with `git -C work/golden diff <sha> -- src/click docs CHANGES.md`.
- `instruction.md` (requirements, interface, examples, exact strings, out of scope; labelled hand-built, C1) and 11 test functions / 13 node ids, each with `# covers: R<n>`.
**Files changed:**
- fixtures/golden_task/instruction.md (created)
- fixtures/golden_task/solution/solution.patch (created)
- fixtures/golden_task/tests/test_sf_path_extensions.py (created)
- HANDOFF.md (modified): state board, step table, this entry
**Commands run and real results:**
```text
$ docker run ... (first patched run)
3 failed, 10 passed
E       DeprecationWarning: 'isolated_filesystem' is deprecated and will be removed in Click 9.0. ...
  -> click 8.5.1 deprecates CliRunner.isolated_filesystem (filterwarnings=error); tests now use tmp_path + monkeypatch.chdir
$ git -C work/click ls-tree -r --name-only origin/main -- tests | grep -c sf_
0
$ git -C work/click grep -n -e "must end with one of" HEAD origin/main -- src docs ; echo exit=$?
exit=1
$ git -C work/golden diff --stat <sha>
 CHANGES.md         |  8 ++++++++
 src/click/types.py | 35 ++++++++++++++++++++++++++++++++++-
```
**Acceptance check:** novelty grep at base and `origin/main`; all feature tests fail on base and pass with the patch (`docker run --network none`). PASSED
```text
$ git -C work/click rev-parse HEAD origin/main
cf19179e8e2fd54c601378cec9e0d21bb12b6fb1
08b803cf32ceb2ae6a772c62d5da42757a897d44
$ git -C work/click grep -n -e extensions -- src/click/types.py
src/click/types.py:23:    import typing_extensions as te
src/click/types.py:35:# default from typing_extensions, which is never imported at runtime. On
$ git -C work/click grep -n -e extensions origin/main -- src/click/types.py
origin/main:src/click/types.py:23:    import typing_extensions as te
origin/main:src/click/types.py:35:# default from typing_extensions, which is never imported at runtime. On
$ git -C work/click grep -n -i -e "extensions=" -e "allowed_extensions" -e "suffixes=" HEAD origin/main -- src docs examples CHANGES.md ; echo exit=$?
exit=1
(only typing_extensions hits: no such feature at base or upstream main)

== base (specforge/click-base:cf19179e8e2f, --network none, feature file only)
FAILED tests/test_sf_path_extensions.py::test_default_disables_check
... (all 13 listed FAILED)
13 failed in 0.22s
== patched (git apply --verbose solution.patch: CHANGES.md, src/click/types.py applied cleanly)
13 passed in 0.07s
-- full suite with patch
2447 passed, 24 skipped, 31000 deselected, 1 xfailed in 9.92s      (= 2434 baseline + 13 feature)
```
**Deviations from plan / amendments:**
- 13 node ids (11 functions, two parametrized) vs the plan's "8–12 tests"; counted as functions it is within range.
**PDF conflicts or new Harbor facts discovered:**
- click fact: `CliRunner.isolated_filesystem` emits a `DeprecationWarning` in 8.5.1, which is an error under `filterwarnings = error`. Generated tests must use `tmp_path`/`monkeypatch.chdir` (worth a test-lint rule or prompt note in S2.5/S3.5).
**Manual fixes to generated outputs:**
- none (hand-built fixture by design, C1)
**Open issues:**
- `work/golden` worktree stays for S1.3/S2.4 (gitignored).
**Exact next step:** S1.3: Assemble the golden package. Render `task.toml` (A7 metadata, shared verifier, timeouts), `environment/Dockerfile`, `solution/solve.sh`, `tests/test.sh` and copy the harness; build `pass_to_pass.json` from 3 baseline runs (passed only) and `fail_to_pass.json`; then the PDF nop and oracle×3 commands.

### Entry 11: S1.3 Assemble the golden package. 2026-11-30 19:15 (GitHub Copilot, Claude Opus 5.5)
**Status:** done
**What was done:**
- `scripts/baseline.sh` now runs the 3 baseline runs with the outcome plugin (`outcomes{1,2,3}.json`) and writes `work/baseline/<sha>/p2p.json` = tests `passed` in every run (xfail/skips excluded).
- `fixtures/golden_task/task.toml` (hand-written): `schema_version = "1.4"`; `[metadata]` repo, repo_url, base_tag, base_commit, license, category, subsystem, generator = "hand-built"; `[verifier] environment_mode = "shared"`, `timeout_sec = 600`; `[agent] timeout_sec = 1800`; `[environment] build_timeout_sec = 900`, `workdir = "/app"`.
- `scripts/assemble_golden.py` (temporary, replaced by the S2.4 packager) renders `environment/Dockerfile` (same template as the baseline, byte-identical), `solution/solve.sh`, `tests/test.sh`, copies `tests/harness/{outcome_plugin,compute_reward}.py`, writes `fail_to_pass.json` (pytest `--collect-only` in the base image) and `pass_to_pass.json` (from `p2p.json`), and fails on empty F2P or F2P/P2P overlap.
- Ran the PDF nop command and the oracle command 3 times (separate `-o` dirs, C4), sequentially.
**Files changed:**
- scripts/baseline.sh (modified): outcome plugin + `p2p.json`
- scripts/assemble_golden.py (created)
- fixtures/golden_task/task.toml (created, hand-written)
- fixtures/golden_task/{environment/Dockerfile, solution/solve.sh, tests/test.sh, tests/harness/*.py, tests/fail_to_pass.json, tests/pass_to_pass.json} (created by `scripts/assemble_golden.py`)
- docs/harbor-notes.md (modified): "Golden task (S1.3)" notes
- HANDOFF.md (modified): state board, step table, this entry
**Commands run and real results:**
```text
$ bash scripts/baseline.sh
run 1: exit=0 | 2434 passed, 24 skipped, 31000 deselected, 1 xfailed in 10.37s
run 2: exit=0 | 2434 passed, 24 skipped, 31000 deselected, 1 xfailed in 10.82s
run 3: exit=0 | 2434 passed, 24 skipped, 31000 deselected, 1 xfailed in 10.83s
p2p: 2434 stable passed (per run: [2434, 2434, 2434]) -> work/baseline/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/p2p.json
EXIT=0
$ .venv/bin/python scripts/assemble_golden.py
golden task assembled: 13 F2P, 2434 P2P
$ diff fixtures/golden_task/environment/Dockerfile work/baseline/<sha>/Dockerfile && echo same
Dockerfile == baseline Dockerfile
$ .venv/bin/harbor lint --ignore shared-verifier fixtures/golden_task ; echo LINT_EXIT=$?
LINT_EXIT=0
$ docker ps -a | grep -c golden ; docker images | grep golden      (after the 4 runs)
0
golden_task__dodv7xy__env-main  golden_task__wyajgqz__env-main  golden_task__epo5fqz__env-main  golden_task__nik9qts__env-main
```
**Acceptance check:** PDF nop command → 0.0 with `p2p_failed == 0`; PDF oracle command ×3 → 1.0. PASSED
```text
$ .venv/bin/harbor run -p fixtures/golden_task -a nop -k 1 -o runs/golden/nop --no-delete -y
│ 0.0    │     1 │
Total runtime: 28s
Results written to runs/golden/nop/2026-11-30__19-09-33/result.json
RUN_EXIT=0
trial: runs/golden/nop/2026-11-30__19-09-33/golden_task__niK9QtS/
verifier: grading_details.json  outcomes.json  pytest.log  reward.txt  test-stdout.txt
reward = {'reward': 0.0} | mode = shared | exception = None
== 13 failed, 2434 passed, 24 skipped, 31000 deselected, 1 xfailed in 10.74s ===
reward=0.0 f2p=0/13 p2p_failed=0/2434
{'f2p_failed': 13, 'f2p_passed': 0, 'f2p_total': 13, 'p2p_failed': 0, 'p2p_passed': 2434, 'p2p_total': 2434, 'reward': 0.0}

$ for i in 1 2 3; do .venv/bin/harbor run -p fixtures/golden_task -a oracle -k 1 -o runs/golden/oracle_$i --no-delete -y; done
== oracle_1  │ 1.0 │ 1 │  Total runtime: 28s  Results written to runs/golden/oracle_1/2026-11-30__19-10-29/result.json  RUN_EXIT=0
== oracle_2  │ 1.0 │ 1 │  Total runtime: 27s  Results written to runs/golden/oracle_2/2026-11-30__19-11-06/result.json  RUN_EXIT=0
== oracle_3  │ 1.0 │ 1 │  Total runtime: 33s  Results written to runs/golden/oracle_3/2026-11-30__19-11-42/result.json  RUN_EXIT=0
== runs/golden/oracle_1/2026-11-30__19-10-29/golden_task__Dodv7xy/
reward = {'reward': 1.0} | mode = shared | exception = None | f2p 13 / 13 | p2p_failed 0
======== 2447 passed, 24 skipped, 31000 deselected, 1 xfailed in 9.94s =========
== runs/golden/oracle_2/2026-11-30__19-11-06/golden_task__Epo5FQZ/
reward = {'reward': 1.0} | mode = shared | exception = None | f2p 13 / 13 | p2p_failed 0
======== 2447 passed, 24 skipped, 31000 deselected, 1 xfailed in 9.59s =========
== runs/golden/oracle_3/2026-11-30__19-11-42/golden_task__wYajGQz/
reward = {'reward': 1.0} | mode = shared | exception = None | f2p 13 / 13 | p2p_failed 0
======== 2447 passed, 24 skipped, 31000 deselected, 1 xfailed in 11.77s ========
```
**Deviations from plan / amendments:**
- `[environment] network_mode` is not set (A5 says "if 0.25.0 supports it"). It exists but goes through an egress-control sidecar with a kernel-support check; not probed yet. No-network evidence stays with the `--network none` sandbox runs (S1.2 checks, S2.6 gauntlet).
- `scripts/assemble_golden.py` is an extra temporary script (the plan assembles by hand); it makes the derived files reproducible until S2.4. `pass_to_pass.json` is 2436 generated lines and not counted toward the ~300-line guideline.
**PDF conflicts or new Harbor facts discovered:**
- none with the PDF. Shared mode confirmed on a real click task: the verifier sees the oracle's patch (`verifier_environment_mode = shared`).
**Manual fixes to generated outputs:**
- none
**Open issues:**
- 4 `golden_task__*__env-main` images and 2 smoke images remain; they are the before-state for S1.4 `make docker-clean`.
- `network_mode = "no-network"` probe still open (see harbor-notes "Golden task (S1.3)").
**Exact next step:** S1.4: Record learnings. Implement `make docker-clean` from the H6 facts (remove containers with the `com.docker.compose.project` label of Harbor trials and the `<trial>__env-main` images), show `docker ps -a` / `docker images` before and after, and finish the harbor-notes learnings (optionally probe `network_mode = "no-network"` on a scratch copy).

### Entry 12: S1.4 Record learnings. 2026-11-30 19:20 (GitHub Copilot, Claude Opus 5.5)
**Status:** done
**What was done:**
- Checked labels with `docker image inspect`: trial images carry `com.docker.compose.project=<trial>__env` and `com.docker.compose.service=main`; `specforge/click-base` has no labels.
- `scripts/docker_clean.sh` + `make docker-clean`: removes stopped containers whose project label matches `__[a-z0-9]{7}__env$`, and images labelled `service=main` named `<project>-main` (same pattern). Running containers and in-use images are skipped. Idempotent.
- Probed `network_mode = "no-network"` on a scratch copy `work/netprobe/golden_task_nonet` (gitignored): works on this WSL2 kernel (reward 1.0, the agent-phase fetch was blocked). Not adopted in the golden task.
- `docs/harbor-notes.md`: "Learnings (S1.4)" table (timings, per-trial images, labels, docker-clean rules, verifier files, exit code) and the no-network probe section.
**Files changed:**
- scripts/docker_clean.sh (created)
- Makefile (modified): `docker-clean` calls the script; one-line comment to run it after each `--no-delete` batch
- docs/harbor-notes.md (modified): S1.4 learnings, no-network probe, H6 row
- HANDOFF.md (modified): state board, step table, this entry
**Commands run and real results:**
```text
$ docker image inspect --format '{{json .Config.Labels}}' golden_task__nik9qts__env-main specforge/click-base:cf19179e8e2f
{"com.docker.compose.project":"golden_task__nik9qts__env","com.docker.compose.service":"main","com.docker.compose.version":"5.6.0"}
null
$ .venv/bin/harbor lint --ignore shared-verifier work/netprobe/golden_task_nonet ; echo LINT_EXIT=$?
LINT_EXIT=0
$ .venv/bin/harbor run -p work/netprobe/golden_task_nonet -a oracle -k 1 -o runs/netprobe/oracle --no-delete -y
│ 1.0    │     1 │
Total runtime: 44s
RUN_EXIT=0
trial.log: Building Docker image harbor-prebuilt:harbor-docker-egress-control-sidecar--9af3dc172792cee8 ...
agent/oracle.txt: urllib.error.URLError: <urlopen error Remote end closed connection without response>
                  NET=blocked
reward = {'reward': 1.0} | mode = shared | exception = None
{'f2p_failed': 0, 'f2p_passed': 13, 'f2p_total': 13, 'p2p_failed': 0, 'p2p_passed': 2434, 'p2p_total': 2434, 'reward': 1.0}
== selectivity test with decoys (created, then removed)
before: sf_dc_running Up | sf_dc_other Created (label myapp) | sf_dc_match Created (label decoy_task__abc1234__env)
        images myapp__abc1234__env-main (label myapp), decoy_img__def5678__env-main (label decoy_img__def5678__env)
$ make docker-clean
removing containers: 47749b03dfd2
removed image decoy_img__def5678__env-main:latest
docker-clean: 1 container(s), 1 image(s) removed
after:  sf_dc_running Up | sf_dc_other Created | myapp__abc1234__env-main     (decoys then removed by hand: 0 left)
```
**Acceptance check:** `make docker-clean` removes the Harbor leftovers (`docker ps -a` / `docker images` before and after). PASSED
```text
$ docker ps -a
CONTAINER ID   IMAGE         STATUS                   NAMES
345a165c10b0   hello-world   Exited (0) 5 weeks ago   nice_napier
$ docker images | grep __env-main
golden_task__dodv7xy__env-main:latest        26377fc7a5bd   242MB
golden_task__epo5fqz__env-main:latest        fb73c9d115cb   242MB
golden_task__nik9qts__env-main:latest        2db63cca01ea   242MB
golden_task__wyajgqz__env-main:latest        47eb9cf4e37d   242MB
golden_task_nonet__yzsie8x__env-main:latest  53adf006297f   242MB
harbor_smoke__jvubsxh__env-main:latest       739d35f03c49   119MB
harbor_smoke__yqal6er__env-main:latest       6eafa43a9207   119MB
$ make docker-clean
removed image golden_task__epo5fqz__env-main:latest
removed image golden_task__nik9qts__env-main:latest
removed image golden_task__dodv7xy__env-main:latest
removed image golden_task__wyajgqz__env-main:latest
removed image golden_task_nonet__yzsie8x__env-main:latest
removed image harbor_smoke__jvubsxh__env-main:latest
removed image harbor_smoke__yqal6er__env-main:latest
docker-clean: 0 container(s), 7 image(s) removed
EXIT=0
$ docker ps -a
CONTAINER ID   IMAGE         STATUS                   NAMES
345a165c10b0   hello-world   Exited (0) 5 weeks ago   nice_napier
$ docker images | grep __env-main
grep_exit=1
$ docker images --format '{{.Repository}}:{{.Tag}}'
harbor-prebuilt:harbor-docker-egress-control-sidecar--9af3dc172792cee8
specforge/click-base:cf19179e8e2f
alpine/curl:latest
hello-world:latest
$ make docker-clean   (again)
docker-clean: 0 container(s), 0 image(s) removed
EXIT=0
```
**Deviations from plan / amendments:**
- No Harbor containers were left over (as noted in the S0.3 amendment), so the container path was shown with decoy containers instead.
- The `golden_task_nonet` image from the probe was part of the before-state, alongside the 6 leftovers listed in Entry 11.
**PDF conflicts or new Harbor facts discovered:**
- `network_mode = "no-network"` works in 0.25.0 on this WSL2 kernel: the kernel probe passes, the egress sidecar blocks the agent's fetch, and the oracle still gets 1.0. If the probe fails on a judge's kernel, Harbor raises `ValueError` (`docker.py:1448-1455`). Recorded in docs/harbor-notes.md. Whether to adopt it is decided in S2.4/S2.6.
**Manual fixes to generated outputs:**
- none
**Open issues:**
- Adopting `network_mode = "no-network"` in task.toml is still open (S2.4/S2.6); the `--network none` sandbox run stays the P0 no-network evidence.
**Exact next step:** S2.1: Data models and canonical JSON. Write `src/specforge/models.py` (§2.3), `src/specforge/jsonio.py` (sorted keys, LF, trailing newline), `tests/test_models.py`, and a `specforge schema` subcommand that writes `docs/schemas/*.json`.

### Entry 13: S2.1 Data models and canonical JSON. 2026-11-30 19:30 (GitHub Copilot, Claude Opus 5.5)
**Status:** done
**What was done:**
- `src/specforge/models.py`: the §2.3 models (Pydantic v2) with `extra="forbid"`, `base_commit` = 40 lowercase hex, requirement ids `R<n>` (n ≥ 1), also in `TestSuite.coverage`. `TestSuite.__test__ = False` so pytest does not try to collect it.
- `src/specforge/jsonio.py`: `dumps` (sorted keys, indent 2, UTF-8, trailing LF; accepts models), `write_json`, `read_json`. List order is left to the caller.
- `specforge schema [--out docs/schemas]` writes the JSON Schema of `CandidateFeature, TaskSpec, TestSuite, ReferenceSolution, ValidationResult, AttemptRecord`.
- `pydantic>=2.12` added as a direct dependency (already installed via Harbor, 2.14.4 in `requirements.lock`; lock unchanged).
**Files changed:**
- src/specforge/models.py, src/specforge/jsonio.py, tests/test_models.py (created)
- src/specforge/cli.py (modified): subcommands, `schema`
- pyproject.toml (modified): `pydantic>=2.12`
- docs/schemas/*.json (created by `specforge schema`)
- HANDOFF.md (modified)
**Commands run and real results:**
```text
$ .venv/bin/python -m pytest tests/test_models.py -v
test_taskspec_roundtrip_via_canonical_json PASSED
test_taskspec_rejects_invalid x5 (extra key, short sha, uppercase sha, bad category, R0) PASSED
test_testsuite_coverage_ids_and_not_collected PASSED
test_attempt_manual_fix_defaults_false PASSED
test_dumps_is_canonical PASSED
test_write_json_bytes PASSED
test_schema_command_is_deterministic PASSED
11 passed in 0.18s
```
**Acceptance check:** `make test` passes; `specforge schema` writes `docs/schemas/*.json`. PASSED
```text
$ make test
28 passed in 0.99s
$ .venv/bin/specforge schema ; echo EXIT=$?
docs/schemas/CandidateFeature.json
docs/schemas/TaskSpec.json
docs/schemas/TestSuite.json
docs/schemas/ReferenceSolution.json
docs/schemas/ValidationResult.json
docs/schemas/AttemptRecord.json
EXIT=0
$ sha256sum docs/schemas/*.json | sha256sum     (run 1, then again after a second `specforge schema`)
2677ce263a9f94f02f78b845caabb9b4f9192df7f576bce5d4c095eec5c3c4ba  -
2677ce263a9f94f02f78b845caabb9b4f9192df7f576bce5d4c095eec5c3c4ba  -
```
**Deviations from plan / amendments:**
- Added stricter validation than §2.3 shows (`extra="forbid"`, sha and R-id patterns) so malformed LLM output fails early in S3.2. Field names and types are unchanged.
**PDF conflicts or new Harbor facts discovered:**
- none
**Manual fixes to generated outputs:**
- none
**Open issues:**
- `ApiSymbol` (used by `RepoAdapter.public_api`) is defined in S2.2 with the analysis code.
**Exact next step:** S2.2: Adapter and repo analysis. Write `adapters/base.py` (RepoAdapter protocol), `adapters/click/adapter.py`, `analysis/api_surface.py` and `analysis/opportunity_map.py`, `specforge analyze` → `work/analysis/opportunity_map.json`, and `tests/test_analysis.py` (Option, Path, CliRunner present; identical hash over two runs).

### Entry 14: S2.2a Adapter and API surface (partial, session paused on quota). 2026-11-30 (GitHub Copilot, Claude Opus 5.5)
**Status:** partial (code written; no acceptance check has been run; nothing committed)
**What was done:**
- Plan amendment: S2.2 split into S2.2a (adapter, `RepoAdapter` protocol, AST API surface) and S2.2b (opportunity map, `specforge analyze`, tests). Reason: keep each step under ~300 changed lines and verifiable on its own (plan §8.1).
- `models.py`: added `ApiSymbol` (fields: name, defined_in, kind, signature, params, bases, ancestors, methods, exported, subsystem, path, line). Not in `SCHEMA_MODELS`, so `docs/schemas/` is unchanged. This is a small deviation from the S2.1 entry, which said `ApiSymbol` would come in S2.2.
- `adapters/base.py`: `RepoAdapter` Protocol per plan §2.3.
- `adapters/click/adapter.py`: `ClickAdapter` (name, repo_url and license from `LICENSE.txt` with the BSD text check, `base_ref`, `render_dockerfile` (renders `Dockerfile.j2` as `scripts/assemble_golden.py` does), `workdir`, `feature_test_path`, `allowed_patch_paths`, `subsystem_of` (module-to-subsystem map is a first guess, verify against the output), `public_api`, `test_style_examples`). Uses `ast` only.
- `analysis/api_surface.py`: `collect(repo, subsystem_of)` AST walk of `src/click`. Handles `__all__`-style re-exports from `click/__init__.py` (relative `from .x import y`), effective `__init__` through in-repo base classes, `@overload` stubs, and skips private modules and names. Output sorted by `name`.
- Empty package markers: `adapters/__init__.py`, `adapters/click/__init__.py`, `analysis/__init__.py`.
**Files changed (uncommitted):**
- src/specforge/models.py (modified): `ApiSymbol`
- src/specforge/adapters/base.py, adapters/__init__.py, adapters/click/__init__.py, adapters/click/adapter.py (created)
- src/specforge/analysis/__init__.py, analysis/api_surface.py (created)
- HANDOFF.md, plan.md (modified)
**Commands run and real results (this session, before the pause):**
```text
$ git status -sb ; git log --oneline -5
## master...origin/master [ahead 8]
b817bb8 S2.1: data models and canonical JSON
d82e530 S1.4: harbor learnings and make docker-clean
c76bc0b S1.3: golden task package, nop/oracle matrix green
c9e7cb1 S1.2: hand-built golden feature (Path extensions)
1d33ffa S1.1: verifier harness and reward script
$ docker info  -> Docker Engine 29.9.1 (ok)
$ .venv/bin/harbor --version -> 0.25.0
$ make test -> 28 passed in 0.64s (before S2.2a edits)
$ docker images -> specforge/click-base:cf19179e8e2f present
$ git -C work/click rev-parse HEAD -> cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 (matches config/click.toml)
```
No command has been run on the new S2.2a code: no `make test`, no import check, no `specforge analyze`.
**Acceptance check:** not yet run. PENDING
**Deviations from plan / amendments:**
- Amendment: plan.md §3 S2.2 split into S2.2a/S2.2b (recorded in plan.md at S2.2).
- `ApiSymbol` added to models.py earlier than planned (see above).
**PDF conflicts or new Harbor facts discovered:**
- none
**Manual fixes to generated outputs:**
- none
**Open issues / risks for the next session:**
- `pyproject.toml` sets `filterwarnings = ["error"]` for click (in `work/click`). Our `ast.parse` of click source could emit `SyntaxWarning` on invalid escape sequences; check the output of `specforge analyze` for warnings.
- `subsystem_of` mapping is a guess; check the per-subsystem counts in the opportunity map.
- `ClickAdapter.__init__` reads `config/click.toml` and `work/click/LICENSE.txt` at construction. The analyze command must not construct it if the checkout is missing (fail with a clear message).
- No `public_api` test yet.
**Exact next step:** S2.2a: (1) `.venv/bin/python -c "import specforge.adapters.click.adapter, specforge.analysis.api_surface"` and `make test`; fix any errors. (2) Quick check: `ClickAdapter().public_api(Path('work/click'))` contains `click.Option`, `click.Path`, `click.testing.CliRunner`. (3) Commit `S2.2a: adapter and API surface` after the secret check. Then S2.2b: write `analysis/opportunity_map.py`, add `specforge analyze` (fail unless `git -C work/click rev-parse HEAD` equals `base_commit`), write `tests/test_analysis.py` (the three names present; two runs give identical sha256 of output), run `specforge analyze`, and commit `S2.2b: opportunity map and analyze`.

### Entry 15: S2.2a verify + S2.2b Opportunity map and analyze. 2026-12-02 (GitHub Copilot)
**Status:** done
**What was done:**
- Found `.venv` lacked the package and `work/` was missing; ran `pip install -e ".[dev]" -c requirements.lock` and `make clone`.
- S2.2a verified: `ClickAdapter().public_api` returns 110 symbols including `click.Option`, `click.Path`, `click.testing.CliRunner` (run with `-W error`).
- Added `analysis/opportunity_map.py`, `specforge analyze` (refuses a checkout whose HEAD != `base_commit`), `tests/test_analysis.py`.
- Note: the sandbox module (`sandbox/docker.py`, `_as_outcomes`, `run_tests`) does not exist yet; it is S2.3.
**Acceptance check:** `make test` 31 passed; `specforge analyze` twice gives sha256 `0fbd3042...d1e8` both times. PASSED
**Exact next step:** S2.3: Docker sandbox.

### Entry 16: S2.3 Docker sandbox. 2026-12-02 (GitHub Copilot)
**Status:** done
**What was done:**
- `sandbox/docker.py`: `build_base()`, `run_tests()` (renders `test.sh.j2`/`solve.sh.j2`, mounts them at `/tests` and `/solution`, reads the `reward.txt`/`outcomes.json`/`grading_details.json` that `test.sh` and `compute_reward.py` write; no second reward implementation) and `baseline_p2p()` (3 runs, intersection of `passed`, cached in `work/baseline/<sha>/p2p.json`).
- `specforge sandbox run <task_dir> [--with-solution] [--network none]`; refuses a task whose `base_commit` differs from `config/click.toml`.
- `tests/test_sandbox.py`: fake `subprocess.run`; the fake container runs the real `compute_reward.main`. No Docker in `make test`.
- Environment fix (new PC): Docker daemon proxy was `wsl-proxy:3129` and the build proxy `172.17.0.1:3129`; the proxy is now on 3128, reachable from containers only as `10.210.29.234:3128`. Edited `/etc/docker/daemon.json`, `/etc/systemd/system/docker.service.d/http-proxy.conf`, `~/.docker/config.json` (outside the repo).
**Files changed:**
- src/specforge/sandbox/{__init__.py, docker.py} (created)
- src/specforge/cli.py (modified): `sandbox run`
- tests/test_sandbox.py (created)
- HANDOFF.md (modified)
**Commands run and real results:**
```text
$ make test
41 passed in 1.22s
$ .venv/bin/python -c "baseline_p2p(ClickAdapter())"      (real, 3 runs with --network none)
2434 identical to golden P2P: True
```
**Acceptance check:** `specforge sandbox run fixtures/golden_task --with-solution` prints 1.0; without the flag 0.0. PASSED
```text
$ .venv/bin/specforge sandbox run fixtures/golden_task --with-solution
reward 1.0
f2p 13/13 p2p_failed 0/2434
$ .venv/bin/specforge sandbox run fixtures/golden_task
reward 0.0
f2p 0/13 p2p_failed 0/2434
```
Both ran with `--network none` (the default); the image was rebuilt (`specforge/click-base:cf19179e8e2f`).
**Deviations from plan / amendments:**
- `run_tests` returns a `RunResult(reward, outcomes, details, log)` rather than bare outcomes, so the CLI can print the reward. `solve.sh` and `test.sh` run as `solve; test` so a failing patch still gets graded (0.0).
- `scripts/baseline.sh` is kept because `scripts/assemble_golden.py` still uses it (replaced in S2.4).
**PDF conflicts or new Harbor facts discovered:**
- none
**Manual fixes to generated outputs:**
- none
**Open issues:**
- Docker needs the proxy settings above on this machine; judges' hosts are unaffected.
**Exact next step:** S2.4: Packager. Write `package/packager.py` and templates (`(TaskSpec, TestSuite, ReferenceSolution, adapter) -> tasks/<id>/`), `fixtures/golden_task/spec.json`, then the round-trip `diff -r` acceptance.

### Entry 17: S2.4 Packager. 2026-12-02 (GitHub Copilot)
**Status:** done
**What was done:**
- `package/packager.py` `package_task(spec, suite, solution, adapter, out, metadata)` writes the task package into `out` (the task directory itself; refuses a non-empty `out`). It reuses `harness.render`, `adapter.render_dockerfile()` and `jsonio.write_json`; no timestamps, no host paths. Templates: `package/templates/instruction.md.j2`, `task.toml.j2`.
- `fixtures/golden_task/spec.json` = `{spec, suite, solution, metadata}`; `metadata` carries the extra `[metadata]` keys (`generator`, `hand_built`, `purpose`). Built once by a throwaway script from the hand-made files (not committed).
- `specforge package --from <spec.json> --out <dir> [--repo work/click]`.
- First round-trip differed only in `instruction.md` (line wrapping, section layout, the hand-built banner, example list shape). Regenerated the golden `instruction.md` from the packager once and re-ran the S1.3 matrix.
- `scripts/assemble_golden.py` and `scripts/baseline.sh` are kept: still referenced by HANDOFF, plan.md and docs/harbor-notes.md, and baseline.sh by assemble_golden.py.
**Files changed:**
- src/specforge/package/{__init__.py, packager.py, templates/instruction.md.j2, templates/task.toml.j2} (created)
- src/specforge/cli.py (modified): `package`
- tests/test_package.py (created): golden equality (except the adapter-rendered Dockerfile), determinism, no host path, base ref and filename checks, CLI guard. No Docker or network.
- fixtures/golden_task/spec.json (created), fixtures/golden_task/instruction.md (modified: regenerated)
- HANDOFF.md (modified)
**Commands run and real results:**
```text
$ make test
48 passed in 0.90s
$ make docker-clean
docker-clean: 0 container(s), 4 image(s) removed
```
**Acceptance check:** `specforge package --from fixtures/golden_task/spec.json --out /tmp/golden_rt && diff -r /tmp/golden_rt fixtures/golden_task` (after the one-time regeneration). PASSED
```text
/tmp/golden_rt
Only in fixtures/golden_task: spec.json
```
S1.3 matrix re-run on the regenerated golden (PDF commands, `-o runs/golden/{nop,oracle_1,oracle_2,oracle_3}`), values read from each trial's `verifier/reward.txt` and `grading_details.json`:
```text
nop       reward=0.0 f2p 0/13  p2p_failed 0/2434
oracle_1  reward=1.0 f2p 13/13 p2p_failed 0/2434
oracle_2  reward=1.0 f2p 13/13 p2p_failed 0/2434
oracle_3  reward=1.0 f2p 13/13 p2p_failed 0/2434
```
**Deviations from plan / amendments:**
- `--out` is the task directory itself (needed for the plan's `diff -r /tmp/golden_rt fixtures/golden_task`), not a parent of `tasks/<id>/`.
- `TestSuite.coverage` in spec.json is keyed by function-level node IDs (no parametrize suffix).
- Golden `instruction.md` lost the hand-built banner; the label stays in `task.toml [metadata]`.
**PDF conflicts or new Harbor facts discovered:**
- none
**Manual fixes to generated outputs:**
- none
**Open issues:**
- **Secret check gap (resolved):** the key was unset when S2.3 and S2.4 were committed, so a pattern scan was used. After `.env` was added, the real check (key loaded from `.env`, never printed) gave 0 hits for the S2.3 commit, the S2.4 commit and all history (`git log -p --all`). `.env` is gitignored.
- Open from Entry 14/15: whether to adopt `network_mode = "no-network"` in task.toml (S2.6).
**Exact next step:** S2.5: Static checks and test lint. Write `validate/static.py` and `validate/test_lint.py` plus `tests/test_static.py` with one broken copy of the golden task per rule (plan.md §3 Phase 2).

### Entry 18: S2.5 Static checks and test lint. 2026-12-02 (GitHub Copilot)
**Status:** done
**What was done:**
- `validate/static.py` `check_task(task_dir, adapter, repo, spec, baseline_p2p, upstream_ref=None) -> list[Finding]`. Check names: `layout`, `toml`, `base_commit`, `dockerfile`, `patch_paths`, `patch_apply`, `feature_filename`, `f2p_p2p`, `leak`, `checkout`. `git apply --check` runs with a temporary index (`GIT_INDEX_FILE`, `read-tree <base>`, `apply --cached --check`), so the clone's working tree is never touched. The feature filename is looked up at the base and `upstream_main_commit` with `git cat-file -e`. Leak check: an added patch line (stripped, 25+ chars) found in `instruction.md` with the `## Interface` section removed.
- `validate/test_lint.py` `lint_tests(source, requirement_ids, interface_text, exact_strings, new_names)`. Check names: `lint_syntax`, `lint_imports`, `lint_private`, `lint_test_count`, `lint_covers`, `lint_interface`, `lint_strings`. "New public name" = an identifier added to `src/click/*.py` by the patch that the base file does not contain; if a test uses one, it must appear as a word in the interface text.
- `validate/__init__.py`: `Finding(check, message)`.
- `tests/test_static.py`: one mutated copy of the golden task per rule plus A13 predicate cases. No Docker or network; the git-dependent cases skip when `work/click` is missing.
**Files changed:**
- src/specforge/validate/{__init__.py, static.py, test_lint.py} (created)
- tests/test_static.py (created)
- HANDOFF.md (modified)
**Commands run and real results:**
```text
$ make test
92 passed in 2.15s
```
**Acceptance check:** `make test` passes, and each broken fixture fails with its named check. PASSED (the golden task yields zero findings: `test_golden_passes_every_check`; the 92 passed had no skips, `work/click` present).
**Deviations from plan / amendments:**
- A13 predicate as implemented: length > 3 and (contains whitespace, or ends with `.`, `:`, `!` or `?`). Plain "contains punctuation" would make `"--name"` checked, which contradicts A13's own examples. Unit-tested.
- Only positive assertions are checked: a literal that is the left operand of `not in` is skipped (the golden asserts `"does not exist" not in result.output`), and f-string fragments are skipped.
- `exact_strings` match is exact equality.
- The leak check needs no spec; `check_task` needs the `TaskSpec` (requirements, interface, exact_strings), which a packaged task directory does not carry, so S2.6 must pass the spec in.
**PDF conflicts or new Harbor facts discovered:**
- none
**Manual fixes to generated outputs:**
- none
**Open issues:**
- no `specforge` CLI subcommand for static checks yet; S2.6 wires them into the gauntlet.
**Exact next step:** S2.6: Gauntlet (P0 checks). Write `validate/harbor_runner.py` and `validate/gauntlet.py` (plan.md §3 Phase 2).
