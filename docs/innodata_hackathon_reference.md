# Innodata AI Hackathon: Reference Material

> Single-file transcription of the organiser material, for use by humans and AI coding assistants. Place at `docs/innodata_hackathon_reference.md`.
> Sources: (1) "Participant Guide & Technical Specifications" PDF, (2) "Innodata IDEA SUBMISSION" slide deck (11 slides), (3) the Hack2skill submission page (from a screenshot).
> Parts 1 to 3 are transcribed as given. Where they and the plan disagree, **Part 1 (the guide PDF) is the source of truth.** Part 4 holds notes that are NOT from the sources.

---

## Part 1: Participant Guide & Technical Specifications (PDF)

*This document outlines the full requirements, architecture standards, evaluation criteria, and deliverable specifications for participants competing in the Innodata AI Hackathon.*

### Track Architectures & Core Objectives

#### Track 1: Coding Task Factory
- **Objective:** Participants must build an automated task factory pipeline rather than handcrafting individual tasks. The pipeline reads a supplied software repository and continuously produces realistic feature-development task packages.
- **Task Scope:** Tasks must represent new feature-development tasks or changes to existing behaviour. Bug-fix tasks are out of scope, and tasks cannot start from a modified repository. Every task starts from a real commit of the chosen repository where all existing tests pass.
- **Pipeline Input:** The pipeline runs on a local clone of one of the three public starting repositories checked out at a chosen starting commit.
- **Task Variation Strategy:** The factory must produce 5 distinct, substantively different tasks from a single repository. Tasks must differ in behaviour, rules, or interactions; simple rewording or renaming does not constitute variation.

#### Track 2: Visual Problem & Model Evaluation
- **Objective:** Participants select their own image family and define a visual problem with practical impact.
- **Deliverables:** Participants submit their pipeline, task outputs, and findings on model strengths and weaknesses.

### Track 1 Starter Repositories & Execution Environments

Participants choose exactly one of three public open-source GitHub repositories as their foundation. Arbitrary repositories or projects built in Django, Flask, FastAPI, React, Java, or Kotlin are not permitted.

| Repository | Language | Core domain | Test runner | Development commands |
|---|---|---|---|---|
| `pallets/click` | Python | Toolkit for command-line interfaces | pytest | `pip install -e .` and `pytest` |
| `colinhacks/zod` | JavaScript / TypeScript | Schema-validation library | vitest | Node.js, `pnpm install && pnpm build`, and `vitest` |
| `open-source-parsers/jsoncpp` | C++ | JSON library | CMake and ctest | C++ compiler, CMake, and `ctest` |

### Commit Selection & Pipeline Language
- **Starting Commit:** Teams select a real, recent, stable commit (a release tag is ideal). The repository must build and pass its existing test suite at this commit. The full 40-character commit hash must be recorded in `task.toml` under `base_commit`. Generated features must not exist upstream.
- **Pipeline Implementation:** The pipeline itself can be written in any programming language (Python is suggested). However, every generated task must run using the chosen repository's own language, dependencies, and test runner.

### Task Package Specification & Harbor Interface

Track 1 tasks strictly adhere to the Harbor framework (version 0.25.x). Harbor is installed via `pip install "harbor==0.25.*"`.

#### Local Environment Requirements
- **Docker:** Must be running. Harbor builds every task environment and executes all tests inside Docker containers.
- **Harbor CLI:** Version 0.25.x available on PATH.
- **Git:** Installed to clone target repositories and generate patches.
- **Model API Access:** Maintained within event usage limits with keys kept in environment variables.

#### Task Package Directory Structure

Each task is contained in a single folder containing five core components:
- `instruction.md`: The complete requirement document; this is the only file visible to the AI coding system being evaluated.
- `solution/`: The reference implementation provided as a code patch.
- `tests/`: Contains new feature tests, list of existing regression tests, and test runners. Includes SWE-bench-style `tests/fail_to_pass.json` and `tests/pass_to_pass.json` files.
- `environment/`: A Dockerfile that builds the repository starting at the recorded commit.
- `task.toml`: Task metadata including repository details, base commit hash, and licensing.

### Validation Matrix & Automated Grading

Harbor evaluates submission task packages inside isolated Docker containers by executing two standard validation passes:

- **Baseline (nop) Check:** `harbor run -p <task_dir> -a nop -k 1 -o <out_dir> --no-delete -y`. Leaves the repository untouched. Expected reward is **0.0** (feature tests fail, existing regression tests pass).
- **Oracle (oracle) Check:** `harbor run -p <task_dir> -a oracle -k 1 -o <out_dir> --no-delete -y`. Applies the reference implementation. Expected reward is **1.0** (all feature and regression tests pass).

Reward values are computed as follows: if any regression test fails, reward is 0.0; if all feature tests pass, reward is 1.0; otherwise, reward reflects the share of passing feature tests. A null reward indicates an environmental crash.

### Submission Deliverables & Evaluation Criteria

Both tracks must submit a complete project package consisting of five key components:
1. **Runnable Source Code:** Clean repository containing complete setup and execution instructions.
2. **Sample Outputs:** Inspectable task packages tagged to starting commits for Track 1, or generated tasks and model evaluation findings for Track 2.
3. **Validation Evidence:** Test logs, execution metrics, failure cases, and documented manual fixes. Mutation testing (proving tests detect deliberately broken implementations) is strongly recommended.
4. **Technical Explanation:** Document detailing design decisions, core assumptions, reused components, model choices, and task variation strategies.
5. **Walkthrough Demo:** A video demonstration showing the pipeline operating end-to-end.

### Judging Criteria & Weight Distribution
- **Implementation & Repeatability:** Judges will execute submissions in a standardized Docker environment. Automated pipeline reliability takes precedence over manual output corrections.
- **Validity & Validation Evidence:** Measured by strict adherence to the validation matrix and test suite integrity.
- **Task Quality & Novelty:** Evaluation of feature realisticness, requirement clarity, and meaningful task variation.

*(The source states no numeric weights.)*

### Administrative Rules & Security Scope
- **Team Structure:** Teams of 1 to 4 individuals are allowed, and solo participants are accepted.
- **Security Feature Scope:** Security-related features are permitted if they represent standard feature development. Out of scope: tasks that create or exploit vulnerabilities, malicious code, or tests requiring external network access or real credentials.
- **Model & Tool Usage:** Participants may use any coding agents or models for Track 1 pipelines, provided all tools and models are declared in the technical documentation.
- **Finalist Presentation:** Finalist teams will present live on December 20.

---

## Part 2: Idea Submission Slide Deck (11 slides)

*The deck is a template. Slide 1 has blank fields; slides 2 to 10 contain pre-written text; slide 7 is blank apart from its title. Header on slides 2 to 10: "Innodata AI Hackathon". Tagline: "Build the engines that benchmark the future of AI."*

**Slide 1: Title**
- Team Name:
- Team Leader Name:
- Problem Statement:

**Slide 2: Brief about the Idea**
> Build an automated pipeline that generates testable feature requirements, reference implementations, synthetic images, and verifiable reference answers to evaluate AI coding and multimodal capabilities.

**Slide 3: "Opportunity should be able to explain the following:"**
- How different is it from any of the other existing ideas?
- How will it be able to solve the problem?
- USP of the proposed solution
- Unlike manual benchmark creation, our approach dynamically produces diverse, repeatable tasks with automated validation and regression testing.
- It provides an objective, scalable evaluation strategy that measures true reasoning performance while preventing test data leakage

**Slide 4: List of features offered by the solution**
> It is always better to add a few visual representations (drawings/sketches/illustrations etc.) to your presentation, it adds to the power through which it reaches the audience.
- Automated task generation for feature requirements, reference code, and synthetic visual test cases.
- Integrated test runner that executes evaluation suites, runs regression checks, and calculates accuracy metrics.

**Slide 5: Process flow diagram or Use-case diagram**
> Add a flow diagram or a use case diagram or an architecture diagram.
> The pipeline accepts repository specifications or image parameters, generates task packages with reference tests, runs target AI models, and outputs validated results.

**Slide 6: Wireframes/Mock diagrams of the proposed solution (optional)**
> A lightweight command-line and web dashboard interface for triggering generation pipelines, inspecting task packages, and viewing evaluation reports.

**Slide 7: Architecture diagram of the proposed solution**
*(blank: diagram to be added)*

**Slide 8: Technologies to be used in the solution**
> Python, open-source automation frameworks, Claude Code API, multimodal LLM APIs, and pytest or Harbor framework for evaluation.

**Slide 9: Estimated implementation cost (optional)**
> Low execution cost utilizing organizer-provided Claude Code subscriptions, event model API credits, and lightweight open-source tooling.

**Slide 10: Add as per the requirements of the hackathon**
> Delivers runnable source code, sample task packages, validation test logs, technical documentation, and a live working prototype demonstration.

**Slide 11: Thank you**

---

## Part 3: Submission Page (from screenshot)

**Submission Instruction**

- "Click here to download template" (link on the page; this is the slide deck in Part 2)
- For the Innodata AI Hackathon, teams must clone one of three designated repositories (`pallets`, `zod`, or `jsoncpp`) at a verified baseline commit to engineer an automated task-generation pipeline using Harbor v0.25.x. Every generated containerized task package must conform to Harbor's standardized architecture.
- Detailed report (Google Doc): `https://docs.google.com/document/d/1dk_C057AJFQsL5UzmNZ1YoQB7AWSml7go0NUrX-UrCM/edit?tab=t.0#heading=h.alwe40qrso5m` *(verified 2026-11-30: lowercase `l` in `AWSml7`; the `AWSmI7` spelling returns 404. Its content is the same as Part 1)*
- The repository list to be used for submission (Compulsory):
  - https://github.com/pallets/click
  - https://github.com/colinhacks/zod
  - https://github.com/open-source-parsers/jsoncpp

| | |
|---|---|
| Starting Date | 10/11/2026 04:06:00 PM (IST) |
| Ending Date | 06/12/2026 11:55:00 PM (IST) |

*The page does not state the date format. On 2026-11-30 the module header read "Prototype Submissions, MODULE CLOSING IN 06d:00h:20m", which confirms DD/MM/YYYY: start Nov 10, **end Dec 6, 2026, 23:55 IST**.*

---

## Part 4: Notes for implementers (NOT from the sources)

1. The slide template's pre-written text mentions synthetic images and multimodal evaluation, which belongs to Track 2. For Track 1 (Coding Task Factory) the slides must be rewritten around the task-generation pipeline. Slides 1, 5 and 7 (team details, flow diagram, architecture diagram) are blank or need replacing.
2. The slide deck suggests organiser-provided Claude Code subscriptions and event model API credits. Check how these are actually issued, since the guide only says model API access is "maintained within event usage limits with keys kept in environment variables".
3. The wireframe slide mentions an optional web dashboard. The guide forbids Django, Flask and FastAPI as the project's own framework, so prefer a static HTML report if a dashboard is built.
4. The Google Doc was fetched on 2026-11-30 and has the same text as Part 1. It adds no field-level detail (for example extra `task.toml` keys or an exact `fail_to_pass.json` schema), so the plan's defaults A7/A8 stand.
