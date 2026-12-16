
# AI Content & Storyboard Studio

AI-powered transformation of technical and educational information into structured, audience-specific storyboards for media production.

**Version:** 0.2
**Status:** End-to-end implementation, regression testing, security engineering and clean-environment verification completed; remote-CI verification remains
**Project:** Ironhack AI Consulting & Integration – Week 3

## 1. The Problem

Transforming complex technical documentation into accessible educational media content requires time, subject knowledge, creative thinking and production planning.

Content producers and instructional designers must identify relevant information, adapt it to a target audience, develop a narrative and prepare visual concepts.

This project explores how AI can support and partially automate this process while maintaining structured outputs, source traceability and human creative control.

## 2. The Solution

AI Content & Storyboard Studio combines factual source material with a creative brief and transforms them into a structured video storyboard.

Each storyboard contains:

- Title and learning objective.
- Individual scenes and durations.
- Shot types and visual direction.
- Narration.
- On-screen text.
- Source references.
- Warnings, where applicable.

Day 2 established input validation and the Notion client. Day 3 added the reusable system prompt, Pydantic output/contextual validation, the OpenAI transformation, end-to-end orchestration and automatic evidence collection. The integration records an application-level LLM request representation, explicit request states and execution metrics, displays source quotes in Notion, preserves the original learning objective in Python and distinguishes confirmed delivery from evidence-writing failure. Generated storyboards remain drafts requiring human review.

## 3. Initial Use Case

The initial case study uses the Sony Alpha 7R III instruction manual as source material for educational camera tutorials.

Example tutorial topics:

- Taking your first photograph.
- Attaching a lens.
- Understanding autofocus.
- Recording video.
- Using camera controls.

The application is designed around a reusable data structure rather than camera-specific application logic.

## 4. System Architecture

```mermaid
flowchart TD
    A[Source Material + Creative Brief] --> B[Local JSON]
    B --> C[Strict Input Validation]
    C --> D{Early project_id duplicate?}
    D -->|Yes: stop| X[Safe error + failure evidence]
    D -->|No| E[Prepare minimal LLM request]
    E --> F[OpenAI structured transformation]
    F --> G[Structural + contextual validation]
    G -->|Invalid or insufficient: stop| X
    G --> H[Python builds final draft record]
    H --> I[Final validation + duplicate check]
    I --> J[Notion delivery]
    J --> K{Confirmed page?}
    K -->|No| X
    K -->|Yes| L[Draft record + human review]

    subgraph Evidence[Cross-cutting application evidence]
        EV[Stage files, metrics, request states, sanitized errors]
    end
    B -.-> EV
    C -.-> EV
    D -.-> EV
    E -.-> EV
    F -.-> EV
    G -.-> EV
    H -.-> EV
    J -.-> EV

    S[Standalone Notion schema check] -. read-only preflight .-> T[Expected 13-property schema]
    Q[Tests + pre-commit + Gitleaks + GitHub Actions] -. development/security controls .-> C
```

The complete workflow is implemented: input validation, early duplicate checking, one structured OpenAI transformation, structural and contextual validation, Python-owned final output construction, final duplicate checking, Notion delivery confirmation and per-run evidence collection. Safe error formatting applies at application boundaries. The standalone schema check and development/security controls are outside the paid normal workflow.

For detailed architecture, trust boundaries and validation rules, see `DESIGN.md` and `contracts.md`.

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic and integration |
| JSON | Structured data exchange |
| Pydantic | Strict input and contextual output validation |
| OpenAI API | Configurable structured storyboard generation |
| Notion API | Destination system |
| Pytest | Automated testing |
| Git and GitHub | Version control |
| VS Code and Codex | Development environment |

## 6. Project Objectives

- Connect two independent systems.
- Define and enforce system contracts.
- Integrate an LLM into a controlled workflow.
- Separate deterministic application logic from creative AI tasks.
- Validate input and output.
- Handle failures and prevent duplicate records.
- Maintain source traceability.
- Explore the practical value of AI-assisted content production.

## 7. Repository Structure

```text
ai-content-storyboard-studio/
├── README.md
├── AGENTS.md
├── contracts.md
├── DESIGN.md
├── FUTURE_DEVELOPMENT.md
├── OBSERVATIONS.md
├── RESEARCH_FINDINGS.md
├── requirements.txt
├── .env.example
├── .gitignore
├── .pre-commit-config.yaml
├── .github/workflows/ci.yml
├── prompts/storyboard_system_prompt.txt
├── src/
│   ├── input_validation.py
│   ├── output_validation.py
│   ├── llm_transform.py
│   ├── notion_client.py
│   ├── integration.py
│   ├── evidence.py
│   └── error_formatting.py
├── examples/             # JSON fixtures
├── scripts/              # simulated failure evidence generator
├── tests/
├── evidence/             # live and simulated run evidence
└── docs/
    ├── ILLUSTRATION_INDEX.md
    ├── EVIDENCE_INDEX.md
    ├── VERIFICATION_HISTORY.md
    └── diagrams/
```

The repository contains the Day 2 source loader and Notion client, plus the Day 3 prompt, OpenAI transformer, output validator, end-to-end integration and automatic evidence collection.

## 8. Documentation

| File | Description |
|---|---|
| AGENTS.md | Instructions for the AI coding assistant |
| contracts.md | Input, LLM and output contracts |
| DESIGN.md | Architecture, trust boundaries and success criteria |
| FUTURE_DEVELOPMENT.md | Future features and research questions |
| RESEARCH_FINDINGS.md | Thematic learning, engineering findings and research notes |
| [docs/ILLUSTRATION_INDEX.md](docs/ILLUSTRATION_INDEX.md) | Educational diagram catalogue and verification status |
| [docs/VERIFICATION_HISTORY.md](docs/VERIFICATION_HISTORY.md) | Reported and independently verified review cycles |
| src/ | Python application code |
| examples/ | Example inputs and outputs |
| tests/ | Automated tests |
| evidence/ | Evidence of successful and failed runs |
| [docs/EVIDENCE_INDEX.md](docs/EVIDENCE_INDEX.md) | Required failure-scenario evidence map |
| `.github/workflows/ci.yml` | Test and full-history secret-scanning CI |
| `.pre-commit-config.yaml` | Local staged-change Gitleaks protection |

The four JSON files in `examples/` are manually prepared test fixtures:

| File | Purpose | Status |
|---|---|---|
| `input_valid.json` | Valid source material and creative brief | Test fixture |
| `input_invalid.json` | Missing fields and invalid duration type | Rejection test fixture |
| `llm_response.json` | Contract-shaped storyboard response | Manually prepared fixture, not an actual LLM response |
| `output_record.json` | Contract-shaped final output record | Manually prepared fixture, not an actual generated delivery |

Day 2 evidence includes:

- `evidence/day2_notion_connection.txt` — successful connection test.
- `evidence/day2_duplicate_rejection.txt` — duplicate assignment rejection.
- `evidence/day2_notion_storyboard.webp` — delivered storyboard view.
- `evidence/day2_notion_response.json` — original successful POST response with Notion identifiers and the private page URL anonymized for public sharing.
- `evidence/day3_llm_response.json` — successful live OpenAI response preserved for evidence.
- `evidence/runs/unknown-20261216T093521868421Z-78870db7/` — Test A invalid-input evidence.
- `evidence/runs/PROJECT-001-20261216T093735444481Z-93ef1d02/` — Test B duplicate-detection evidence.
- `evidence/runs/PROJECT-003-20261216T094023272450Z-443e73f1/` — Test C successful live integration evidence, including all six stage files.
- `docs/EVIDENCE_INDEX.md` — map of all six required failure scenarios to live, simulated and automated evidence.
- `evidence/simulated_runs/` — controlled local demonstrations for missing input, invalid input type, invalid LLM JSON, missing LLM output fields and Notion delivery failure. These are simulated, not live service responses.
- `evidence/day3_notion_database.webp` — Notion database view after live testing.
- `evidence/day3_notion_generated_storyboard.webp` — Generated storyboard view in Notion.

## 9. Installation and Setup

Setup with Python 3.11.7:

```bash
python3.11 --version  # should report Python 3.11.7
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Required only for live OpenAI and Notion commands:

- OPENAI_API_KEY
- NOTION_API_KEY
- NOTION_DATA_SOURCE_ID
- OPENAI_MODEL

API credentials must never be committed to the repository.

For live execution, create a private `.env` from the template and fill in the
values locally. Do not display, paste or commit the values, and do not include
them in evidence:

```bash
cp .env.example .env
# Edit .env locally with your own values; never display or commit it.
```

Tests, dry-run mode, schema tests and simulated failure demonstrations use synthetic configuration or mocked boundaries and do not require `.env`, credentials or network access.

Optional development and security tooling:

- Gitleaks 8.30.1 for local secret scanning.
- Pre-commit for staged-change protection.
- GitHub Actions for remote test and history-scanning CI.

## 10. Running Local Tests and Application Commands

Run the complete offline regression suite:

```bash
python -m pytest -q
```

The independently verified baseline is 375 passing tests. This command is
offline and does not require credentials or external services.

Validate the valid input fixture:

```bash
python -m src.input_validation examples/input_valid.json
```

Validate the invalid input fixture and confirm that it is rejected:

```bash
python -m src.input_validation examples/input_invalid.json
```

Test the Notion connection manually (live Notion request; requires `.env`):

```bash
python -m src.notion_client --connection-test
```

Run the standalone read-only Notion schema check (live Notion request; no write). It returns exit code 0 when the expected properties and required options are compatible, and exit code 1 otherwise:

```bash
python -m src.notion_client --schema-check
```

Deliver the storyboard fixture to Notion (live request; creates a Notion page if the project ID is unused):

```bash
python -m src.notion_client --deliver examples/output_record.json
```

The Day 2 Notion connection succeeded with HTTP status 200, and the storyboard fixture was delivered successfully. The Notion client uses API version `2025-09-03`.

Prepare the OpenAI request without accessing credentials or making an API call:

```bash
python -m src.llm_transform examples/input_valid.json --dry-run
```

Run the live OpenAI transformation after configuring `OPENAI_API_KEY` and `OPENAI_MODEL` (paid external request):

```bash
python -m src.llm_transform examples/input_valid.json
```

The first live API connection using `gpt-4.1-mini` succeeded, but the response was correctly rejected because scene 4 contained a non-matching source quote. After the diagnostic message was improved, a second request using the same model, prompt and input passed contextual validation. The successful response is preserved in `evidence/day3_llm_response.json`.

Validate a saved LLM response and construct the final draft output record independently:

```bash
python -m src.output_validation evidence/day3_llm_response.json examples/input_valid.json
```

Run the complete workflow (live OpenAI request and, if valid, Notion page creation):

```bash
python -m src.integration examples/input_valid.json
```

Generate reproducible simulated failure evidence without credentials or external APIs:

```bash
python scripts/generate_failure_evidence.py
```

The live Day 3 tests were:

| Test | Result |
|---|---|
| A — invalid input | Exit 1; three validation errors; no external API calls; one evidence file. Measured application time: 0.002 seconds. |
| B — duplicate `PROJECT-001` | Exit 1; OpenAI not attempted; no page created; two evidence files. Early duplicate check: 0.456 seconds; total application time: 0.458 seconds. |
| C — successful `PROJECT-003` | Exit 0; four scenes of 10, 15, 15 and 20 seconds; all quotes matched; six evidence files. |

Test C used requested model `gpt-4.1-mini` and returned model `gpt-4.1-mini-2025-04-14`. It used 953 input tokens, 551 output tokens and 1,504 total tokens. OpenAI took 7.217 seconds, the early Notion duplicate check took 0.353 seconds, Notion delivery took 0.692 seconds and total measured application execution took 8.341 seconds.

These measurements exclude manual source and brief preparation, human review, corrections and other production work. They do not establish productivity improvements, monetary savings or statistical reliability.

`PROJECT-001` and `PROJECT-003` have already been delivered in the current demonstration Notion database. A new successful live delivery therefore requires a previously unused `project_id`; duplicate rejection for those existing IDs is expected behavior, not an application failure.

To prepare a new demonstration input without changing the committed fixture or overwriting prior evidence, copy `examples/input_valid.json` to a separate local file, change only its `project_id` to an unused value, and run the integration with that file:

```bash
cp examples/input_valid.json /tmp/input_project_new.json
# Edit /tmp/input_project_new.json and set a previously unused project_id.
python -m src.integration /tmp/input_project_new.json
```

The integration creates a new unique evidence directory for the run.

### Optional local security checks

Install Gitleaks 8.30.1 separately and scan available Git history with redacted output:

```bash
gitleaks git --log-opts="--all" --redact=100 .
```

Install and run the local staged-change hook:

```bash
pre-commit install
pre-commit run
```

`pre-commit run` checks staged changes, which is the scope of the configured
commit hook. Use `pre-commit run --all-files` only when deliberately scanning
the entire working tree.

The repository also contains `.github/workflows/ci.yml`, which runs tests and a full-history Gitleaks scan on pushes and pull requests. Remote CI execution has not yet been verified.

## 11. Project Scope

Completed functionality covers:

Local JSON → Strict Pydantic Input Validation → Early Duplicate Check → OpenAI Transformation → Pydantic and Contextual Validation → Draft Output Record → Final Duplicate Check → Confirmed Notion Delivery → Sanitized Evidence

The Notion client uses `project_id` as the unique assignment identifier and stores processed project IDs in Notion itself. The same `source_id` can be reused for different projects. Duplicate checking works for sequential executions, but it does not guarantee protection against concurrent requests.

Automated source extraction, additional content formats, graphical interfaces, media generation and additional destination systems are outside the current scope.

## 12. Limitations and Human Review

AI-generated storyboards may contain factual inaccuracies, unsuitable creative suggestions or unrealistic production timings.

Structural validation does not guarantee factual accuracy, educational quality or production feasibility.

Exact source-quote matching improves traceability but does not prove that every generated factual claim is supported by the source. Human factual and educational review remains necessary. Two live requests are insufficient to establish a meaningful model failure rate.

All generated storyboards remain drafts requiring human review.

Measured application execution time is not total human production time. The efficiency and commercial value of the automated workflow have not yet been established.

## 13. Source Material

Sony Alpha 7R III (ILCE-7RM3) Instruction Manual.

Official document:
https://www.sony.com/electronics/support/res/manuals/4728/f51f7b80de21001b082bce1e3aa94384/47287794M.pdf

The manual is used as reference material for educational test assignments. Sony retains its respective intellectual property rights.

This is an independent educational project and is not affiliated with Sony.

## 14. Remaining Verification and Publication Tasks

- Clean-environment installation and offline reproduction are complete and independently verified.
- Execute the configured GitHub Actions workflow remotely.
- Temporary notebook exports and earlier simulated-evidence attempts have been archived outside the repository; the final simulated evidence batch is retained in the repository.
- Remote CI execution remains pending.
- Complete the final review and prepare the Day 5 presentation and submission.

## 15. Future Development

Potential extensions include automated source processing, visual storyboards, additional content formats, Figma integration and comparative workflow efficiency studies.

See `FUTURE_DEVELOPMENT.md` for the complete backlog.

## 16. About

Developed by Benji Müller as part of the Ironhack AI Consulting & Integration Bootcamp, December 2026.

The project explores the intersection of artificial intelligence, media production, instructional design and workflow automation.
