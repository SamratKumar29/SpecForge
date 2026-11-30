# Harbor notes (verified against the installed harbor==0.25.0)

Source root below: `.venv/lib/python3.12/site-packages/harbor/` (abbreviated `H/`).
Help output was captured with `COLUMNS=200 .venv/bin/harbor <cmd> --help` (S0.2, 2026-11-30).
Web docs track newer releases; trust this file over them.

## H1–H8

| # | Fact | Verified value (0.25.0) | Evidence |
|---|---|---|---|
| H1 | Agent names | `nop` and `oracle` exist | `H/models/agent/name.py:5-6` (`ORACLE = "oracle"`, `NOP = "nop"`); both listed under `--agent` in `harbor run --help` |
| H1 | `-p` | `--path`: path to a local task or dataset directory | `harbor run --help` (Dataset section) |
| H1 | `-a` | `--agent`: agent name or `module.path:ClassName` | `harbor run --help` (Agent section) |
| H1 | `-k` | `--n-attempts`: number of attempts per trial (default 1) | `harbor run --help` (Job Settings) |
| H1 | `-o` | `--jobs-dir`: directory to store job results (default `jobs`) | `harbor run --help`; `H/job.py:721-722` `job_dir = jobs_dir / job_name` |
| H1 | `--no-delete` | keep the environment after completion (default `--delete`) | `harbor run --help` (Environment section) |
| H1 | `-y` | `--yes`: auto-confirm prompts (diff execution, host environment access, org sharing) | `harbor run --help` |
| H1 | `harbor run` | alias for `harbor job start` | `harbor --help` |
| H2 | Schema version key | `schema_version` (default `"1.4"`); legacy top-level `version` is renamed to it | `H/models/task/config.py:853-854`, `:896-901` |
| H2 | Unknown top-level keys | **Ignored by the loader** (no `extra="forbid"` on `TaskConfig`), **flagged by `harbor lint`** (default rule `unknown-config-field`) | grep of `model_config`/`extra=` in config.py is empty; probe below |
| H2 | `[metadata]` | free-form `dict[str, Any]`, not linted | `H/models/task/config.py:859`; probe below |
| H2 | `[task]` | optional `PackageInfo`: `name` (required, `org/name`), `version`, `description`, `authors`, `keywords` | `H/models/task/config.py:289-336` (`[solution] env` at `:339-340`) |
| H2 | Network field | `[environment] network_mode = "no-network" \| "public" \| "allowlist"` (default `public`); `[agent]`/`[verifier]` may override per phase. `allow_internet` is deprecated and mapped to `network_mode` | `H/models/task/config.py:40-45`, `:222-270`, `:484-490`, `:953-966` |
| H2 | Timeouts | `[verifier] timeout_sec` (default 600.0), `[agent] timeout_sec` (default None), `[environment] build_timeout_sec` (default 600.0) | `H/models/task/config.py:580-581`, `:343-344`, `:436` |
| H2 | `workdir` | `[environment] workdir` exists; overrides the container WORKDIR for exec | `H/models/task/config.py:479-483`; `H/environments/docker/docker.py:1366` (`cwd=cwd or self.task_env_config.workdir`) |
| H2 | Other `[environment]` fields | `docker_image`, `os`, `cpus`, `memory_mb`, `storage_mb`, `gpus`, `env`, `healthcheck`, ... | `H/models/task/config.py:435-490` |
| H2 | Schema dump | `harbor task schema` prints the task config JSON Schema | `harbor task --help` |
| H3 | Default verifier mode | **shared**, unless `[verifier.environment]` is set (then separate) | `H/models/task/verifier_mode.py:15-31` (`_resolve_mode(...) or SHARED`) |
| H3 | Forcing shared | `[verifier] environment_mode = "shared"`; it is a validation error together with `[verifier.environment]` | `H/models/task/config.py:587-632` |
| H3 | Lint vs shared | `harbor lint` default rule `shared-verifier` flags every shared-mode task (see C9 in plan.md §1.4) | `H/lint/models.py:27-43`, `H/lint/task.py:277-281`; probe below |
| H4 | Tests location | host `tests/` uploaded to `/tests` after the agent runs | `H/models/trial/paths.py:44`; `H/verifier/verifier.py:222` |
| H4 | Solution location | host `solution/` uploaded to `/solution` by the oracle only | `H/models/trial/paths.py:45`; `H/agents/oracle.py:104` |
| H4 | Script cwd | `exec` without cwd uses `[environment] workdir`, else the image `WORKDIR` | `H/environments/docker/docker.py:1355-1366`, `:1415-1416` (`-w` only when cwd is set) |
| H4 | Reward files | `/logs/verifier/reward.txt` (single float, stored as `{"reward": value}`) or `/logs/verifier/reward.json` (flat key-values). **`reward.json` wins if both exist.** Neither → `RewardFileNotFoundError`. Stale reward files are deleted before `test.sh` runs | `H/models/trial/paths.py:47-48`; `H/verifier/verifier.py:69-89`, `:167-195`, `:299-306` |
| H4 | Stdout capture | test.sh stdout goes to `/logs/verifier/test-stdout.txt` | `H/models/trial/paths.py:259-264`; `H/verifier/verifier.py` (`build_execution_command(..., stdout_path=...)`) |
| H4 | test.sh exit code | **ignored**: the result of the `exec` running test.sh is not checked; only the reward file counts. No reward file → `RewardFileNotFoundError` (null reward). test.sh is `chmod +x`'d as root first and runs as the environment default user | `H/verifier/verifier.py:261-272`, `:298-307` |
| H4 | `.harborignore` | files matching `.harborignore` in `tests/`/`solution/` are not uploaded | `H/models/task/file_filter.py:11-29` |
| H5 | Job dir | `<-o>/<job_name>/`; default `job_name` = `%Y-%m-%d__%H-%M-%S` timestamp. Job summary at `<job_dir>/result.json` | `H/job.py:721-738`; `H/models/job/config.py:402-403` |
| H5 | Trial dir | `<job_dir>/<task_name[:32]>__<7-char shortuuid>/` | `H/models/trial/config.py:585-588` |
| H5 | Trial result | `<trial_dir>/result.json` (`TrialResult`); reward at JSON path `.verifier_result.rewards.reward`; errors at `.exception_info` (also `<trial_dir>/exception.txt`); `verifier_environment_mode` recorded | `H/models/trial/paths.py:289-298`; `H/models/trial/result.py:75-97` |
| H5 | Null reward | `verifier_result` is null or has no rewards → `reward_valid == False` | `H/models/trial/result.py:123-129` |
| H5 | Runtime layout (S0.3) | `runs/smoke/oracle/2026-11-30__17-00-54/harbor_smoke__jvubsxh/{agent/oracle.txt, artifacts/, config.json, lock.json, result.json, trial.log, verifier/{reward.txt,test-stdout.txt}}`. nop leaves `agent/` empty. Job `result.json` keys: `finished_at, id, n_total_trials, started_at, stats, updated_at`; `stats.evals["<agent>__adhoc"].metrics[0].mean` and `.reward_stats.reward` map reward → trial names | S0.3 runs (below) |
| H5 | Host log copies | `<trial_dir>/verifier/` (mounted from `/logs/verifier`: `reward.txt`, `test-stdout.txt`, our own files), `<trial_dir>/agent/` (oracle writes `oracle.txt`), `<trial_dir>/trial.log` | `H/models/trial/paths.py:12-49`, `:249-264`; `H/agents/oracle.py:21` |
| H6 | Container naming | Docker Compose project = sanitized `<trial_name>__env` (lowercased; chars outside `[a-z0-9_-]` → `-`); service `main` | `H/trial/trial.py:1468`; `H/environments/docker/docker.py:94-107`, `:718`; `H/environments/docker/docker-compose-build.yaml` |
| H6 | Labels | standard compose label `com.docker.compose.project=<project>` (Harbor filters on it) | `H/environments/docker/docker_unix.py:209-215` |
| H6 | `--no-delete` effect (runtime, S0.3) | stop runs `docker compose down` (**containers removed, images kept**); `--delete` runs `down --rmi local --volumes --remove-orphans`. Leftover after `--no-delete`: image `<project>-main:latest`, e.g. `harbor_smoke__jvubsxh__env-main:latest`; `docker ps -a` showed no Harbor containers. Cleaned by `make docker-clean` (S1.4) | `H/environments/docker/docker.py:1187-1220`; S0.3 `docker images` / `docker ps -a` |
| H6 | Network none | `network_mode: none` compose overlay exists for `no-network` | `H/environments/docker/docker-compose-no-network.yaml` |
| H7 | `--ae` | **exists**: `--ae, --agent-env KEY=VALUE` (repeatable). Oracle comment says the trial scopes agent `extra_env` around the run, with `[solution] env` taking priority. Not yet verified at runtime | `harbor run --help`; `H/agents/oracle.py:35-42`, `:126-136` |
| H8 | Task linters | `harbor lint TASK_DIR...` (static; `--json`, `--ignore`, `--select`, `--extend-select`), exit 1 on findings. `harbor check <path>` is an LLM rubric check (default agent `claude-code`, model `claude-sonnet-4-6`), so it costs money and needs keys. No `harbor tasks check` | `harbor lint --help`, `harbor check --help`, `harbor tasks --help` (no subcommands) |
| H8 | Lint default rules | `invalid-task-config, unknown-config-field, invalid-task-files, shared-verifier, artifact-log-overlap, overlapping-artifacts, compose-*, unpinned-python-dependency, verifier-runtime-install, verifier-network-download, agent-image-test-leak`. Not default: `root-agent`, `unpinned-image` | `H/lint/models.py:27-43` |

### Lint probe (S0.2)
Two scratch tasks in `work/lintprobe/` (gitignored), both with `[verifier] environment_mode = "shared"`;
`top` has a top-level `base_commit`, `meta` has `[metadata] base_commit`.
```text
$ .venv/bin/harbor lint work/lintprobe/top work/lintprobe/meta --json
[ {"rule": "shared-verifier", "path": ".../meta/task.toml", ...},
  {"rule": "shared-verifier", "path": ".../top/task.toml", ...},
  {"rule": "unknown-config-field", "path": ".../top/task.toml",
   "message": "Unknown field 'base_commit'; remove or correct it."} ]
EXIT=1
$ python -c "TaskConfig.model_validate_toml(<top>)"
top-level loads OK; dump has base_commit: False
```

### Consequences for SpecForge
- Keep A6: always write `[verifier] environment_mode = "shared"` explicitly.
- Our gauntlet runs `harbor lint --ignore shared-verifier <task>` and must exit 0 (C9).
- `base_commit` lives under `[metadata]` (A7). A top-level key would be silently dropped by Harbor and flagged by lint (C10).
- Reward: write only `reward.txt`. Never write `reward.json`; name the details file `grading_details.json`.
- Read the reward from `<-o>/<job_name>/<trial>/result.json` → `.verifier_result.rewards.reward`. Pass `--job-name` only if verified necessary; otherwise glob the single trial dir.

### Smoke task (S0.3)
`fixtures/harbor_smoke/` (python:3.12-slim by digest, explicit shared verifier) with the PDF commands:
```text
$ harbor lint --ignore shared-verifier fixtures/harbor_smoke        -> exit 0
$ harbor run -p fixtures/harbor_smoke -a nop -k 1 -o runs/smoke/nop --no-delete -y
  -> reward = 0.0 | mode = shared | exception = None   (24 s incl. first build)
$ harbor run -p fixtures/harbor_smoke -a oracle -k 1 -o runs/smoke/oracle --no-delete -y
  -> reward = 1.0 | mode = shared | exception = None   (12 s)
```
`harbor run` exits 0 in both cases; the exit code does not reflect the reward, so always parse `result.json`.

## Submission template / Google Doc reconciliation (§1.5 Q8)

Updated 2026-11-30 (S-0.6). Sources are transcribed in `docs/innodata_hackathon_reference.md`.

| Item | Status | Detail |
|---|---|---|
| Downloadable template | found: the 11-slide idea-submission deck (reference Part 2) | no task-format details; becomes submission artefact S6.4 |
| Google Doc | fetched via `.../document/d/1dk_C057AJFQsL5UzmNZ1YoQB7AWSml7go0NUrX-UrCM/export?format=txt` (HTTP 200, 6761 bytes) | same text as the PDF (reference Part 1). The `AWSmI7` spelling returns HTTP 404 |
| A7 (task.toml fields) | **confirmed** | sources only require `base_commit` (40 hex) plus "repository details, base commit hash, and licensing". Kept under `[metadata]` (C10) |
| A8 (F2P/P2P format) | **confirmed** | sources only say "SWE-bench-style"; sorted JSON arrays of pytest node IDs |
| `pip install "harbor==0.25.*"` | **confirmed equal to our pin** | `pip index versions harbor`: 0.25.0 is the only 0.25.x release (also 0.24.0, 0.26.0, 0.27.0) |

`docs/innodata_hackathon_reference.md` Part 3 notes the slide-deck template is the "downloadable template"; it has no task.toml or F2P/P2P field details.

## click notes (S0.5, base 8.5.1 = cf19179e8e2fd54c601378cec9e0d21bb12b6fb1)

| Fact | Value | Evidence |
|---|---|---|
| pytest config | `[tool.pytest.ini_options]`: `testpaths = ["tests"]`, `filterwarnings = ["error"]`, marker `stress`, `addopts = "-m 'not stress'"` | `work/click/pyproject.toml` |
| Consequence: warnings | any warning is an error (R7). The outcome plugin and feature tests must emit none. No custom markers (only `stress` is registered) | same |
| Consequence: stress tests | 31000 parametrized `stress` cases are deselected by `addopts`; P2P is built from the default (non-stress) run | baseline summary below |
| Changelog file | **`CHANGES.md`** (not `CHANGES.rst` as plan §2.3/§1.5 Q7 assumed) | `ls work/click` |
| Build backend | `flit_core>=3.11,<4`; image pins `flit_core==3.12.0` and installs with `--no-build-isolation --no-deps -e .` | `work/click/pyproject.toml` `[build-system]` |
| Test deps | dependency group `tests = ["pytest"]`; `uv.lock` pins `pytest 9.0.2`, `iniconfig 2.3.0`, `packaging 26.0`, `pluggy 1.6.0`, `pygments 2.20.0` (all pinned in `config/click.toml [image]`) | `work/click/uv.lock` |
| System deps | `less` is required: `tests/test_utils/test_echo_via_pager.py` parametrizes `pager_cmd` over `less`; without it 24 tests fail in `python:3.12-slim` | first baseline run: `24 failed, 2410 passed` |
| Skips | 24 skipped, all Windows-only (`msvcrt`, Windows editor paths, "Windows-only test") | `pytest -rs` |
| Baseline (network none, 3 runs) | `2434 passed, 24 skipped, 31000 deselected, 1 xfailed`, about 9 s each | `scripts/baseline.sh` |
| Image | `specforge/click-base:cf19179e8e2f`, Python 3.12.16, `git status --porcelain` empty, HEAD = base_commit | `docker run ... git -C /app ...` |

### Harness (S1.1)
- A collection error in one module makes pytest abort the whole session (no tests run). `test.sh` therefore passes `--continue-on-collection-errors`, so under nop a feature module that fails to import still leaves the P2P results intact (C3). Found by `tests/test_harness.py`.
- The outcome plugin under click's `filterwarnings = error` and pytest 9.0.2 in the base image: `2434 passed, 24 skipped, 31000 deselected, 1 xfailed`, outcomes file has 2459 entries (`passed` 2434, `skipped` 24, `xfailed` 1), `git status --porcelain` stays empty (`-p no:cacheprovider`).

### Golden task (S1.3)
- `harbor lint --ignore shared-verifier fixtures/golden_task` exits 0 (`[environment] workdir = "/app"`, metadata under `[metadata]`).
- Each PDF run takes about 27–33 s end to end (Harbor rebuilds `<trial>__env-main` per trial from `environment/Dockerfile`, but Docker's layer cache makes it quick once `specforge/click-base` has been built from the same Dockerfile). Build still needs network (git fetch, pip).
- Verifier files on the host: `<trial>/verifier/{reward.txt, grading_details.json, outcomes.json, pytest.log, test-stdout.txt}`.
- `network_mode = "no-network"` is **not** set in the golden task; see the S1.4 probe below.

### Learnings (S1.4)
| Topic | Fact | Evidence |
|---|---|---|
| Timings (WSL2, Docker 29.9.1) | golden nop/oracle trials 27–33 s each (`Total runtime` 28/28/27/33 s); smoke 12–24 s; the no-network probe 44 s (first build of the egress sidecar). The full suite inside a trial takes about 10 s | S1.3 / S1.4 run output |
| Trial image per run | every trial builds its own `<trial>__env-main:latest` (about 242 MB for click, cache-backed by `specforge/click-base`); `--no-delete` leaves it behind | `docker images` after S1.3 |
| Image labels | trial images carry `com.docker.compose.project=<trial>__env`, `com.docker.compose.service=main`, `com.docker.compose.version` (5.6.0 here). `specforge/click-base` has no labels | `docker image inspect --format '{{json .Config.Labels}}'` |
| `make docker-clean` | `scripts/docker_clean.sh`: removes **stopped** containers whose project label matches `__[a-z0-9]{7}__env$`, then images labelled `service=main` whose repo is `<project>-main` with the same pattern. Running containers, in-use images and non-trial images (`specforge/click-base`, `harbor-prebuilt:*`, `alpine/curl`) are kept. Idempotent | S1.4 acceptance + decoy test in HANDOFF Entry 12 |
| Verifier files on the host | `<trial>/verifier/{reward.txt, grading_details.json, outcomes.json, pytest.log, test-stdout.txt}`; `<trial>/agent/oracle.txt` has `solve.sh` output (empty dir for nop) | S1.3 trial dirs |
| `harbor run` exit code | 0 regardless of reward; always parse `<trial>/result.json` | S0.3, S1.3 |

### `network_mode = "no-network"` probe (S1.4, WSL2)
Scratch copy `work/netprobe/golden_task_nonet` (gitignored) = golden task + `[environment] network_mode = "no-network"` + one `urlopen("https://pypi.org")` line at the end of `solve.sh`.
- Harbor first runs a kernel probe container (`alpine:3.23.4@sha256:5b10f4…`, `docker.py:124`, `:981-1011`; false → egress control disabled and any non-public policy raises `ValueError`, `docker.py:1448-1455`). On this WSL2 kernel the probe passed: Harbor built `harbor-prebuilt:harbor-docker-egress-control-sidecar--9af3dc172792cee8` and ran the trial.
- Result: `harbor lint --ignore shared-verifier` exit 0; `harbor run ... -a oracle` reward 1.0, `p2p_failed` 0, exception None; in `agent/oracle.txt` the fetch failed with `URLError: Remote end closed connection without response` → `NET=blocked`. The image build (git fetch, pip) still had network.
- The sidecar image is a shared cache and is **not** removed by `make docker-clean`.
- Not yet adopted: whether task.toml sets `no-network` is decided in S2.4/S2.6, because judges' kernels may fail the probe (then Harbor raises instead of running). The `--network none` sandbox run stays the P0 no-network evidence.
