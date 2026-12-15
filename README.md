
# AI Content & Storyboard Studio

AI-powered transformation of technical and educational information into structured, audience-specific storyboards for media production.

**Version:** 0.2
**Status:** Version 0.2 contracts approved; LLM workflow planned for Day 3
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

The Day 2 Notion client delivers validated output-record fixtures to a Notion database for human review and further development. LLM-generated storyboard delivery is planned for Day 3.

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
    A[Source Material and Creative Brief] --> B[Local JSON]
    B --> C[Strict Pydantic Input Validation]
    C --> D[Notion Duplicate Check]
    D --> E[Notion Storyboard Database]
    E --> F[Human Review]
    C -. Planned Day 3 .-> G[LLM Transformation]
    G -. Planned Day 3 .-> H[Output Validation]
    H -. Planned Day 3 .-> D
```

Day 2 implements local source loading, strict input validation and the Notion destination client. The LLM transformation and output validation remain planned Day 3 work.

For detailed architecture, trust boundaries and validation rules, see `DESIGN.md` and `contracts.md`.

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic and integration |
| JSON | Structured data exchange |
| Pydantic | Strict input validation; output validation planned for Day 3 |
| OpenAI API | Storyboard generation |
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
├── requirements.txt
├── .env.example
├── .gitignore
├── src/
├── examples/
├── tests/
└── evidence/
```

The repository contains the Day 2 source loader, input validator, Notion client, examples and integration evidence.

## 8. Documentation

| File | Description |
|---|---|
| AGENTS.md | Instructions for the AI coding assistant |
| contracts.md | Input, LLM and output contracts |
| DESIGN.md | Architecture, trust boundaries and success criteria |
| FUTURE_DEVELOPMENT.md | Future features and research questions |
| src/ | Python application code |
| examples/ | Example inputs and outputs |
| tests/ | Automated tests |
| evidence/ | Evidence of successful and failed runs |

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

## 9. Installation and Setup

Setup:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Required environment variables:

- OPENAI_API_KEY
- NOTION_API_KEY
- NOTION_DATA_SOURCE_ID

API credentials must never be committed to the repository.

## 10. Running Day 2 Tests

Validate the valid input fixture:

```bash
python -m src.input_validation examples/input_valid.json
```

Validate the invalid input fixture and confirm that it is rejected:

```bash
python -m src.input_validation examples/input_invalid.json
```

Test the Notion connection manually:

```bash
python -m src.notion_client --connection-test
```

Deliver the storyboard fixture to Notion:

```bash
python -m src.notion_client --deliver examples/output_record.json
```

The Day 2 Notion connection succeeded with HTTP status 200, and the storyboard fixture was delivered successfully. The Notion client uses API version `2025-09-03`.

## 11. Project Scope

Day 2 currently covers:

Local JSON → Strict Pydantic Input Validation → Notion Duplicate Check → Notion Storyboard Page

The Notion client uses `project_id` as the unique assignment identifier and stores processed project IDs in Notion itself. The same `source_id` can be reused for different projects. Duplicate checking works for sequential executions, but it does not guarantee protection against concurrent requests.

The complete target workflow remains:

Local JSON → OpenAI → Validated Storyboard → Notion

Automated source extraction, additional content formats, graphical interfaces, media generation and additional destination systems are outside the current scope.

## 12. Limitations and Human Review

AI-generated storyboards may contain factual inaccuracies, unsuitable creative suggestions or unrealistic production timings.

Structural validation does not guarantee factual accuracy, educational quality or production feasibility.

All generated storyboards remain drafts requiring human review.

The efficiency and commercial value of the automated workflow have not yet been established.

## 13. Source Material

Sony Alpha 7R III (ILCE-7RM3) Instruction Manual.

Official document:
https://www.sony.com/electronics/support/res/manuals/4728/f51f7b80de21001b082bce1e3aa94384/47287794M.pdf

The manual is used as reference material for educational test assignments. Sony retains its respective intellectual property rights.

This is an independent educational project and is not affiliated with Sony.

## 14. Planned Day 3 Improvements

- Source quote validation for individual scenes.
- Python preserving the original learning objective.
- Implement the LLM transformation and output validation.
- Complete the end-to-end integration.
- Automatically save API responses as evidence.

## 15. Future Development

Potential extensions include automated source processing, visual storyboards, additional content formats, Figma integration and comparative workflow efficiency studies.

See `FUTURE_DEVELOPMENT.md` for the complete backlog.

## 16. About

Developed by Benji Müller as part of the Ironhack AI Consulting & Integration Bootcamp, December 2026.

The project explores the intersection of artificial intelligence, media production, instructional design and workflow automation.
