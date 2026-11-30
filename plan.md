# SpecForge: Coding Task Factory for pallets/click (Track 1). Execution plan

> Audience: AI coding assistants that run one step per session (up to 3 adjacent steps, see §6) with no prior context.
> **Before you start any step, read `HANDOFF.md` (current state + last entry) and then this file.**
> Source of truth: `Innodata AI Hackathon - Participant Submission Process and Guidelines.pdf` (titled "Participant Guide & Technical Specifications"), transcribed in `docs/innodata_hackathon_reference.md` Part 1. The organiser Google Doc has the same content (checked 2026-11-30). If this plan and the PDF disagree, the PDF wins. Record the conflict in `HANDOFF.md`.
> **Hard deadline: Dec 6, 2026, 23:55 IST** (Hack2skill "Prototype Submissions" module; countdown confirmed on 2026-11-30, see §1.5 Q1).

---

## 1. Summary, assumptions, open questions, risks

### 1.1 Summary
SpecForge is a reusable, automated pipeline. It reads a local clone of `pallets/click` at a pinned release commit and produces realistic **new-feature / behaviour-change** task packages for Harbor 0.25.x. Each package contains `instruction.md`, `solution/` (a patch plus `solve.sh`), `tests/` (feature tests, `fail_to_pass.json`, `pass_to_pass.json`, runner), `environment/Dockerfile` and `task.toml`. A validation gauntlet runs every package through Harbor's `nop` agent (expected 0.0) and `oracle` agent (expected 1.0, run 3 times). It also does a no-network run and, at P1, mutation testing, a blind-solver pass and an LLM alignment judge. An evidence report collects all results. LLM calls go through a provider-agnostic client with a record/replay cache, so `make demo` regenerates the five committed tasks byte-for-byte without calling any LLM.

Build order: environment, then one hand-built golden task through the full matrix, then a deterministic backbone (packager, validator, report), then the LLM stages, then 5 tasks with docs (the submittable MVP), then P1 quality checks, then hardening.

### 1.2 Facts observed while planning (2026-11-30). Re-verify in step S0.2 / S0.4
| Fact | Observed value | Source |
|---|---|---|
| Latest click release tags | `8.4.1`, `8.4.2`, `8.5.0`, `8.5.1` | `git ls-remote --tags https://github.com/pallets/click` |
| `8.5.1` peeled **commit** hash | `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1` | same (the `^{}` line) |
| `8.5.1` annotated **tag object** hash (do NOT use) | `57292a92a56908efe3fd1e5bfaaea4a658181aa8` | same |
| Harbor 0.25.x stable releases on PyPI | only `0.25.0` (plus `0.25.1.devYYYYMMDD…` pre-releases) | PyPI JSON |
| Latest Harbor on PyPI | `0.27.0` (we must NOT use it) | PyPI JSON |
| Harbor `requires_python` | `>=3.12` | PyPI JSON (0.25.0) |
| Harbor 0.25.0 deps include | `litellm`, `pydantic>=2.12`, `typer`, `fastapi`, `uvicorn`, `jinja2`, `toml` | PyPI JSON |
| Docs (latest version, may differ from 0.25.0) | task = `instruction.md`, `task.toml`, `environment/Dockerfile`, `solution/solve.sh`, `tests/test.sh`. Reward goes to `/logs/verifier/reward.txt` (single number) or `reward.json`, and **reward.json wins if both exist**. `tests/` is uploaded to `/tests/`, `solution/` is copied to `/solution`. Both scripts run from the task working directory | docs.harborframework.com/tasks/{overview,verifier,solution} |
| Docs: verifier mode | **"separate" verifier mode starts a fresh container and does NOT inherit the agent's changes.** `harbor task init` scaffolds separate mode by default. If both `verifier.environment_mode` and `[verifier.environment]` are omitted, verification is "shared" | docs …/tasks/verifier |
| Docs: task.toml | `schema_version`, `[task]`, `[metadata]` (free-form), `[verifier] timeout_sec`, `[agent] timeout_sec`, `[environment] build_timeout_sec / cpus / memory_mb / storage_mb / network_mode / workdir`, deprecated `allow_internet` | docs …/tasks/configuration |

### 1.3 Default assumptions (proceed with these unless verification disproves them)
- A1. Base commit = click **8.5.1** → `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`. Fallbacks in order: 8.5.0, then 8.4.2, used only if the baseline suite fails in Docker.
- A2. Pin `harbor==0.25.0` exactly. `pip install "harbor==0.25.*"` should resolve to the same version because pip skips pre-releases.
- A3. The pipeline is written in Python 3.12 and lives in one venv (`.venv`) that also contains Harbor. Our LLM client reuses `litellm`, which Harbor already pulls in, behind our own interface. We use argparse for our CLI to avoid any confusion with the click version under test.
- A14. LLM provider = **OpenRouter** (resolved §1.5 Q5). Env vars (names in `.env.example`): `OPENROUTER_API_KEY`, `SPECFORGE_LLM_BASE_URL` (API root `https://openrouter.ai/api/v1`, no `/chat/completions`), `SPECFORGE_LLM_MODEL` (default `inclusionai/ling-3.0-flash`), `SPECFORGE_LLM_MODE`, `SPECFORGE_MAX_USD`. Through litellm the model string is `openrouter/<id>`. Use pinned model ids only; never record with the `openrouter/free` router (R12). `.env.example` defaults to `replay`; developers use `record` during generation (`live` writes no cache and must not be used for task generation).
- A4. Task image: `python:3.12-slim` pinned by digest. Repo at `/app`. Fetched at build time with `git fetch --depth 1 origin <sha>`, so no future history ends up in the image. Then `pip install -e .` plus a pinned pytest. (S0.5: apt `git ca-certificates less`; `less` is needed by `test_echo_via_pager`; pins in `config/click.toml [image]`.)
- A5. Network: build time needs network (git fetch and pip). The agent and verifier phases must work with no network. If 0.25.0 supports it, set network to none in `task.toml`. Either way, prove it with a `--network none` sandbox run.
- A6. Verification runs in **shared** mode so the verifier sees the agent's changes. We never rely on `harbor task init` defaults.
- A7. `base_commit` goes in `task.toml` under `[metadata]` together with `repo`, `repo_url`, `base_tag`, `license = "BSD-3-Clause"` (check against click's `LICENSE.txt`), `category`, `subsystem` and `generator`. If the Google Doc requires a top-level key, change one template.
- A8. `fail_to_pass.json` and `pass_to_pass.json` are JSON arrays of pytest node IDs (SWE-bench style), sorted, for example `"tests/test_sf_duration_type.py::test_parses_hours"`.
- A9. P0 policy: the reference solution may not break any existing passing test (no superseded tests). Behaviour-change tasks must therefore target behaviour that existing tests do not pin down, or be opt-in.
- A10. "Tagged to starting commits": every task folder is named `click-<tag>-<slug>`, and `task.toml [metadata]` holds `base_tag` and `base_commit`. In addition, the release commit of our repo gets a local git tag `tasks-click-8.5.1`. A human pushes it.
- A11. Our project license is MIT (change if the user prefers another).
- A12. The hand-built golden task from Phase 1 is a **test fixture** and is **not** one of the five submitted tasks (see conflict C1).
- A13. The test-lint rule "asserted string literal must be in `exact_strings`" applies only to **message-like** literals: longer than 3 characters **and** containing a space or punctuation. Identifiers and short tokens (for example `"json"`, `"--name"`, `"5"`, `"x"`) are exempt. The exact predicate lives in `validate/test_lint.py` and is unit-tested.

### 1.4 PDF conflicts and clarifications (flagged)
- **C1. Hand-built task vs. "build an automated task factory pipeline rather than hand-crafting individual tasks".** The Phase 1 golden task is only scaffolding used to de-risk Harbor and to serve as a packager/validator fixture. It lives in `fixtures/golden_task/` and is labelled hand-built. All five submitted tasks in `tasks/` must come out of the pipeline.
- **C2. Mutation testing.** The PDF calls it "strongly recommended" under Validation Evidence, while the prompt marks it P1. It stays P1, but it is the first P1 step, and its cheap deterministic part (hunk-revert mutants) is the last P1 item to be cut.
- **C3. nop expectation.** Reward 0.0 alone cannot show that "regression tests pass", because any regression failure also yields 0.0. The verifier therefore writes `grading_details.json`, and the gauntlet asserts `p2p_failed == 0` under nop in addition to reward 0.0.
- **C4. "Oracle repeated 3 times".** The PDF only documents `-k 1`. We run the exact PDF command three times with separate output dirs and do not depend on the unverified semantics of `-k 3`.
- **C5. Disallowed frameworks.** The PDF forbids starter repos built in Django, Flask, FastAPI, React, Java or Kotlin. Harbor itself depends on FastAPI. That is a tool dependency, not our project, so it is allowed, and it gets declared. Our own code must not use Django, Flask or FastAPI (no web UI).
- **C6. Second-repo adapter (P2)** may only target `colinhacks/zod` or `open-source-parsers/jsoncpp`, never an arbitrary repo.
- **C7. "No network access".** We read this as applying to tests and agent runtime. The PDF itself requires a Dockerfile that "builds the repository starting at the recorded commit", which implies network at build time. "`make demo` runs offline" therefore means offline for LLM calls only. Docker builds still need network unless images are cached.
- **C8. "solution/: provided as a code patch".** Harbor's oracle runs `solution/solve.sh`. We ship both `solution/solution.patch` (the patch) and `solve.sh` (which applies it).
- **C9. `harbor lint` vs. shared verifier (found in S0.2).** Harbor 0.25.0's default lint rule `shared-verifier` flags every shared-mode task and asks for `environment_mode = "separate"`. Separate mode starts a fresh container, so the verifier would not see the agent's changes without extra artifact plumbing. We keep A6 (explicit `environment_mode = "shared"`, which is also the 0.25.0 default) and run `harbor lint --ignore shared-verifier`. Not a PDF conflict (the PDF does not mention lint), but recorded for judges in TECHNICAL.md later.
- **C10. Location of `base_commit` (found in S0.2).** The PDF says the hash is "recorded in `task.toml` under `base_commit`". Harbor 0.25.0 silently drops an unknown top-level `base_commit` and `harbor lint` flags it (`unknown-config-field`), while `[metadata]` is free-form. We keep A7 (`[metadata] base_commit`). If the Google Doc demands a top-level key, change one template and add `--ignore unknown-config-field`.

### 1.5 Open questions (unresolved; defaults in brackets)
1. ~~What is the submission deadline?~~ **Resolved 2026-11-30:** the submission page's "Prototype Submissions" countdown showed `06d:00h:20m` against the ending date `06/12/2026 11:55:00 PM (IST)`, so the format is DD/MM and the **hard deadline is Dec 6, 2026, 23:55 IST**. Finalists present Dec 20. [Calendar in §3. P0 MVP (Phase 4 exit) by end of Dec 3; Phase 5 Dec 4; Phase 6, video and deck Dec 5; submit by Dec 6 noon IST to keep a buffer.]
2. ~~Which task.toml fields does the Google Doc require?~~ **Resolved:** the Google Doc has the same text as the PDF and names only `base_commit` ("recorded in task.toml under base_commit") plus "repository details, base commit hash, and licensing". No other field names. A7 confirmed; see C10.
3. ~~F2P/P2P format?~~ **Resolved:** the sources only say "SWE-bench-style `tests/fail_to_pass.json` and `tests/pass_to_pass.json`". A8 (sorted JSON arrays of pytest node IDs) confirmed.
4. What do judges' Docker hosts look like: CPU arch (amd64/arm64), Docker-in-Docker or socket mount, network during build? [Multi-arch base image pinned by manifest-list digest. Workspace mounted at the same absolute path for DooD.]
5. ~~Which LLM providers?~~ **Resolved:** OpenRouter with the user's own key (A14). Verified 2026-11-30: `inclusionai/ling-3.0-flash` HTTP 200 (prompt $0.021/M, completion $0.063/M tokens, 262k context, supports `response_format`, `temperature` and `seed`). Budget cap `SPECFORGE_MAX_USD` = 25. Event-issued credits (slide 9) are unconfirmed and not needed.
6. Is there a required length or format for the demo video? [5–7 minutes, screen recording.]
7. Is it acceptable to include docs/CHANGES.md edits in the reference patch? [Yes. Allowed paths: `src/click/**`, `docs/**`, `CHANGES.md`. Amended in S0.5: click 8.5.1 ships `CHANGES.md`, not `CHANGES.rst`.]
8. ~~Submission template and Google Doc?~~ **Resolved 2026-11-30:** both are transcribed in `docs/innodata_hackathon_reference.md` (no separate `docs/submission_template/` or `docs/google_doc_notes.md`). The downloadable "template" is the 11-slide **idea-submission deck** (Part 2). It has no task-format details, but it is a submission artefact, so new step S6.4 fills it in for Track 1. The Google Doc (correct id `1dk_C057AJFQsL5UzmNZ1YoQB7AWSml7go0NUrX-UrCM`, lowercase `l` in `AWSml7`) matches the PDF. A7/A8 confirmed.
9. ~~Submission form fields?~~ **Resolved 2026-11-30 (full form screenshot).** All fields are required: **Challenges** (dropdown; choose the Track 1 / Coding Task Factory option), **Prototype Brief** (text), **Technology Stack being used** (text, **max 1024 chars**), **GitHub Public Repository Link** (must start with `https://`; ours is `https://github.com/SamratKumar29/SpecForge`, public, default branch `master`), **Demo Video Link** (URL), **Upload your solution deck** (**PDF only, max 5 MB**). S6.3 and S6.4 produce all of them.
10. The submission page lists three compulsory repos (`pallets/click`, `colinhacks/zod`, `open-source-parsers/jsoncpp`). **Resolved:** we use exactly one, `pallets/click` (allowed). Nothing is needed for zod or jsoncpp. The P2 adapter (S7.3, C6) may target only those two. README and TECHNICAL.md must state "Repository: https://github.com/pallets/click (one of the three compulsory repos)".

### 1.6 Harbor facts that MUST be verified against 0.25.0 (S0.2 records them in `docs/harbor-notes.md`)
> Verified in S0.2: see `docs/harbor-notes.md`. H7 (`--ae`) exists but its runtime effect on the oracle is not yet tested. H8: `harbor lint` exists and joins the gauntlet (with `--ignore shared-verifier`, C9).

Verify each item by reading `harbor --help` / `harbor run --help` and the installed package source in `site-packages/harbor/**`, not the web docs, which track the latest version:
- H1. Names of the `nop` and `oracle` agents, and the meaning of `-p`, `-a`, `-k`, `-o`, `--no-delete`, `-y`.
- H2. task.toml schema (Pydantic model file and line): is it `schema_version` or `version`? Are unknown top-level keys rejected? Is `[metadata]` free-form? Which network field exists (`network_mode`, `allow_internet`)? What are the verifier and agent timeout fields? Do `workdir` and `environment_mode` exist?
- H3. Default verifier mode in 0.25.0 (shared vs separate) and how to force shared.
- H4. Where tests are uploaded (`/tests`?), where the solution is copied (`/solution`?), which cwd scripts run in, and the reward file paths and precedence.
- H5. Output layout under `-o <out_dir>`: where `result.json` lives, the JSON path to the reward, how a null reward / exception shows up, and where verifier logs (`/logs/verifier/*`) are copied on the host.
- H6. Container naming and labels (for `make docker-clean`, needed after `--no-delete`).
- H7. Whether `--ae KEY=VAL` (agent env) exists in 0.25.0. It would let the oracle run alternative patches for the blind solver at P2.
- H8. Whether `harbor tasks check` / `harbor task check` or similar linters exist. If so, add them to the gauntlet.

### 1.7 Top risks and mitigations
| # | Risk | Mitigation |
|---|---|---|
| R1 | Harbor 0.25.0 semantics differ from the web docs | S0.2 reads the installed source. S0.3 runs a smoke task before any real work |
| R2 | Separate-verifier mode drops the oracle's changes, so oracle gets 0.0 | Force shared mode (A6). The golden task proves it in Phase 1 |
| R3 | The LLM implementer fails to converge | Search/replace edit format, normalized test feedback, max 5 iterations, over-generate 8 candidates for 5 slots, Plan B in §5 |
| R4 | Replay cache misses because test output is nondeterministic | Normalize feedback (timings, tmp paths, addresses) before hashing. Unit-tested. Demo determinism check in S4.3 |
| R5 | Tests over-specify (exact help text) and reject valid alternative solutions | Deterministic test lint: every asserted string literal must appear verbatim in `instruction.md`. Requirement-coverage tags. P1 alignment judge and blind solver |
| R6 | Feature already exists upstream | Novelty check greps the base commit plus upstream `main` (recorded hash), `CHANGES.md`, `docs/` and `examples/` for contract names. LLM-cited evidence must be a line that grep confirms |
| R7 | click's pytest config turns warnings into errors (`filterwarnings = error`?) | Verify in S0.5. No custom pytest markers (coverage tags live in comments). The outcome plugin emits no warnings |
| R8 | Git "dubious ownership" inside the container breaks `git apply` | `git config --system --add safe.directory /app` in the Dockerfile |
| R9 | Agents tamper with tests | `test.sh` restores `tests/` from the base commit (`git checkout <sha> -- tests && git clean -fdq tests`) before copying in the feature tests |
| R10 | Judges' environment differs (arch, DooD) | Multi-arch digest pin. S4.6 clean-room run inside a container with the socket mounted at the same path |
| R11 | Event LLM quota is exhausted | Budget guard, per-stage token logging, cache everything, use a cheaper model for ideation and judging |
| R12 | `openrouter/free` routes each call to a different underlying model (2026-11-30: it returned `nvidia/nemotron-3-ultra-550b-a55b:free`), so runs are irreproducible and the declared model list is unbounded | Pin explicit model ids in `config/models.toml`. The cache stores the returned `model` field. `scripts/check_docs.py` requires every returned id in TECHNICAL.md. Use `openrouter/free` only for manual smoke checks |
| R13 | Hard deadline Dec 6, 23:55 IST with about 6 calendar days left on Nov 30 | Calendar in §3; cut line §5 applies from Dec 4 if Phase 4 is not done |

---

## 2. Repository layout and key interfaces

### 2.1 Layout (target end state)
```
SpecForge/
├── plan.md                      # this file (amend only via a logged "plan amendment")
├── HANDOFF.md                   # state board + per-step log (mandatory)
├── README.md                    # setup + every reproducible command
├── LICENSE                      # MIT (A11)
├── Makefile                     # single entry point for all commands
├── pyproject.toml               # package `specforge`, console script `specforge`
├── requirements.lock            # `pip freeze` of the verified venv (incl. harbor==0.25.0)
├── .env.example                 # OPENROUTER_API_KEY (empty) + SPECFORGE_* names/defaults (A14), no secrets
├── config/
│   ├── click.toml               # repo_url, tag, base_commit, upstream_main_commit, image digest, pytest pin
│   ├── models.toml              # stage -> provider/model/params; price table
│   └── pipeline.toml            # n_candidates, max_iterations, thresholds (mutation, diversity)
├── prompts/                     # versioned templates: ideate, spec, tests, implement, repair_*, judge_alignment, blind_solve
├── src/specforge/
│   ├── cli.py                   # argparse subcommands: analyze, ideate, generate, package, validate, sandbox, report, demo
│   ├── config.py  models.py  paths.py  jsonio.py   # jsonio: canonical sorted JSON writer
│   ├── adapters/base.py         # RepoAdapter protocol
│   ├── adapters/click/adapter.py, Dockerfile.j2
│   ├── analysis/api_surface.py, opportunity_map.py
│   ├── llm/client.py, backends.py, cache.py, normalize.py, budget.py
│   ├── stages/ideate.py, dedup.py, novelty.py, spec.py, testgen.py, implement.py, edits.py
│   ├── harness/outcome_plugin.py, compute_reward.py, test.sh.j2, solve.sh.j2   # copied into every task's tests/ & solution/
│   ├── sandbox/docker.py        # build base image, run test.sh with/without patch, --network none
│   ├── package/packager.py, templates/instruction.md.j2, task.toml.j2
│   ├── validate/static.py, test_lint.py, harbor_runner.py, gauntlet.py, mutation.py, blind.py, judge.py
│   ├── orchestrate/pipeline.py, repair.py, attempts.py
│   ├── select/diversity.py
│   └── report/evidence.py, templates/REPORT.md.j2
├── tests/                       # unit tests for the pipeline itself (NOT task tests)
├── fixtures/harbor_smoke/       # trivial Harbor task (S0.3)
├── fixtures/golden_task/        # hand-built click task (S1.x). NOT a submission task (C1)
├── tasks/click-8.5.1-<slug>/    # the five submitted, pipeline-generated tasks
├── cache/llm/<sha256>.json      # committed record/replay cache
├── evidence/                    # REPORT.md, summary.json, diversity.csv, validation/*.json, logs/**, failures/**, manual_fixes.jsonl
├── docs/harbor-notes.md, TECHNICAL.md, DEMO_SCRIPT.md
├── scripts/clone_repo.sh, judge_repro.sh, check_docs.py, openrouter_check.sh (raw curl key/model check)
├── work/                        # gitignored: click clone, worktrees, baseline outcomes
└── runs/                        # gitignored: raw harbor output dirs
```

### 2.2 Task package layout (each `tasks/<id>/`)
```
instruction.md
task.toml
environment/Dockerfile
solution/solve.sh                 # cd /app && git apply /solution/solution.patch
solution/solution.patch           # src/click/** (+docs/**, CHANGES.md) only, never tests/
tests/test.sh                     # restore tests/, add feature tests, run pytest w/ plugin, compute reward
tests/test_sf_<slug>.py           # feature tests (copied to /app/tests/ at verify time)
tests/fail_to_pass.json           # sorted node IDs of feature tests
tests/pass_to_pass.json           # sorted node IDs of stable base-passing tests
tests/harness/outcome_plugin.py   # pytest plugin -> outcomes.json {nodeid: outcome}
tests/harness/compute_reward.py   # stdlib-only; PDF reward rules
```
`test.sh` writes `/logs/verifier/reward.txt` (one float) and `/logs/verifier/grading_details.json`. **Never name the details file `reward.json`**, because Harbor prefers that file and would treat its keys as metrics.

Reward rules (`compute_reward.py`, unit-tested): a test counts as passing only if its call phase passed and setup and teardown did not error. Missing, skipped, xfail and error outcomes count as failures. If any P2P test fails, reward is 0.0. Otherwise reward = passed_F2P / total_F2P, so all passing gives 1.0. If no outcomes file exists because the harness crashed, the script exits non-zero without writing a reward, which surfaces as null (environment crash).

### 2.3 Key interfaces (Pydantic v2; `src/specforge/models.py`)
```python
class Category(str, Enum):
    NEW_OPTION = "new_option_or_param"          # new parameter / ParamType / API capability
    BEHAVIOUR_CHANGE = "behaviour_change"        # opt-in or previously-unspecified behaviour
    VALIDATION = "validation_error_semantics"    # new validation rules / error types / messages
    INTERACTION = "feature_interaction"          # two existing features combined (envvar x multiple, etc.)

class BehaviourFingerprint(BaseModel):          # dedup key: behaviour, not wording
    target_symbol: str        # e.g. "click.Option" / "click.types.Path" / "click.testing.CliRunner"
    trigger: str              # normalized: "option_declared_with:<param>" | "value_parsed" | ...
    observable_effect: str    # normalized: "raises:BadParameter" | "help_text_contains" | "returns_type:timedelta"
    subsystem: str            # core | types | formatting | testing | shell_completion | termui | utils

class CandidateFeature(BaseModel):
    id: str; slug: str; title: str; category: Category
    summary: str; rationale: str                 # why a click user would want this
    fingerprint: BehaviourFingerprint
    proposed_public_names: list[str]            # names to novelty-check
    novelty: "NoveltyEvidence | None" = None
    status: Literal["proposed","rejected","accepted"]; reject_reason: str | None = None

class NoveltyEvidence(BaseModel):
    base_commit: str; upstream_main_commit: str
    grep_hits: dict[str, list[str]]             # name -> "path:line: text" (empty = novel)
    llm_verdict: Literal["novel","exists","unsure"]; llm_cited_lines_verified: bool

class Requirement(BaseModel):  id: str; text: str               # "R1", MUST-style, behavioural
class InterfaceItem(BaseModel):
    kind: Literal["function","class","method","parameter","attribute","exception","cli_behaviour"]
    qualified_name: str; signature: str | None; semantics: str
class Example(BaseModel): title: str; code: str; expected: str; exact: bool   # exact => tests may assert verbatim

class TaskSpec(BaseModel):
    task_id: str; slug: str; title: str; category: Category; subsystem: str
    repo: str; base_tag: str; base_commit: str
    summary: str; requirements: list[Requirement]; interface: list[InterfaceItem]
    examples: list[Example]; out_of_scope: list[str]
    exact_strings: list[str]                    # the ONLY string literals tests may assert verbatim

class TestSuite(BaseModel):
    filename: str; content: str
    coverage: dict[str, list[str]]              # test nodeid -> requirement ids (from "# covers:" comments)
    fail_to_pass: list[str]; pass_to_pass: list[str]; dropped: list[dict]   # dropped tests + reason

class ReferenceSolution(BaseModel):
    patch: str; files_touched: list[str]; symbols_touched: list[str]; iterations: int

class CheckResult(BaseModel):
    name: str                                   # static | base_suite | nop | oracle_1..3 | no_network | mutation | blind | judge
    status: Literal["pass","fail","error","skipped"]; priority: Literal["P0","P1","P2"]
    expected: float | None = None; actual: float | None = None
    metrics: dict[str, float | int | str] = {}; log_path: str | None = None; duration_s: float

class ValidationResult(BaseModel):
    task_id: str; base_commit: str; harbor_version: str
    checks: list[CheckResult]; p0_passed: bool; p1_passed: bool | None

class AttemptRecord(BaseModel):                 # one line in runs/<run_id>/attempts.jsonl and evidence/
    run_id: str; candidate_id: str; stage: str; attempt: int
    outcome: Literal["ok","retry","repair","reject","error"]; reason: str | None
    llm_calls: int; tokens_in: int; tokens_out: int; cost_usd: float; duration_s: float
    manual_fix: bool = False                    # must stay False; any True is listed in the report
```

```python
class RepoAdapter(Protocol):                    # src/specforge/adapters/base.py
    name: str; repo_url: str; license: str
    def base_ref(self) -> tuple[str, str]: ...                 # (tag, 40-char commit)
    def render_dockerfile(self) -> str: ...
    def workdir(self) -> str: ...                              # "/app"
    def feature_test_path(self, slug: str) -> str: ...         # "tests/test_sf_<slug>.py"
    def allowed_patch_paths(self) -> list[str]: ...            # ["src/click/", "docs/", "CHANGES.md"]
    def public_api(self, repo: Path) -> list[ApiSymbol]: ...   # deterministic AST walk
    def test_style_examples(self, repo: Path, symbols: list[str]) -> str: ...
    def subsystem_of(self, path: str) -> str: ...

class LLMClient(Protocol):                      # src/specforge/llm/client.py
    def complete(self, *, stage: str, prompt_id: str, prompt_version: str,
                 messages: list[dict], model_key: str, response_schema: type[BaseModel] | None) -> LLMResult: ...
# Modes via SPECFORGE_LLM_MODE: replay (cache only; miss -> CacheMiss, backends never constructed),
# record (cache hit else call+write), live (call, no write). Key = sha256(canonical JSON of
# {prompt_id, prompt_version, model, params, normalized messages, schema name}). Cache entries store
# request, response text, returned model id, usage, cost. Never keys/headers.
```

---

## 3. Phases

Time boxes assume about 28 focused hours (3.5 days). Cumulative targets: Phase 1 exit at about 6.5 h, **submittable MVP at about 22.5 h (Phase 4 exit)**, final freeze at 28 h.

**Calendar (hard deadline Dec 6, 2026, 23:55 IST):** Nov 30–Dec 1: Phases 0–1. Dec 1–2: Phase 2. Dec 2–3: Phase 3 and Phase 4 (**MVP by end of Dec 3**). Dec 4: Phase 5 (P1). Dec 5: Phase 6, demo video, deck (S6.4). Dec 6: buffer; submit by noon IST. If Phase 4 is not done by end of Dec 4, apply the §5 cut line immediately and skip Phase 5.

**Every step's acceptance check must actually run, and its real output gets pasted into `HANDOFF.md`.**

### Phase 0: Environment and verified facts (P0, 2.5 h)
Goal: reproducible toolchain, Harbor facts verified, click baseline green in Docker.

- **S0.1 [P0] Project skeleton.**
  Files: `pyproject.toml`, `Makefile` (`setup`, `test`, `lint`, `check-env`, `clean`, `docker-clean` stubs), `src/specforge/__init__.py`, `src/specforge/cli.py` (argparse with `--version`), `tests/test_smoke.py`, `.gitignore` (`work/ runs/ .venv/ .env`), `.env.example`, `LICENSE`, `README.md` (stub), `HANDOFF.md` (already created). Run `git init` if needed.
  Acceptance: `make setup && .venv/bin/specforge --version && make test` exits 0.
- **S0.2 [P0] Install and interrogate Harbor 0.25.0.** Add `harbor==0.25.0` to deps. `make check-env` prints the versions of python (≥3.12), docker, git and harbor, and fails if Docker is not running. Capture `harbor --help`, `harbor run --help` and the help of any `task`/`tasks` subcommand. Read the installed source for H1–H8 (§1.6). Read `docs/submission_template/**` and `docs/google_doc_notes.md` (§1.5 Q8). Reconcile A7/A8 with them and log conflicts with the PDF in §1.4.
  Files: `docs/harbor-notes.md` (table: fact | verified value | evidence = command output or `site-packages/harbor/...:line`; plus a "Submission template / Google Doc reconciliation" section), `Makefile`, `requirements.lock`, `plan.md` §1.3/§1.4 if A7/A8 change.
  Acceptance: `.venv/bin/harbor --version` prints 0.25.0. `docs/harbor-notes.md` has a verified value or "NOT FOUND" for every H1–H8 item, and its reconciliation section states for A7 and A8 one of "confirmed", "changed to …" or "source missing". `make check-env` exits 0.
- **S0.3 [P0] Harbor smoke task.** A minimal task in `fixtures/harbor_smoke/` (alpine or python-slim image, `solve.sh` writes a file, `test.sh` checks it and writes `reward.txt`). Shared verifier per H3.
  Files: `fixtures/harbor_smoke/**`, `docs/harbor-notes.md` (add result path and reward JSON path, H5).
  Acceptance: `harbor run -p fixtures/harbor_smoke -a nop -k 1 -o runs/smoke/nop --no-delete -y` gives reward 0.0, and the same with `-a oracle` gives 1.0. Rewards are read from the files identified in H5 and pasted.
- **S0.4 [P0] Clone click and pin the base commit.** `scripts/clone_repo.sh` clones to `work/click`, fetches tags and `main`, and resolves `TAG^{commit}`. Writes `config/click.toml` with `tag`, `base_commit` (40 hex, the peeled commit), `upstream_main_commit`, `upstream_checked_at` and `license` (read from `LICENSE.txt`).
  Acceptance: `test "$(git -C work/click rev-parse 8.5.1^{commit})" = "$(python -c 'import tomllib;print(tomllib.load(open("config/click.toml","rb"))["base_commit"])')" && echo OK` prints OK, and the hash is 40 characters long.
- **S0.5 [P0] Baseline image and suite.** `src/specforge/adapters/click/Dockerfile.j2` (A4, safe.directory, digest-pinned base, pytest pinned to the version from click's own lock/requirements), plus a tiny `scripts/baseline.sh` for now (moved into the sandbox module in S2.3). Build `specforge/click-base:<sha12>`. Run the full suite 3 times with `--network none`. Record click's pytest config (`filterwarnings`, `addopts`) in `docs/harbor-notes.md` under a "click notes" heading.
  Acceptance: three pytest runs exit 0 (paste the summary lines). `docker run --rm specforge/click-base:<sha12> git -C /app status --porcelain` prints nothing. `git -C /app rev-parse HEAD` equals `base_commit`.

Phase 0 exit gate: harbor-notes complete, smoke task passes nop/oracle, baseline green 3 times without network.

### Phase 1: One hand-built golden task through the matrix (P0, 4 h)
Goal: prove the exact task format end to end before writing any generation logic.

- **S1.1 [P0] Harness.** `src/specforge/harness/outcome_plugin.py` (hooks `pytest_runtest_logreport`, writes `{nodeid: outcome}` to `$SF_OUTCOMES`, no warnings), `compute_reward.py` (stdlib only, §2.2 rules, writes `reward.txt` and `grading_details.json` with counts and the failing IDs), `test.sh.j2` (no `set -e` before the reward is written; restore `tests/`; copy the feature test; `python -m pytest -p no:cacheprovider -p outcome_plugin tests/` with `PYTHONPATH=/tests/harness`; pytest output goes to `/logs/verifier/pytest.log`), and `solve.sh.j2`.
  Files: the above plus `tests/test_compute_reward.py` (at least 7 cases: all pass → 1.0; one P2P fail → 0.0; partial F2P → fraction; F2P missing (collection error) → failed; skipped F2P → failed; no outcomes file → non-zero exit and no reward file; empty F2P list → error).
  Acceptance: `make test` passes, and the output lists those cases.
- **S1.2 [P0] Golden feature by hand.** Default feature: `click.Path(..., extensions=(".json", ".yaml"))`, which rejects paths with other suffixes using a `BadParameter` message containing a stated exact string. If novelty grep finds hits, pick the next one from §3.9. Hand-write `instruction.md`, the feature test file (8–12 tests with `# covers: R<n>` comments) and a patch made in a worktree `work/golden` (`git worktree add work/golden <sha>`).
  Files: `fixtures/golden_task/{instruction.md, solution/solution.patch, tests/test_sf_path_extensions.py}`.
  Acceptance: `git -C work/click grep -n -e extensions -- src/click/types.py` plus the same grep on `origin/main` shows no such feature (paste). In the base image all feature tests fail and with the patch applied all pass (`docker run --network none …`, paste the pytest summaries).
- **S1.3 [P0] Assemble the golden package.** Rendered `task.toml` (A7 and verified H2 fields, shared verifier, timeouts), `environment/Dockerfile`, `solve.sh`, `test.sh`, harness files, `fail_to_pass.json` (feature IDs) and `pass_to_pass.json` (stable passing set from S0.5, sorted).
  Files: `fixtures/golden_task/**`.
  Acceptance (paste all of it):
  `harbor run -p fixtures/golden_task -a nop -k 1 -o runs/golden/nop --no-delete -y` gives reward 0.0 and `grading_details.json` shows `p2p_failed == 0`.
  `harbor run -p fixtures/golden_task -a oracle -k 1 -o runs/golden/oracle_{1,2,3} --no-delete -y` gives 1.0 three times.
- **S1.4 [P0] Record learnings.** Update `docs/harbor-notes.md` with everything learned (paths, timings, gotchas). Write `make docker-clean` using the H6 labels.
  Acceptance: `make docker-clean` removes the containers and the `<trial>__env-main` images left behind by the `--no-delete` runs (`docker ps -a` and `docker images` before and after). (Amended in S0.3: in 0.25.0 `--no-delete` already removes containers via `docker compose down` and leaves images; see `docs/harbor-notes.md` H6.)

Phase 1 exit gate: golden task gives nop 0.0 (P2P all pass) and oracle 1.0 three times, and the facts are documented.

### Phase 2: Deterministic backbone (P0, 5 h)
Goal: everything except the LLM. A task package can be produced from structured inputs and fully validated with one command.

- **S2.1 [P0] Data models and canonical JSON.** `models.py` (§2.3), `jsonio.py` (sorted keys, LF, trailing newline), `tests/test_models.py`.
  Acceptance: `make test` passes. `specforge schema` writes `docs/schemas/*.json`.
- **S2.2 [P0] Adapter and repo analysis.** *(Amended 2026-11-30: split into S2.2a = adapter, protocol and API surface; S2.2b = opportunity map, `specforge analyze`, tests. See HANDOFF Entry 14.)* `adapters/base.py`, `adapters/click/adapter.py`, `analysis/api_surface.py` (AST of `src/click`: `__all__` exports, public classes and functions with signatures, `Option`/`Argument`/`ParamType` constructor parameters), `analysis/opportunity_map.py` (API surface, test inventory with test counts per module, docs headings, last 3 `CHANGES.md` sections, subsystems).
  Acceptance: `specforge analyze` writes `work/analysis/opportunity_map.json`. `tests/test_analysis.py` asserts that `click.Option`, `click.Path` and `click.testing.CliRunner` are present and that the output is identical across two runs (hash compare).
- **S2.3 [P0] Docker sandbox.** `sandbox/docker.py`: `build_base()`, `run_tests(patch: str|None, test_files: dict, f2p, p2p, network="none") -> Outcomes` reusing the **same** `test.sh`, plus the cached `baseline_p2p()` (3 runs, intersection of passed, stored in `work/baseline/<sha>/p2p.json`). Uses the docker CLI via subprocess.
  Acceptance: `specforge sandbox run fixtures/golden_task --with-solution` prints reward 1.0, and without `--with-solution` prints 0.0.
- **S2.4 [P0] Packager.** `package/packager.py` plus templates: `(TaskSpec, TestSuite, ReferenceSolution, adapter) -> tasks/<id>/`. Deterministic (no timestamps). `instruction.md` rendered from TaskSpec. Write `fixtures/golden_task/spec.json`, a structured form of the golden inputs.
  Acceptance: `specforge package --from fixtures/golden_task/spec.json --out /tmp/golden_rt && diff -r /tmp/golden_rt fixtures/golden_task` shows no differences except `spec.json` itself. If the hand-made golden differs only in formatting, regenerate the golden from the packager once and re-run S1.3's matrix (log this in HANDOFF).
- **S2.5 [P0] Static checks and test lint.** `validate/static.py`: layout; toml parses; `base_commit` is 40 hex and equals config; Dockerfile has no `COPY` into `/app`; the patch touches only allowed paths, never `tests/`, and `git apply --check` passes on the base; F2P/P2P are sorted and disjoint and P2P matches the baseline; feature filename does not exist upstream. Leak check: no added patch line of 25 or more characters appears in `instruction.md` outside the interface signatures. `validate/test_lint.py`: imports restricted to `click`, `click.testing`, `pytest` and a stdlib allowlist (no `socket`, `urllib`, `http`, `requests`, `subprocess`); no `click._private` access; every test has `# covers:` with valid R ids and every R is covered; every new public name used is in the `interface`; every asserted **message-like** string literal is in `exact_strings` (A13: longer than 3 chars and containing a space or punctuation; identifiers and short tokens exempt); 6–20 tests.
  Files: plus `tests/test_static.py` with mutated copies of the golden task (one per rule), and unit cases for the A13 predicate (for example `"json"` exempt, `"--name"` exempt, `"Invalid value"` checked, `"must be one of: a, b"` checked).
  Acceptance: `make test` passes, and each broken fixture fails with its named check.
- **S2.6 [P0] Gauntlet (P0 checks).** `validate/harbor_runner.py` (runs the exact PDF commands, parses reward and `grading_details.json` per H5, copies the trimmed logs to `evidence/logs/<task>/<check>/`) and `validate/gauntlet.py` (static → base suite (from baseline) → nop (0.0 and p2p_failed=0) → oracle ×3 (1.0) → no-network sandbox with the solution (1.0) → `evidence/validation/<task>.json`).
  Acceptance: `specforge validate fixtures/golden_task` exits 0 and the JSON shows all P0 checks passing.
- **S2.7 [P0] Evidence report v0.** `report/evidence.py` plus a template that writes `evidence/REPORT.md` and `evidence/summary.json`.
  Acceptance: `make report` produces a table with the golden row (marked "hand-built fixture").
- **S2.8 [P0] Make targets and README v0.** Targets: `setup check-env clone baseline validate TASK=… validate-all report test docker-clean`. The PDF requires "Harbor CLI 0.25.x available on PATH": README tells users to `source .venv/bin/activate`, and `make check-env` also prints `command -v harbor` and warns when it is not the venv's 0.25.x.
  Acceptance: `git clone . /tmp/sf_fresh && cd /tmp/sf_fresh && make setup clone baseline && make validate TASK=fixtures/golden_task` succeeds (paste the tail).

Phase 2 exit gate: one command validates a package end to end, and a fresh clone reproduces it.

### Phase 3: LLM stages and the first generated task (P0, 7 h)
Goal: `specforge generate --n 1` produces a task that passes the P0 gauntlet with no manual edits.

- **S3.1 [P0] LLM client and cache.** `llm/client.py`, `backends.py` (litellm wrapper calling `openrouter/<SPECFORGE_LLM_MODEL>` with `api_base=SPECFORGE_LLM_BASE_URL` and `OPENROUTER_API_KEY`, per A14; keys only from env; per-stage model ids from `config/models.toml`, falling back to `SPECFORGE_LLM_MODEL`; temperature 0 and `seed` sent; the returned `model` field stored in every cache entry), `cache.py` (modes per §2.3, atomic writes), `normalize.py` (strip durations, `/tmp/…` paths, `0x…` addresses, pytest timing lines), `budget.py` (`SPECFORGE_MAX_USD`).
  Files: plus `tests/test_llm_cache.py` (record→replay hit; replay miss raises `CacheMiss`; key stable across dict ordering and timing noise; replay mode works with all provider keys unset; cache files contain no `sk-`/`key` values).
  Acceptance: `make test` passes. `make llm-smoke` (live, skipped without a key) first runs `bash scripts/openrouter_check.sh` (HTTP 200), then records one entry through the client and replays it with the network disabled.
- **S3.2 [P0] Prompt registry and structured outputs.** `prompts/*.md` (front-matter `id`, `version`), Jinja rendering, JSON extraction plus Pydantic validation with 2 bounded re-asks (each re-ask is cached too).
  Acceptance: unit tests with a fake backend cover malformed JSON → re-ask → success, and failure after 2 re-asks.
- **S3.3 [P0] Ideation, dedup and novelty.** `stages/ideate.py` (input: opportunity map plus the taxonomy; asks for at least 3 candidates per category with fingerprints), `dedup.py` (deterministic: collision on `(target_symbol, observable_effect)` or `(category, target_symbol)` means reject), `novelty.py` (grep the base commit and `upstream_main_commit` across `src/`, `docs/`, `examples/`, `CHANGES.md` for each proposed name and param; LLM verdict over grep context; cited lines must exist).
  Acceptance: `specforge ideate --n 12` writes `work/runs/<id>/candidates.json` with at least 8 accepted candidates covering all 4 categories, and every rejection has a reason.
- **S3.4 [P0] Spec writer.** `stages/spec.py` writes TaskSpec as JSON and the packager renders `instruction.md`. Deterministic spec lint: required sections; R ids; non-empty interface; every `exact_strings` entry appears in the examples or requirements; no implementation hints (regex ban on `src/click/`, "modify the function", "in core.py", and so on).
  Acceptance: for 2 accepted candidates, the spec lint passes, and the rendered `instruction.md` files are committed under `work/` for review.
- **S3.5 [P0] Blind test writer.** `stages/testgen.py` takes as input **only** TaskSpec, the public API summary of the base commit and style examples from existing click tests. It never sees solution or implementer context; this is enforced by function signature and unit-tested. Then run test lint. Then run in the base sandbox: any test that passes on base is dropped and logged (deterministic repair); if fewer than 6 remain, regenerate (max 2).
  Acceptance: for 1 candidate, the test file passes lint and all F2P tests fail on base (paste the summary).
- **S3.6 [P0] Reference implementer.** `stages/implement.py` plus `edits.py` (search/replace blocks; exact match or fail with a diagnostic; applied in a per-candidate `git worktree`; patch = `git diff <sha> -- <allowed paths>`). Context: spec, the relevant source files chosen by symbol lookup, the tests, and normalized failure output. Max 5 iterations. Done means sandbox reward 1.0 with all P2P passing.
  Acceptance: for the S3.5 candidate, a patch reaches sandbox reward 1.0 (paste the iteration log).
- **S3.7 [P0] Orchestrator and repair loop.** `orchestrate/pipeline.py`, `repair.py`, `attempts.py`. A per-candidate state machine: SPEC → TESTS → IMPL → PACKAGE → GAUNTLET. The repair map:
  - an F2P test passes on base: drop it
  - IMPL does not converge: ask the alignment prompt to blame tests or impl, regenerate that artifact once, otherwise reject
  - a P2P test fails with the reference: IMPL repair with that failure
  - oracle flaky across 3 runs: drop the flaky test, otherwise reject
  - static check fails: regenerate the owning stage

  Every attempt goes to `attempts.jsonl`.
  Acceptance: `SPECFORGE_LLM_MODE=record specforge generate --n 1 --out tasks/` produces one task, `specforge validate tasks/<id>` passes all P0 checks, and the attempts log shows `manual_fix=false` everywhere.

Phase 3 exit gate: the first fully generated task passes the P0 gauntlet, and its cache is committed.

### Phase 4: Five tasks and the submittable MVP (P0, 4 h)
> **Ordering rule when time is short:** run S5.1 kind 1 (hunk-revert mutation only) **before** S4.5 (docs), that is S4.4 → S5.1(kind 1) → S4.5 → S4.6. Log the reordering in HANDOFF. S5.1 kind 2 (operator mutants) stays in Phase 5.

- **S4.1 [P0] Diversity selector.** `select/diversity.py` picks 5 from the validated pool. Constraints: all 4 categories present (**fallback:** if fewer than 4 categories can be validated, accept 3, do not block, and write the reason (which category failed and at which funnel stage) into `evidence/REPORT.md` under "Diversity exceptions"); at least 4 distinct subsystems; pairwise Jaccard of touched symbols ≤ 0.5; no shared interface names; no shared fingerprint `target_symbol` + `trigger`. Writes `evidence/diversity.csv`.
  Acceptance: unit tests on synthetic pools (including one where only 3 categories validate: the selector returns 5 tasks and emits a diversity-exception reason); the selector is deterministic.
- **S4.2 [P0] Live generation run.** `make generate N=5` (over-generates `n_candidates=8`, record mode) writes `tasks/click-8.5.1-<slug>/` and commits the cache.
  Acceptance: `make validate-all` gives all 5 tasks P0 green (paste the summary table), and `grep -c '"manual_fix": true' evidence/attempts.jsonl` prints 0.
- **S4.3 [P0] Replay determinism and demo.** `make demo` does the following with provider keys unset and `SPECFORGE_LLM_MODE=replay`:
  1. regenerate into `out/demo/tasks`
  2. `diff -r out/demo/tasks tasks`
  3. validate one task with Harbor (`DEMO_VALIDATE=all` for all 5)
  4. rebuild the report

  Acceptance: `env -u OPENAI_API_KEY -u ANTHROPIC_API_KEY make demo` exits 0 and the diff is empty.
- **S4.4 [P0] Evidence report v1.** Contents:
  - per-task table: category, subsystem, #F2P, #P2P, nop reward plus p2p_failed, oracle rewards ×3, no-network result, attempts, LLM calls, tokens, cost, wall time
  - diversity matrix
  - funnel: proposed → deduped → novel → spec ok → tests ok → impl ok → validated → selected
  - failure cases (rejected candidates and failed attempts with log links)
  - manual fixes section (target: "none")
  - models actually used, pulled from the cache entries

  Acceptance: `make report` succeeds, and `evidence/REPORT.md` contains all of these sections (checked by `scripts/check_docs.py`).
- **S4.5 [P0] Documentation.**
  - `README.md`: prerequisites, setup, every make target, env vars, expected outputs, troubleshooting
  - `docs/TECHNICAL.md`: architecture diagram, stage design decisions, assumptions (§1.3), reused components (Harbor, litellm, pytest, Docker, Jinja, Pydantic), models and tools table including the coding assistants used to build this project, variation strategy, limitations
  - `docs/DEMO_SCRIPT.md`: §3.8

  Acceptance: `python scripts/check_docs.py` passes. It checks that every README make target exists, every model id in the cache appears in TECHNICAL.md, and all five deliverable sections exist.
- **S4.6 [P0] Clean-room reproduction.** `scripts/judge_repro.sh` runs a `python:3.12` container with the docker socket and the workspace mounted at the **same absolute path**, then `git clone`, `make setup clone baseline demo`.
  Acceptance: the script exits 0 (paste the tail). Create a local tag `git tag mvp-submission`; do not push.

Phase 4 exit gate (**SUBMITTABLE**): five pipeline tasks P0-green, replay demo deterministic, report and docs complete, clean-room run passes.

### Phase 5: P1 quality evidence (P1, 3.5 h)
- **S5.1 [P1] Mutation testing.** `validate/mutation.py` builds two kinds of mutants:
  1. **hunk-revert** mutants: each non-docs hunk of the reference patch reverted on its own
  2. **operator** mutants on added lines only, located by AST node position: comparison flip, boolean negation, constant tweak, `raise` → `pass`, return → `None`, condition → `True`/`False`; at most 30 per task, deterministic order

  A mutant is killed if reward < 1.0 in the sandbox (F2P first, full suite if it survives). Thresholds in `config/pipeline.toml`: hunk-revert kill rate 100%, operator kill rate ≥ 0.70. Survivors are listed with their diffs. Repair: one blind test regeneration with a new seed, keeping the better score.
  Acceptance: `specforge validate --p1 tasks/<id>` reports the scores, and the report shows the scores for all 5 tasks.
- **S5.2 [P1] Blind-solver pass.** `validate/blind.py` runs the implementer with **only** `instruction.md` plus the repo (no feature tests, and only P2P feedback), preferably with a different model from the reference implementer, then grades with hidden tests in the sandbox. It is a gate only in this sense: reward < 1.0 triggers S5.3 review of the failing tests.
  Acceptance: the report shows the blind reward per task, and the cached transcripts are present.
- **S5.3 [P1] Alignment judge.** `validate/judge.py` takes instruction plus tests and returns, per test, `stated | implied | unstated` with a quoted requirement. It runs a deterministic check that each quote exists in `instruction.md`. Any `unstated` result leads to a repair: drop the test if coverage is preserved, otherwise regenerate the tests once.
  Acceptance: all 5 tasks have zero `unstated` after repair, and the verdicts appear in the report.
- **S5.4 [P1] Integrate and re-freeze.** Fold S5.1–S5.3 into the gauntlet and repair loop, re-record changed cache entries, then re-run `make validate-all` and `make demo` (diff empty).
  Acceptance: same commands as S4.2 and S4.3 plus P1 columns filled.

### Phase 6: Final hardening and submission (P0, 2 h)
- **S6.1 [P0]** Run the §7 submission checklist and paste the evidence of each item into HANDOFF.
- **S6.2 [P0]** Final `scripts/judge_repro.sh` on a clean clone and a `make docker-clean`. Regenerate `requirements.lock` only if deps changed, and re-run if so.
- **S6.3 [P0]** Dry-run the demo script with timings and record it (human). Upload it to a link judges can open without signing in (YouTube unlisted, or Google Drive with "anyone with the link"), and put the link in README and `docs/SUBMISSION_FORM.md`. Create a local tag `tasks-click-8.5.1` (a human pushes).
- **S6.4 [P0] Submission deck and form text.** Write `docs/SUBMISSION_DECK.md` with slide-by-slide content for the 11-slide idea-submission template (reference Part 2), rewritten for **Track 1**. Remove the Track 2 text (synthetic images, multimodal). Slide 1: team, leader, problem statement. Slides 5/7: the architecture and flow diagram (reuse the TECHNICAL.md mermaid). Slide 6: CLI plus static `evidence/REPORT.md`, no web dashboard (C5). Slide 8: actual tools and models (OpenRouter model ids from the cache, Harbor 0.25.0, Docker, pytest, litellm). Slide 9: real token cost from the report. A human pastes it into the PPT template and **exports a PDF of at most 5 MB** (form limit).
  Also write `docs/SUBMISSION_FORM.md` with one section per form field (§1.5 Q9): Challenge (Track 1), Prototype Brief, Technology Stack (**at most 1024 characters**, plain text), GitHub link, Demo Video Link.
  Acceptance: `python scripts/check_docs.py` checks that:
  - `docs/SUBMISSION_DECK.md` has sections "Slide 1" to "Slide 11", contains no "synthetic image"/"multimodal" text, and lists every cached model id
  - in `docs/SUBMISSION_FORM.md` the Technology Stack section is at most 1024 chars and the GitHub link starts with `https://github.com/`
  - if a deck PDF is committed at `docs/submission/deck.pdf`, it is at most 5 MB

### Phase 7: Stretch (P2, only after Phase 6 is green)
- **S7.1 [P2]** Multi-judge ensemble: 2–3 models, majority vote on alignment and novelty.
- **S7.2 [P2]** Difficulty calibration: run a real Harbor agent (for example `-a claude-code` with a key from env) on each task, then record rewards and difficulty labels.
- **S7.3 [P2]** Second adapter for `colinhacks/zod` (vitest) behind the same interface (C6).
- **S7.4 [P2]** Allow superseded tests for true behaviour changes (`tests/superseded.json`, deselected and justified).
- **S7.5 [P2]** Blind solution graded through Harbor itself via `--ae SOLUTION=blind`, only if H7 is verified.

### 3.8 Demo video outline (content for `docs/DEMO_SCRIPT.md`, 5–7 min)
1. (0:00) Problem and Track 1 rules: new features only, real commit, nop/oracle matrix.
2. (0:45) Architecture diagram: 9 stages, adapter, cache, gauntlet.
3. (1:30) `make check-env` and `config/click.toml` (tag, 40-char hash).
4. (2:00) `make demo`: replay, byte-identical regeneration, `diff` empty.
5. (3:00) Open one task: `instruction.md` (interface contract, exact strings), tests with `# covers:`, `solution.patch`, `task.toml`.
6. (4:00) Live Harbor: nop gives 0.0 (show p2p_failed=0), oracle gives 1.0.
7. (5:00) `evidence/REPORT.md`: matrix, mutation scores, blind solver, diversity matrix, funnel, failure cases, manual fixes = none.
8. (6:00) Optional pre-recorded `make generate N=1` live clip, then wrap-up and limitations.

### 3.9 Feature idea seeds (illustrative only; every one must pass the novelty check, none is pre-approved)
- New option/param: a `click.Duration` ParamType that parses `"1h30m"` into `timedelta`; `Path(extensions=…)` (golden default).
- Validation: `Option(conflicts_with=[...])` / `requires=[...]` with defined error semantics; `IntRange(step=…)` multiple-of validation; `multiple=True` with `min_count`/`max_count`.
- Behaviour change (opt-in): `Choice` errors listing close-match suggestions behind a flag; help rendering of an `envvar` value source when `show_envvar` is set.
- Interaction: `envvar` × `multiple` × `default` precedence reporting via `get_parameter_source`; `CliRunner` capturing a new structured result field.

---

## 4. De-risking order (why the phases are sequenced this way)
1. Harbor facts and a smoke task (S0.2–S0.3): removes format and CLI uncertainty first.
2. click baseline in Docker (S0.5): removes environment uncertainty.
3. A hand-built golden task through nop/oracle×3 (Phase 1): removes harness and reward uncertainty before any LLM work.
4. Deterministic packager, validator and report (Phase 2): everything the LLM output will flow into is already tested.
5. LLM stages, one at a time, each validated in the sandbox (Phase 3).
6. Scale to 5 tasks, docs and the clean-room run (Phase 4): **submittable**.
7. Quality evidence (Phase 5), then hardening (Phase 6), then stretch (Phase 7).

---

## 5. Cut line (drop in this order when time runs short)
1. All of Phase 7 (P2).
2. S5.2 blind solver: keep the code if written, drop the report column.
3. S5.3 LLM alignment judge: rely on the deterministic test lint (S2.5) instead.
4. S5.1 operator mutants: **keep hunk-revert mutants** (deterministic, cheap; the PDF strongly recommends mutation testing).
5. S4.6 containerized clean-room run: fall back to a native fresh-clone run.
6. Over-generation pool: shrink from 8 to 6 candidates.

Before cutting anything, apply the Phase 4 ordering rule: S5.1 kind 1 (hunk-revert) runs before S4.5 docs.

**Never cut:** nop/oracle×3 matrix, `grading_details` p2p check, no-network run, replay `make demo`, evidence report, README, TECHNICAL.md, DEMO_SCRIPT.md, submission deck (S6.4), HANDOFF discipline.

**Plan B (if S3.6 has not converged by about hour 17):** give the implementer more context (whole touched modules) and raise iterations to 8. If it still fails, restrict ideation to candidates whose estimated patch is at most 60 lines and in at most 2 files. Log the restriction in TECHNICAL.md under limitations. Never hand-write task solutions for `tasks/`.

---

## 6. Handoff protocol
- **Before starting:** read `HANDOFF.md` (state board and the last 2 entries) and this `plan.md`. Confirm the previous step's acceptance output is pasted. If it is not, re-run that acceptance check first.
- **Steps per session.** Start with the step named in "Exact next step". You may continue with **up to 3 adjacent steps** in total in one session. Each step's acceptance check must run and pass before you start the next, and each step gets **its own** HANDOFF entry and its own commit. Stop at the first failed or blocked check. If a step is too big, split it into `S<x>.<y>a/b` and record a plan amendment.
- **Done means verified.** Mark a step `done` only after its acceptance check ran in this session and passed, with real output pasted (trim to the relevant lines, never invent any). Otherwise mark it `blocked` or `partial`.
- **After each step:** append an entry using the template in `HANDOFF.md`, update the state board, and commit locally: `git commit -m "S<x>.<y>: <summary>"`. Never push, force-push or rewrite history without the human.
- **The repo is public** (`https://github.com/SamratKumar29/SpecForge`). The human pushes. Everything committed becomes public once pushed, so before each commit check that `.env` is not staged and that no key value appears in the staged diff (`git diff --cached | grep -cF "$OPENROUTER_API_KEY"` must print 0; never echo the key).
- **Plan amendments:** changing `plan.md` requires an "Amendment" line in the HANDOFF entry (what changed and why).
- **PDF conflicts** found later go in the HANDOFF entry and in §1.4 of this file.

---

## 7. Checklists

### 7.1 Verify before moving on (per phase)
- **Phase 0:** [ ] `harbor --version` = 0.25.0 · [ ] H1–H8 recorded with evidence · [ ] smoke nop 0.0 and oracle 1.0 · [ ] `config/click.toml` base_commit is 40 hex and equals `TAG^{commit}` (not the tag object) · [ ] baseline 3/3 green with `--network none` · [ ] clean `git status` in image.
- **Phase 1:** [ ] compute_reward unit cases pass · [ ] golden nop = 0.0 with p2p_failed = 0 · [ ] oracle 1.0 three times · [ ] feature novelty grep pasted · [ ] docker-clean works.
- **Phase 2:** [ ] packager round-trip diff empty · [ ] each static rule has a failing fixture · [ ] `specforge validate` writes ValidationResult · [ ] fresh-clone run succeeds · [ ] no LLM code imported by Phase 2 modules.
- **Phase 3:** [ ] replay works with keys unset · [ ] test writer cannot receive the solution (unit test) · [ ] first generated task P0 green · [ ] attempts log complete, manual_fix all false · [ ] cache committed with no secrets (`grep -rE "sk-|api[_-]?key" cache/` is empty).
- **Phase 4:** [ ] 5 tasks P0 green · [ ] 4 categories (or 3 with a logged diversity exception), at least 4 subsystems, diversity thresholds met · [ ] `make demo` diff empty · [ ] REPORT has all sections · [ ] check_docs passes · [ ] clean-room passes · [ ] tag `mvp-submission`.
- **Phase 5:** [ ] mutation thresholds met or survivors explained · [ ] blind rewards reported · [ ] zero `unstated` tests · [ ] demo still deterministic.
- **Phase 6:** [ ] §7.2 fully ticked with evidence.

### 7.2 Final submission checklist (maps 1:1 to the PDF)
| PDF deliverable / rule | Evidence in repo | Check |
|---|---|---|
| 1. Runnable source code with setup and run instructions | `README.md`, `Makefile`, `requirements.lock`, `scripts/judge_repro.sh` | clean-room run exits 0 |
| 2. Sample outputs: inspectable task packages tagged to starting commits | `tasks/click-8.5.1-*/` (5), `task.toml [metadata] base_commit/base_tag`, git tag `tasks-click-8.5.1` | `make validate-all` green; each base_commit = config |
| 3. Validation evidence: logs, metrics, failure cases, documented manual fixes, mutation testing | `evidence/REPORT.md`, `evidence/validation/*.json`, `evidence/logs/**`, `evidence/failures/**`, `evidence/manual_fixes.jsonl` | report sections present; manual fixes listed (target none) |
| 4. Technical explanation: design decisions, assumptions, reused components, model choices, variation strategy; all tools and models declared | `docs/TECHNICAL.md`, `docs/harbor-notes.md` | check_docs: every cached model id and every tool declared |
| 5. Walkthrough demo video | `docs/DEMO_SCRIPT.md` plus the recorded video (link in README) | dry-run timed |
| Submission page: filled template deck (not in the PDF) | `docs/SUBMISSION_DECK.md` → PPT → **PDF ≤ 5 MB** (human) | check_docs (S6.4) |
| Form: Challenges, Prototype Brief, Technology Stack (≤ 1024 chars) | `docs/SUBMISSION_FORM.md` | check_docs (S6.4) |
| Form: GitHub Public Repository Link | `https://github.com/SamratKumar29/SpecForge` (public, default branch `master`); judges clone it, so `make demo` must work from a fresh clone | S4.6 / S6.2 clean-room |
| Form: Demo Video Link | link opens without sign-in; also in README | human check (S6.3) |
| Submission page: one of the three compulsory repos | `pallets/click`, stated in README and TECHNICAL.md | check_docs |
| "Harbor CLI 0.25.x available on PATH" | README: `source .venv/bin/activate`; `make check-env` reports `command -v harbor` | check-env |
| Out of scope: no bug-fix tasks | category ∈ taxonomy; spec lint bans "fix", "bug" or "regression" framing; reviewer read of 5 instructions | static check |
| Out of scope: no modified starting repo | Dockerfile fetches the exact sha; no COPY into /app; `git status --porcelain` empty in image | static and gauntlet |
| All existing tests pass at the start commit | baseline 3/3 and the nop p2p_failed = 0 | gauntlet |
| Features do not exist upstream | novelty evidence vs base and `upstream_main_commit` | report column |
| No network-dependent tests, no real credentials | `--network none` run = 1.0; import lint; task.toml has no env secrets | gauntlet |
| No vulnerability or exploit or malicious tasks | ideation prompt exclusion plus a keyword lint on specs; reviewer read | static check |
| No disallowed frameworks (Django, Flask, FastAPI, React, Java, Kotlin) as the project | repo is pallets/click; our code uses none of them (Harbor's internal FastAPI dep declared, C5) | `grep -rE "import (flask\|django\|fastapi)" src/` empty |
| Harbor 0.25.x | `harbor --version` in the evidence header | report header |
| nop 0.0 / oracle 1.0 per PDF commands | `evidence/validation/*.json` with the exact commands logged | gauntlet |

---

## 8. Guidance for AI assistants
1. **Keep steps small.** At most 3 adjacent steps per session, each verified and logged separately (§6). If a step grows past about 300 changed lines, split it and record an amendment.
2. **Prefer deterministic code over LLM calls.** Analysis, dedup, novelty grep, lint, packaging, reward, selection and reporting are all plain code. Use the LLM only for ideation, spec, tests, implementation and judging.
3. **Never hand-edit generated outputs** (`tasks/**`, `cache/**`, `evidence/**`). Fix the pipeline and regenerate. If a manual fix is truly unavoidable, append it to `evidence/manual_fixes.jsonl` (what, why, file, diff) and mention it in HANDOFF; the report shows it.
4. **Never fabricate** test results, rewards, hashes, versions, model ids or command output. If you did not run it, say so.
5. **Use the PDF commands verbatim** for Harbor validation. Do not invent flags. Put any new Harbor fact in `docs/harbor-notes.md` with its evidence.
6. **Determinism:** canonical JSON, sorted lists, no timestamps or absolute host paths in task files, seeded sampling, temperature 0 where supported.
7. **Secrets:** keys only from env; never log request headers; never commit `.env`; cache entries store no keys.
8. **Blindness boundaries are enforced in code:** the test writer never receives the solution and the blind solver never receives tests. Unit tests guard both.
9. **Don't over-engineer:** no web UI, no database, no plugin frameworks. One adapter (click) behind a small protocol.
10. **Resource hygiene:** run Harbor jobs sequentially, run `make docker-clean` after `--no-delete` runs, and keep `runs/` gitignored. Copy only trimmed logs to `evidence/`.
