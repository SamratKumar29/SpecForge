"""Pipeline data models (plan.md §2.3)."""

from enum import Enum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Sha40 = Annotated[str, Field(pattern=r"^[0-9a-f]{40}$")]
ReqId = Annotated[str, Field(pattern=r"^R[1-9][0-9]*$")]


class _Model(BaseModel):
    # LLM output is validated against these models; unknown keys are errors.
    model_config = ConfigDict(extra="forbid")


class Category(str, Enum):
    NEW_OPTION = "new_option_or_param"
    BEHAVIOUR_CHANGE = "behaviour_change"
    VALIDATION = "validation_error_semantics"
    INTERACTION = "feature_interaction"


class BehaviourFingerprint(_Model):
    target_symbol: str
    trigger: str
    observable_effect: str
    subsystem: str


class NoveltyEvidence(_Model):
    base_commit: Sha40
    upstream_main_commit: Sha40
    grep_hits: dict[str, list[str]]
    llm_verdict: Literal["novel", "exists", "unsure"]
    llm_cited_lines_verified: bool


class CandidateFeature(_Model):
    id: str
    slug: str
    title: str
    category: Category
    summary: str
    rationale: str
    fingerprint: BehaviourFingerprint
    proposed_public_names: list[str]
    novelty: NoveltyEvidence | None = None
    status: Literal["proposed", "rejected", "accepted"]
    reject_reason: str | None = None


class Requirement(_Model):
    id: ReqId
    text: str


class InterfaceItem(_Model):
    kind: Literal["function", "class", "method", "parameter", "attribute", "exception", "cli_behaviour"]
    qualified_name: str
    signature: str | None
    semantics: str


class Example(_Model):
    title: str
    code: str
    expected: str
    exact: bool


class TaskSpec(_Model):
    task_id: str
    slug: str
    title: str
    category: Category
    subsystem: str
    repo: str
    base_tag: str
    base_commit: Sha40
    summary: str
    requirements: list[Requirement]
    interface: list[InterfaceItem]
    examples: list[Example]
    out_of_scope: list[str]
    exact_strings: list[str]


class TestSuite(_Model):
    __test__ = False  # not a pytest test class

    filename: str
    content: str
    coverage: dict[str, list[ReqId]]
    fail_to_pass: list[str]
    pass_to_pass: list[str]
    dropped: list[dict]


class ReferenceSolution(_Model):
    patch: str
    files_touched: list[str]
    symbols_touched: list[str]
    iterations: int


class CheckResult(_Model):
    name: str
    status: Literal["pass", "fail", "error", "skipped"]
    priority: Literal["P0", "P1", "P2"]
    expected: float | None = None
    actual: float | None = None
    metrics: dict[str, float | int | str] = {}
    log_path: str | None = None
    duration_s: float


class ValidationResult(_Model):
    task_id: str
    base_commit: Sha40
    harbor_version: str
    checks: list[CheckResult]
    p0_passed: bool
    p1_passed: bool | None


class AttemptRecord(_Model):
    run_id: str
    candidate_id: str
    stage: str
    attempt: int
    outcome: Literal["ok", "retry", "repair", "reject", "error"]
    reason: str | None
    llm_calls: int
    tokens_in: int
    tokens_out: int
    cost_usd: float
    duration_s: float
    manual_fix: bool = False


class ApiSymbol(_Model):
    name: str  # preferred public path, e.g. "click.Option" or "click.testing.CliRunner"
    defined_in: str  # e.g. "click.core.Option"
    kind: Literal["class", "function", "constant"]
    signature: str  # "(a, b=1) -> int"; classes use the effective __init__ without self
    params: list[str]  # parameter names, "*"/"**" prefixed for varargs
    bases: list[str]  # direct base names as written
    ancestors: list[str]  # transitive in-repo base names, sorted
    methods: list[str]  # public method names, sorted
    exported: bool  # re-exported from the top-level package
    subsystem: str
    path: str  # repo-relative file
    line: int


# Models exported as JSON Schema by `specforge schema`.
SCHEMA_MODELS: tuple[type[BaseModel], ...] = (
    CandidateFeature,
    TaskSpec,
    TestSuite,
    ReferenceSolution,
    ValidationResult,
    AttemptRecord,
)
