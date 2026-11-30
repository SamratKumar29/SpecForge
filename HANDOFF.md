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
| Last completed step | S0.1 (project skeleton) |
| Exact next step | **S0.2: Install and interrogate Harbor 0.25.0** (plan.md §3, Phase 0) |
| Last green commit | `S0.1: project skeleton` |
| Base commit (verified in Docker) | not yet verified (planning observation: 8.5.1 → `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`) |
| Harbor version (verified) | not yet installed (target `harbor==0.25.0`) |
| Manual fixes to date | 0 |
| Open blockers | none. Note: `docs/submission_template/` and `docs/google_doc_notes.md` were not present at 2026-11-30 (needed by S0.2) |
| Target dates | P0 MVP within about 3.5 working days; submission page ending date `06/12/2026 11:55 PM IST` (read as Dec 6, unconfirmed) is slack only |

### Step status
| Step | Status | Entry |
|---|---|---|
| S0.1 | done | Entry 2 |
| S0.2–S0.5 | todo | |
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
