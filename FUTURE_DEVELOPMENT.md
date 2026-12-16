
# Future Development

**Project:** AI Content & Storyboard Studio
**Version:** 0.2
**Created:** 2026-12-14

## 1. Purpose

This document collects potential extensions, experimental ideas and strategic questions beyond the scope of the initial Ironhack project.

The current priority is to build a simple, reliable system integration and understand its individual components.

Future development should be guided by practical value, user needs and experimental results rather than technical possibilities alone.

All ideas below are exploratory and are not commitments to implementation.

## 2. Feature Backlog

| ID | Feature | Description |
|---|---|---|
| F01 | Automated PDF extraction | Extract relevant source material directly from technical documents and manuals. |
| F02 | Multiple source documents | Combine information from several documents into one assignment. |
| F03 | Creative brief interface | Provide a user-friendly form instead of manually editing JSON files. |
| F04 | Additional content formats | Support e-learning modules, product explainers, presentations and social media content. |
| F05 | Visual storyboard preview | Present storyboard scenes in a visual, production-oriented layout. |
| F06 | Figma integration | Transfer storyboard content into editable visual design environments. |
| F07 | HTML and PDF export | Export storyboards as shareable production documents. |
| F08 | AI image generation | Generate visual references, storyboard frames and concept images. |
| F09 | AI video and audio generation | Generate draft video sequences, voiceovers and animations. |
| F10 | Human review interface | Allow users to edit, approve and regenerate individual scenes. |
| F11 | Multilingual content production | Generate and adapt content for different languages and markets. |
| F12 | Additional industries | Extend the application to film, e-commerce, finance, education and other domains. |
| F13 | Reusable brand profiles | Store brand guidelines, tone of voice and visual preferences. |
| F14 | E-learning integration | Deliver educational content to platforms such as Moodle. |
| F15 | Comparative efficiency study | Compare traditional production, direct LLM use and structured AI automation. |
| F16 | Universal input processing | Support websites, articles, PDFs, images, presentations, audio and video. |
| F17 | Reusable system contracts | Develop flexible, topic-independent data structures. |
| F18 | Industry-specific rules | Configure domain-specific factual, safety and quality requirements. |
| F19 | Batch processing | Process multiple content assignments within one controlled workflow. |
| F20 | AI-assisted learning objective development | Explore how AI could help develop or refine learning objectives while keeping Python responsible for the final accepted value. |
| F21 | Scene-level source references | Support richer references for individual scenes, including document pages, passages and direct PDF links. |
| F22 | Educational feasibility assessment | Assess whether a storyboard is educationally feasible based on learning objectives, audience and duration. |
| F23 | Configurable responsibility allocation | Configure how responsibilities are divided between Python and AI for different use cases and industries. |
| F24 | Comparative LLM Performance and Cost-Efficiency Study | Compare different models using identical inputs and prompts, evaluating token consumption, cost per usable storyboard, processing time, factual accuracy, educational quality, creative quality, contract compliance and failure rates. Include the potential additional costs of failed requests and retries. |
| F25 | Comparative AI-Assisted Software Development Productivity Study | Compare single-prompt application generation, autonomous coding-agent development, incremental human-supervised development and hybrid risk-based supervision. Evaluate total development time, active human working time and cognitive effort, AI token consumption and costs, debugging and rework, requirements compliance, reliability, security, maintainability, human understanding and long-term extensibility. |
| F26 | Model-Specific Generative Media Prompt Export | Explore an additional transformation layer that converts validated storyboard scenes into prompts suitable for different generative media platforms. Distinguish prompt generation from actual image or video generation and consider platform-specific adaptation, consistency, factual accuracy, human approval, production time, costs and quality comparisons. Related to F08 and F09. |
| F27 | Automated narration feasibility assessment | Estimate narration feasibility using deterministic word counts, speaking speed, pauses, demonstration time, language differences and configurable warning thresholds. Estimates must not be treated as definitive production judgements. |
| F28 | Hierarchical scene and shot architecture | Extend scenes to contain multiple shots with individual durations, visual directions and shot-level production or generative-media prompts. Related to F26. |
| F29 | Role-specific storyboard interfaces | Present the same structured storyboard differently for instructional designers, content producers, camera operators, narrators, editors and technical administrators. The existing Production and Technical Notion views are a simple first example. |
| F30 | Automated destination schema compatibility checks | Broader schema evolution and reconciliation beyond the implemented standalone read-only preflight. V1 now verifies the 13 expected Notion properties and required select options on demand; future work could address versioning, migration guidance and additional destination schemas. |
| F31 | Automated documentation consistency checks | Check observation and backlog identifier continuity, repository-map accuracy, required cross-references and documented implementation status automatically. |
| F32 | Automated secret scanning and Git security hooks | Evaluate the coverage and maintenance of the implemented local Gitleaks pre-commit hook, GitHub Push Protection and configured GitHub Actions checks, while preserving the distinction between automated detection and complete security assurance. Remote CI execution and broader evaluation remain future work. |

Token consumption has been recorded for the successful `PROJECT-003` run. Monetary costs and comparative model efficiency remain unmeasured.

## 3. Potential Professional Applications

### Media and Film Production

- Educational camera tutorials.
- Explainer video development.
- Documentary research preparation.
- Script breakdown.
- Pre-production planning.
- Visual storytelling.

### E-Learning and Instructional Design

- Transform specialist information into learning content.
- Adapt explanations to different audiences.
- Develop educational video scripts.
- Structure learning modules.
- Create visual learning concepts.
- Support subject matter experts.

### E-Commerce and Product Communication

- Product demonstration videos.
- Assembly tutorials.
- Product feature explanations.
- Customer onboarding content.
- Product training materials.
- Consistent multilingual content.

### Finance and Trading Education

- Explain technical concepts.
- Develop educational trading tutorials.
- Visualise risk management principles.
- Transform specialist terminology into accessible explanations.

### Corporate Communication and Training

- Employee onboarding.
- Software tutorials.
- Internal process documentation.
- Compliance training.
- Technical product training.

## 4. Strategic Questions

### Is a dedicated application necessary?

Could a well-designed prompt in a conversational AI interface achieve comparable results with less preparation and maintenance?

Under what circumstances does a structured integration provide meaningful additional value?

### Where does automation create value?

Which parts of content production are repetitive and suitable for automation?

Which parts benefit most from human experience, creativity and judgement?

Does automation reduce active human attention, or simply shift attention towards preparation, validation and troubleshooting?

### How reusable are system contracts?

Can one core data structure support different industries, subjects and content formats?

Which requirements should remain universal?

Which requirements need to be adapted for individual domains?

How much effort is required to maintain these adaptations?

### What is the ideal input experience?

Should users manually prepare source material?

Should the application automatically extract relevant information?

How should different input formats be normalised without losing important context?

### What is the ideal destination?

Is Notion sufficient for professional content production?

Would Figma provide a better visual environment?

Would a dedicated storyboard editor offer meaningful advantages?

### How much creative control should remain with the user?

Should AI generate complete storyboards or individual suggestions?

Should users be able to regenerate individual scenes?

How can the application support rather than replace creative decision-making?

## 5. Comparative Workflow Efficiency Study

A future experiment should compare three approaches to the same content production assignment.

### Approach A – Traditional Production

A human reads the source material, develops a concept and manually creates a storyboard.

### Approach B – Direct LLM Interaction

A human provides source material and instructions directly to an AI assistant and develops the storyboard through conversation.

### Approach C – Structured AI Integration

Source material and a creative brief are processed through the application using defined contracts, validation and automated delivery.

### Evaluation Metrics

| Metric | What to Measure |
|---|---|
| Initial setup effort | Time required before productive use |
| Total completion time | Time from assignment to usable storyboard |
| Active human attention | Time requiring direct human involvement |
| Revision effort | Time required to improve the result |
| Factual accuracy | Identified factual errors |
| Educational quality | Achievement of learning objectives |
| Creative quality | Quality and originality of concepts |
| Production feasibility | Practical usability of the storyboard |
| Consistency | Variation between comparable assignments |
| Flexibility | Ability to adapt to different requirements |
| Reusability | Effort required for subsequent assignments |
| Maintenance | Ongoing technical effort |
| Cost | API, software and human resource costs |

### Experimental Considerations

- Use equivalent source material and creative briefs.
- Define what constitutes a usable result before testing.
- Record preparation, generation and revision time separately.
- Distinguish initial development effort from recurring usage effort.
- Consider the experience and skill level of the human participants.
- Evaluate several assignments rather than relying on one example.
- Acknowledge the subjective nature of creative quality assessment.

The experiment should not assume that automation is the most efficient approach.

No efficiency claims have been established at this stage.

## 6. Potential Long-Term Architecture

```mermaid
flowchart TD
    A[Documents] --> F[Source Processing]
    B[Websites] --> F
    C[Images] --> F
    D[Audio and Video] --> F
    E[Manual Input] --> F
    F --> G[Normalised Source Material]
    H[Creative Brief Interface] --> I[Core Storyboard Engine]
    G --> I
    I --> J[Validation and Quality Control]
    J --> K[Human Review and Editing]
    K --> L[Notion]
    K --> M[Figma]
    K --> N[HTML and PDF]
    K --> O[E-Learning Platforms]
    K --> P[Media Production]
```

This diagram represents a possible future direction, not the current project architecture.

The initial Week 3 project focuses exclusively on the core storyboard transformation and reliable system integration.

## 7. Development Principles

- Start with a clearly defined problem.
- Validate practical value before adding complexity.
- Prefer reusable components where appropriate.
- Maintain factual accuracy and source traceability.
- Preserve human creative control.
- Consider time, attention and maintenance costs.
- Distinguish technical feasibility from business value.
- Test assumptions through practical experiments.
- Avoid automation for its own sake.

## 8. Backlog Management

New ideas should be added to this document during development.

Features should only move into active development after considering:

- User needs.
- Expected practical value.
- Technical complexity.
- Development and maintenance effort.
- Dependencies.
- Risks.
- Available evidence.

Necessary refinements to the current system contracts are permitted within the agreed Week 3 scope.

New features and additional integrations remain outside the current scope unless explicitly approved.
