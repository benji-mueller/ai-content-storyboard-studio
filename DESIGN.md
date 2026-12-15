
# System Design

**Project:** AI Content & Storyboard Studio
**Version:** 0.2
**Date:** 2026-12-15
**Status:** Day 3 LLM integration and validation documented; end-to-end work remains

## 1. Design Principles

- Keep the application simple and focused.
- Separate deterministic logic from creative AI tasks.
- Validate information at system boundaries.
- Send only necessary information to the LLM.
- Preserve source traceability.
- Prevent invalid and duplicate destination records.
- Maintain human creative control.
- Prioritise learning over development speed.
- Evaluate the value of automation rather than assuming it.

## 2. System Components

| Component | Responsibility |
|---|---|
| Local JSON | Source material and creative brief |
| Python | Workflow control and system integration |
| Pydantic | Strict input and contextual output validation |
| OpenAI API | Configurable structured storyboard transformation |
| Notion API | Delivery of validated storyboards |
| Notion database | Storage and organisation |
| Human reviewer | Factual and creative quality control |

## 3. System Flow

```mermaid
flowchart TD
    A[Sony Camera Manual] --> C[Local JSON File]
    B[Creative Brief] --> C
    C --> D[Input Validation]
    D --> E[Duplicate Check]
    E --> F[Select Required Fields]
    F --> G[OpenAI API]
    G --> H[Structured LLM Response]
    H --> I[Output Validation]
    I --> J[Combine Original Metadata]
    J --> K[Validate Final Output Record]
    K --> L[Notion API]
    L --> M[Notion Storyboard Database]
    M --> N[Human Review]
```

Python controls the complete workflow.

Day 2 implemented local JSON loading, strict input validation and the Notion client. Day 3 implemented the reusable system prompt, structured OpenAI transformation, Pydantic response validation and contextual source-quote validation.

### Day 2 implementation status

`src/input_validation.py` provides source loading and strict Pydantic validation. Required strings cannot be empty, `content_format` must be `video_tutorial`, and `duration_seconds` uses `StrictInt` with a positive-value constraint, so strings are not automatically converted. The current `source_content` is a paraphrased extract from the Sony manual, not necessarily verbatim manual text.

`src/notion_client.py` uses Notion API version `2025-09-03`. The verified Notion properties are:

| Property name | Notion type |
|---|---|
| Title | title |
| Project ID | rich_text |
| Source ID | rich_text |
| Source Title | rich_text |
| Source Reference | rich_text |
| Source Pages | rich_text |
| Target Audience | rich_text |
| Learning Objective | rich_text |
| Content Format | select |
| Language | select |
| Duration (seconds) | number |
| Status | select |
| Created At | date |

The client queries Notion for an existing `project_id` before page creation. Notion is the persistent store for processed project IDs. Duplicate checking works for sequential executions, but concurrent requests could still pass the check before either creates a page. A different project ID may reuse the same `source_id`.

The early duplicate check before the LLM request and complete end-to-end workflow are still remaining tasks.

## 4. Trust Boundaries

A trust boundary is a point where information moves between components or systems with different levels of trust.

Information crossing these boundaries must be checked and controlled.

### Boundary 1 – Source System to Python

Risks:

- Missing required fields.
- Incorrect data types.
- Empty or incomplete source material.
- Duplicate assignments.

Controls:

- JSON parsing.
- Strict Pydantic input validation.
- Required field checks.
- Duplicate detection.

Invalid input must not reach the LLM.

Day 2 evidence shows successful loading of `examples/input_valid.json` and rejection of `examples/input_invalid.json` through strict Pydantic validation.

### Boundary 2 – Python to OpenAI API

Risks:

- Unnecessary information disclosure.
- Exposure of credentials.
- Source material containing misleading instructions.

Controls:

- Send only the fields defined in the LLM Contract.
- Keep identifiers and source references under Python control.
- Never include API credentials in the prompt.
- Treat source material as data, not system instructions.

Day 3 uses `prompts/storyboard_system_prompt.txt`, sends only the contract-approved transformation fields, supports configurable `OPENAI_MODEL`, and provides a credential-free dry-run mode.

### Boundary 3 – OpenAI API to Python

Risks:

- Invalid JSON.
- Missing required fields.
- Unsupported category values.
- Incorrect scene durations.
- Invented factual information.
- Insufficient source information.
- Missing or invalid scene-level source quotes.

Controls:

- Pydantic output validation.
- Allowed category checks.
- Scene numbering checks.
- Duration calculations.
- Insufficient information handling.
- Human factual review.

The v0.2 contract requires Python to verify that every non-null scene source_quote is an exact substring of source_content. The first live response was rejected because scene 4 contained an invalid quote; the diagnostic now displays the rejected value with `repr()`. A second request using the same model, prompt and input passed validation. Quote matching improves traceability but does not guarantee factual accuracy. Python preserves the original input learning objective in the final output record.

Structural validation does not guarantee factual accuracy.

The successful live response is preserved in `evidence/day3_llm_response.json`. Two requests are insufficient to establish a meaningful model failure rate, and human review remains necessary.

### Boundary 4 – Python to Notion API

Risks:

- Invalid destination records.
- Authentication failures.
- API errors and timeouts.
- Duplicate records.
- Unconfirmed delivery.

Controls:

- Validate the final output record.
- Authenticate using environment variables.
- Check destination API responses.
- Prevent duplicate submissions.
- Check uncertain delivery outcomes before retrying.
- Save sanitised success and failure evidence.

Day 2 completed a successful read-only Notion connection test with HTTP status 200 and delivered the manually prepared storyboard fixture. The destination response is preserved in `evidence/day2_notion_response.json` with internal Notion identifiers and the private URL anonymized for public sharing.

## 5. Separation of Responsibilities

| Responsibility | Python | LLM | Human |
|---|---|---|---|
| Input validation | Yes | No | No |
| Identifier management | Yes | No | No |
| Workflow control | Yes | No | No |
| Source interpretation | No | Yes | Review |
| Audience adaptation | No | Yes | Review |
| Creative concepts | No | Yes | Review |
| Narration | No | Yes | Review |
| Duration calculation | Yes | No | No |
| Output validation | Yes | No | No |
| LLM transformation | Yes | Yes | Review |
| API communication | Yes | No | No |
| Error handling | Yes | No | No |
| Factual verification | No | No | Yes |
| Creative quality assessment | No | No | Yes |
| Final approval | No | No | Yes |

The LLM is a creative component within the application, not the controller of the application.

## 6. Failure Flow

```mermaid
flowchart TD
    A[Load JSON Input] --> B{Valid Input?}
    B -->|No| X[Report Error]
    B -->|Yes| C{Duplicate Assignment?}
    C -->|Yes| X
    C -->|No| D[Call OpenAI API]
    D --> E{Valid and Sufficient Response?}
    E -->|No| X
    E -->|Yes| F[Prepare Final Output]
    F --> V{Valid Final Record?}
    V -->|No| X
    V -->|Yes| G[Send to Notion]
    G --> H{Delivery Confirmed?}
    H -->|No| X
    H -->|Yes| I[Save Success Evidence]
    X --> J[Save Failure Evidence and Stop]
    I --> K[Ready for Human Review]
```

Invalid results must never be delivered to Notion.

API failures must be reported clearly. Uncertain delivery outcomes must not trigger blind retries.

## 7. Technical Success Criteria

| ID | Criterion | Target |
|---|---|---|
| S01 | Valid input processing | All valid test inputs pass input validation |
| S02 | Invalid input rejection | All invalid test inputs rejected before LLM call |
| S03 | Structured LLM response | First successful live response preserved in evidence |
| S04 | Output schema compliance | Successful independent validation completed |
| S05 | Scene duration accuracy | Exact match with requested duration |
| S06 | Notion integration | Confirmed successful Day 2 fixture delivery |
| S07 | Source traceability | All delivered records traceable |
| S08 | Duplicate prevention | Sequential duplicate check implemented; concurrency protection not guaranteed |
| S09 | Failure handling | Comprehensive testing remains |
| S10 | Reproducibility | Day 2 and Day 3 commands documented |
| S11 | Scene source traceability | Exact-substring validation implemented; factual support still requires human review |

These are proposed targets. Results must be verified during implementation and testing.

## 8. Required Failure Scenarios

| ID | Scenario | Expected Result |
|---|---|---|
| F01 | Missing required input field | Reject input |
| F02 | Invalid input type | Reject input |
| F03 | Invalid LLM JSON | Reject response |
| F04 | Missing LLM output field | Reject response |
| F05 | Destination API failure | Report failure |
| F06 | Duplicate source assignment | Prevent duplicate record |
| F07 | Missing or invalid scene source quote | Reject response before Notion delivery |

Additional tests should cover insufficient source information, incorrect scene durations, unsupported category values and LLM API failures.

## 9. Content Quality Evaluation

A technically valid storyboard is not necessarily a good storyboard.

Generated storyboards should be evaluated manually using the following criteria:

| Criterion | Evaluation Question |
|---|---|
| Factual accuracy | Does the content accurately reflect the source? |
| Educational quality | Does it achieve the learning objective? |
| Audience suitability | Is the language appropriate for the audience? |
| Visual direction | Are the suggested visuals meaningful? |
| Narrative structure | Do the scenes follow a logical sequence? |
| Production feasibility | Could the video realistically be produced? |
| Duration feasibility | Can the narration and actions fit the allocated time? |

Scoring scale:

- 1: Poor
- 2: Weak
- 3: Acceptable
- 4: Good
- 5: Excellent

Proposed target:

- Average quality score of at least 4 out of 5.
- No identified factual errors in the reviewed test storyboard.

This is an additional project-specific evaluation method, not an official Ironhack grading system.

## 10. Business Value and Efficiency

The project explores whether structured AI integration provides meaningful advantages over traditional content production or direct conversational use of an LLM.

Potential evaluation metrics:

- Total production time.
- Active human attention.
- Initial setup effort.
- Revision effort.
- Factual accuracy.
- Creative quality.
- Consistency.
- Reusability.
- Scalability.
- API and maintenance costs.

No efficiency or commercial value claims should be made without supporting evidence.

A comparative workflow efficiency study is recorded in FUTURE_DEVELOPMENT.md.

## 11. Scope Limits

### In Scope

- One business use case.
- Sony Alpha 7R III documentation as the initial case study.
- Manually prepared local JSON input.
- One defined LLM transformation.
- Educational video storyboards.
- Python and Pydantic.
- OpenAI API.
- Notion API.
- Validation and error handling.
- Source traceability.
- Documentation and evidence.

### Out of Scope

- Automated PDF extraction.
- Website scraping.
- Automated image or video analysis.
- Image, audio and video generation.
- Additional content formats.
- Additional industries.
- Custom graphical interfaces.
- Additional destination systems.
- Figma integration.
- Autonomous agents.
- MCP and RAG.
- Multi-tenant architecture.
- Batch processing.

Future ideas must be documented rather than implemented during the current project.

## Remaining Implementation Tasks

- Complete end-to-end integration.
- Early duplicate detection before the LLM request.
- Display source quotes in Notion.
- Automatic evidence collection.
- Comprehensive failure testing.
- Final presentation.
- Automatic saving of API responses as evidence.

## 12. Design Decisions

| Decision | Reason |
|---|---|
| Local JSON input | Reduce complexity and focus on system contracts |
| Sony camera manual | Familiar, factual and practical source material |
| Python workflow control | Predictable and testable application behaviour |
| Pydantic validation | Enforce structured data requirements |
| One LLM transformation | Keep the AI role clearly defined |
| Notion destination | Provide a structured and editable workspace |
| Draft status | Maintain human review and creative control |
| Separate future development backlog | Prevent unnecessary scope expansion |
| Topic-independent data structure | Explore future reusability |

## 13. Design Status

Version 0.2 documents the approved contract refinements, completed Day 2 system connections, and completed Day 3 prompt, OpenAI, output-validation and contextual-validation work. Early duplicate detection, Notion quote display and complete end-to-end integration remain outstanding.

Architecture, contracts and implementation details may be refined based on testing.

Changes must be documented and remain within the agreed project scope.
