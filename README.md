
# AI Content & Storyboard Studio

AI-powered transformation of technical and educational information into structured, audience-specific storyboards for media production.

**Version:** 0.1
**Status:** In development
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

Validated storyboards are automatically delivered to a Notion database for human review and further development.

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
    B --> C[Python Input Validation]
    C --> D[OpenAI API]
    D --> E[Structured Storyboard]
    E --> F[Python Output Validation]
    F --> G[Notion API]
    G --> H[Notion Storyboard Database]
    H --> I[Human Review]
```

Python controls the workflow. The LLM performs one defined creative transformation.

For detailed architecture, trust boundaries and validation rules, see `DESIGN.md` and `contracts.md`.

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic and integration |
| JSON | Structured data exchange |
| Pydantic | Input and output validation |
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

The repository structure is planned and will be completed during implementation.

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

## 9. Installation and Setup

Implementation is currently in progress.

Planned setup:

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

## 10. Running the Application

Planned execution command:

```bash
python -m src.integration examples/input_valid.json
```

Planned test command:

```bash
python -m pytest tests/
```

These commands will be verified and updated during development.

## 11. Project Scope

Version 1 focuses on a single reliable integration:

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

## 14. Future Development

Potential extensions include automated source processing, visual storyboards, additional content formats, Figma integration and comparative workflow efficiency studies.

See `FUTURE_DEVELOPMENT.md` for the complete backlog.

## 15. About

Developed by Benji Müller as part of the Ironhack AI Consulting & Integration Bootcamp, December 2026.

The project explores the intersection of artificial intelligence, media production, instructional design and workflow automation.
