# SpecForge

Coding task factory for the Innodata AI Hackathon (Track 1). It generates Harbor 0.25.x
feature-development task packages from `pallets/click` at a pinned release commit.

Status: skeleton only. See `plan.md` and `HANDOFF.md`.

## Setup

Requires Python 3.12, git, make and Docker.

```sh
make setup          # create .venv and install specforge in editable mode
make test           # run the pipeline's own unit tests
.venv/bin/specforge --version
```

Copy `.env.example` to `.env` and fill in provider keys locally. Keys are read only from
environment variables.
