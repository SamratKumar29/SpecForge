"""Verifier harness copied into every task: outcome plugin, reward script, scripts."""

from pathlib import Path

import jinja2

HARNESS_DIR = Path(__file__).parent
RUNTIME_FILES = ("outcome_plugin.py", "compute_reward.py")


def render(template: str, **ctx) -> str:
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(HARNESS_DIR),
        undefined=jinja2.StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    return env.get_template(template).render(**ctx)
