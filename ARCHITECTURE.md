# NookShift Architecture

**Status:** Proposed architecture and implementation plan\
**Project:** NookShift\
**Purpose:** Add a post-trained room-design planner while preserving the
existing image-generation and segmentation workflow.

> **Important:** This document distinguishes the intended design from
> verified implementation. The repository has not been inspected as part
> of creating this document. Treat descriptions of the current
> application as provisional until checked against the codebase.

------------------------------------------------------------------------

## 1. Goals

NookShift helps users plan room changes and visualize them. The proposed
work adds a dedicated planner model that converts a user's room context
and design instruction into a structured, validated edit plan.

The planner should:

-   Interpret room inventory and a natural-language design instruction.
-   Produce a predictable JSON edit plan that downstream application
    code can validate and use.
-   Respect the available room items, dimensions, constraints, and
    supported edit operations.
-   Improve measurable planning quality over the base model and a
    prompt-only baseline.
-   Integrate without replacing the existing segmentation or
    image-generation components.

### Non-goals

-   Replacing SAM with the planner.
-   Replacing Muse Image with the planner.
-   Training or fine-tuning the image-generation model.
-   Making the planner responsible for rendering or image manipulation.
-   Treating syntactically valid JSON as proof that a plan is useful or
    feasible.

------------------------------------------------------------------------

## 2. High-level architecture

The intended request flow is:

``` text
User
  |
  v
NookShift web application
  |
  v
Planner provider interface
  |
  +--> Existing planner/provider (fallback or comparison)
  |
  +--> Fine-tuned Qwen planner hosted on Modal
          |
          v
      Structured edit-plan JSON
  |
  v
Server-side plan validation
  |
  v
Accepted plan
  |
  +--> Existing SAM workflow (unchanged)
  |
  +--> Existing Muse Image workflow (unchanged)
  |
  v
Room visualization / before-and-after experience
```

The planner is a separate reasoning and structured-output stage. It does
not directly generate or edit pixels.

------------------------------------------------------------------------

## 3. Current system versus proposed system

### Existing application

The project is an existing NookShift application with a web interface
and AI-assisted room visualization. Based on the project context
available when this document was drafted, the application uses:

-   Next.js and TypeScript.
-   An existing Muse-based planning or reasoning integration.
-   SAM for segmentation.
-   Muse Image for image generation or visualization.

**Verification required:** Confirm the exact current routes, API
handlers, model names, provider calls, data types, and SAM/Muse Image
versions in the repository before implementation. Do not assume the list
above fully describes the current code.

### Proposed addition

Add a planner provider abstraction and a fine-tuned planner model:

-   Candidate base model: `Qwen3-4B-Instruct-2507`.
-   Fine-tuning approach: LoRA supervised fine-tuning (SFT).
-   Training and evaluation compute: Modal, subject to competition-track
    eligibility and available GPU limits.
-   Serving: a Modal-hosted inference endpoint, if latency, cost, and
    deployment tests support it.
-   Application selection: a server-side `PLANNER_PROVIDER`
    configuration switch.

The new planner should initially be optional and isolated behind the
provider interface.

------------------------------------------------------------------------

## 4. Planner contract

### Inputs

The planner receives a normalized request containing:

1.  **Room context**
    -   Room type and relevant dimensions, when known.
    -   Existing furniture and objects.
    -   Object identifiers and available attributes.
    -   Spatial or functional constraints.
2.  **User instruction**
    -   The requested design change in natural language.
3.  **Supported operations**
    -   The finite set of edit actions the application can actually
        execute.
4.  **Output constraints**
    -   The expected schema and any limits on the number or type of
        actions.

The input should include only information needed for planning. Avoid
sending secrets, unnecessary personal information, or raw image data
unless the implementation has a clear requirement for it.

### Output

The planner returns a structured edit-plan object. The exact schema must
be finalized against the application's real editing capabilities before
training data is generated.

Illustrative shape only:

``` json
{
  "version": "1",
  "summary": "Create a calmer reading corner.",
  "actions": [
    {
      "action": "move",
      "target_id": "chair-01",
      "parameters": {
        "position": {
          "x": 0.65,
          "y": 0.4
        }
      },
      "reason": "Move the chair closer to the available light."
    }
  ]
}
```

This example is not a finalized API contract. Field names, coordinate
systems, units, action names, and allowed parameter ranges must match
the real NookShift implementation. Do not train against this
illustrative schema until it has been reviewed and adopted.

### Output principles

-   Use stable object IDs rather than relying only on free-text object
    names.
-   Define coordinate systems and units explicitly.
-   Restrict actions to operations supported by the application.
-   Represent uncertainty or missing information explicitly where
    appropriate.
-   Do not invent unavailable furniture or room measurements.
-   Keep explanatory text separate from machine-readable action
    parameters.

------------------------------------------------------------------------

## 5. Validation layer

Model output is untrusted input. The application must validate it before
any downstream action.

Validation should be deterministic wherever possible:

1.  **Parsing:** The response is valid JSON and has the expected
    top-level shape.
2.  **Schema:** Required fields, types, enums, and version are correct.
3.  **Inventory:** Every referenced object ID exists in the supplied
    room inventory.
4.  **Operation support:** Every action is supported by the application.
5.  **Parameter bounds:** Coordinates, dimensions, and other values are
    within documented limits.
6.  **Feasibility:** Actions do not violate known room or object
    constraints.
7.  **Safety and integrity:** Reject malformed, contradictory, or
    unsupported operations.
8.  **Execution readiness:** Only validated plans are passed to
    downstream application workflows.

Validation failures should return a controlled error or trigger a
bounded retry/fallback. Never silently execute a partially invalid plan.

The validator is not a substitute for evaluating whether a plan is
aesthetically useful. That requires separate evaluation.

------------------------------------------------------------------------

## 6. Planner provider abstraction

Keep model-specific request code out of UI components and business
logic.

Proposed conceptual interface:

``` ts
type PlannerInput = {
  instruction: string;
  room: RoomContext;
};

type PlannerResult = {
  plan: EditPlan;
  provider: string;
};

interface PlannerProvider {
  generatePlan(input: PlannerInput): Promise<PlannerResult>;
}
```

These types are illustrative. Reuse and adapt existing project types
rather than creating duplicate or conflicting contracts.

### Provider selection

Use a server-side environment setting:

``` text
PLANNER_PROVIDER=...
```

Possible providers:

-   Existing provider: retained for compatibility and fallback.
-   Fine-tuned Qwen provider: calls the Modal-hosted inference service.

Requirements:

-   Provider selection must happen on the server.
-   Modal credentials and API secrets must never be exposed to browser
    code.
-   Validate the returned plan regardless of provider.
-   Log provider and latency metadata without logging secrets or
    unnecessary user content.
-   Define timeout, error, and fallback behavior explicitly.
-   Keep fallback behavior out of benchmark measurements unless the
    benchmark specifically measures the complete fallback system.

------------------------------------------------------------------------

## 7. Model training pipeline

### Candidate model

`Qwen3-4B-Instruct-2507`

### Fine-tuning method

LoRA supervised fine-tuning. Use a supported Halo recipe and pin the
exact model revision, training configuration, dependencies, and
container image used for each run.

### Dataset design

Training examples should represent the real planner task:

-   Room inventory and relevant constraints.
-   A user design instruction.
-   A target edit plan conforming to the agreed schema.

Dataset requirements:

-   Use deterministic, documented generation where synthetic data is
    used.
-   Include realistic edge cases and infeasible or underspecified
    requests.
-   Include examples that require preserving existing objects or
    respecting constraints.
-   Keep training, validation, and test splits separate.
-   Prevent near-duplicate examples and generated templates from leaking
    across splits.
-   Record dataset version, generation parameters, and provenance.
-   Review licensing and rights for all source material.

Do not include private user room data in public training artifacts
without appropriate permission and review.

### Training artifacts

Keep checkpoints, datasets, and other large artifacts out of the Git
repository unless the competition explicitly requires otherwise. Publish
only the permitted public artifacts to the designated model/dataset
hosting service.

Record:

-   Base model and revision.
-   Dataset version.
-   Training code/configuration.
-   Random seed(s).
-   GPU type and runtime environment.
-   Checkpoint identifier.
-   Evaluation results.

------------------------------------------------------------------------

## 8. Evaluation strategy

The objective is better room-edit planning, not merely better JSON
formatting.

Compare at least these systems on the same held-out examples:

1.  Base Qwen model with a fixed prompt.
2.  Base Qwen model with prompt plus deterministic validator.
3.  Fine-tuned Qwen model with the same validator.

Where relevant, compare the existing NookShift planner as an additional
baseline.

### Evaluation dimensions

-   JSON parse and schema validity.
-   Inventory reference correctness.
-   Supported-operation compliance.
-   Constraint satisfaction and feasibility.
-   Instruction adherence.
-   Completeness and usefulness of the proposed edits.
-   Robustness to ambiguous, conflicting, or impossible instructions.
-   General instruction-following ability outside the narrow training
    task.

Report each metric separately. A high schema-validity score must not
hide poor planning quality.

### Evaluation hygiene

-   Keep the test set out of training and prompt iteration.
-   Use a hard holdout set and fresh examples where possible.
-   Fix prompts and decoding settings for comparisons.
-   Use multiple seeds for training/evaluation where required by the
    competition.
-   Preserve raw evaluation outputs and scoring scripts.
-   Document failures, not only aggregate scores.

A high base-model score is a reason to inspect task difficulty and
baseline strength. Any numerical go/no-go threshold is an internal
project decision, not a competition rule unless the official rules
explicitly say so.

------------------------------------------------------------------------

## 9. Modal and deployment

Modal is the planned cloud compute and, subject to validation,
model-serving platform.

Before a full training run:

1.  Complete the competition setup and verify the correct branch and
    base commit.
2.  Confirm account credits, GPU availability, limits, and the exact
    Modal partner-track eligibility requirements.
3.  Pin a supported Halo image and version.
4.  Run a small GPU smoke test.
5.  Load the selected Qwen model.
6.  Run a minimal LoRA training step.
7.  Save and reload a checkpoint.
8.  Run the evaluation script against the checkpoint.

Do not assume that a local Halo checkout and a pinned Modal image
contain identical code. Verify the exact image, version, and
configuration used by each run.

For serving, measure cold-start time, inference latency, throughput, and
cost before choosing the production configuration.

------------------------------------------------------------------------

## 10. Integration sequence

Integrate only after the model has demonstrated a measurable improvement
on the held-out evaluation.

Suggested order:

1.  Finalize the edit-plan schema using actual NookShift capabilities.
2.  Implement and test the deterministic validator.
3.  Establish base and prompt-only baselines.
4.  Build the dataset and evaluation harness.
5.  Train and evaluate the LoRA adapter.
6.  Package and test inference behind the provider interface.
7.  Add the server-side `PLANNER_PROVIDER` switch.
8.  Test end-to-end behavior with the existing SAM and Muse Image
    workflow.
9.  Keep the existing provider available as a controlled fallback.
10. Deploy only after correctness, latency, cost, and failure behavior
    are acceptable.

SAM and Muse Image should remain unchanged during the planner experiment
unless a separate, explicitly approved change is needed.

------------------------------------------------------------------------

## 11. Security, privacy, and reliability

-   Keep API keys and Modal credentials in server-side secret storage.
-   Never commit secrets, tokens, private keys, or local environment
    files.
-   Scan Git history before public submission.
-   Validate all model output before use.
-   Apply request timeouts and bounded retries.
-   Handle provider unavailability gracefully.
-   Avoid logging full prompts or room data unless necessary and
    appropriately protected.
-   Do not publish private user inputs in datasets, logs, model cards,
    or competition artifacts.
-   Pin dependencies, model revisions, container images, and evaluation
    configurations.

------------------------------------------------------------------------

## 12. Repository organization (proposed)

The final layout must follow the existing repository conventions. Do not
create duplicate app, API, or shared packages just to match this
example.

A possible organization is:

``` text
nookshift/
├── ARCHITECTURE.md
├── app/                       # Existing Next.js routes and UI
├── components/                # Existing UI components
├── lib/
│   └── planner/               # Provider interface, schemas, validation
├── scripts/
│   └── evaluation/            # Reproducible evaluation entry points
├── training/                  # Training configs and data-generation code
└── ...
```

Keep training code modular and separate from the web application's
runtime. Large datasets and checkpoints should be stored outside Git.

------------------------------------------------------------------------

## 13. Milestones and decision gates

  -----------------------------------------------------------------------
  Phase                   Deliverable             Gate
  ----------------------- ----------------------- -----------------------
  1\. Repository review   Verified current        Existing routes, types,
                          architecture and        and provider calls are
                          finalized plan schema   understood

  2\. Baselines           Dataset split,          Base and prompt-only
                          validator, reproducible scores are recorded
                          evaluation              

  3\. Compute smoke test  Modal GPU job, model    End-to-end training
                          load, minimal LoRA run, path works
                          checkpoint reload       

  4\. Fine-tuning         Versioned LoRA adapter  Tuned model improves
                          and training record     meaningful task metrics

  5\. Integration         Provider switch and     Existing workflow
                          validated inference     remains functional
                          path                    

  6\. Release/submission  Reproducible artifacts, Competition
                          documentation, security requirements and
                          review                  deadlines are verified
  -----------------------------------------------------------------------

If the task is already solved well by the base model and validator,
first improve the task definition and hard evaluation set. Do not
fine-tune merely to produce a checkpoint.

------------------------------------------------------------------------

## 14. Open questions to resolve before implementation

-   What are the exact current planner routes, API handlers, and
    provider contracts?
-   Does the current `muse-spark-1.3` integration produce a plan, call
    tools, or perform another role?
-   What exact operations can the existing room-editing workflow
    execute?
-   What coordinate system and units do room objects use?
-   Which fields are required in the final `EditPlan` schema?
-   What are the exact Modal partner-track GPU and execution
    requirements?
-   Which Halo competition branch, image tag, and training recipe are
    required for the selected track?
-   What are the authoritative submission deadline and artifact
    requirements?
-   What are the expected inference latency and cost budgets?

Resolve these questions by inspecting the repository and the current
official competition documentation. Do not treat assumptions in this
document as confirmed facts.

------------------------------------------------------------------------

## 15. Decision summary

The proposed direction is to add a narrowly scoped, post-trained Qwen
planner that produces validated edit-plan JSON. The planner is an
additional provider in NookShift, not a replacement for SAM or Muse
Image.

The project should prioritize:

1.  A precise schema grounded in real application capabilities.
2.  A deterministic validator.
3.  A strong, contamination-resistant evaluation harness.
4.  A reproducible Modal training pipeline.
5.  Evidence that fine-tuning improves meaningful planning quality.
6.  A small, reversible integration behind `PLANNER_PROVIDER`.

**Implementation status:** Not specified by this architecture document.
Repository inspection and explicit implementation approval are required
before making code changes.
