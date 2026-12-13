# NookShift Architecture

## Post-training status update — December 13, 2026

Since this architecture document was first written, the proposed Qwen3 planner has been fine-tuned and evaluated in a separate
HALO competition repository.

### Completed in the HALO experiment

- Fine-tuned Qwen3-4B-Instruct-2507 using HALO supervised
  fine-tuning (SFT) with LoRA.
- Performed training on a Modal H100 for 3 epochs.
- Published the LoRA adapter and NookShift dataset on Hugging Face.
- Smoke-tested inference using vLLM with the published adapter.
- Evaluated 95 held-out examples across seeds 13, 29, and 47.

### Evaluation results

- Base model: 0/95 JSON- and schema-valid outputs.
- Fine-tuned model: 95/95 valid outputs per seed.
- Mean operation F1: 0.8244.
- Mean exact-plan match: 0.3825.

### Application integration status

The fine-tuned Qwen planner has not yet been integrated into the NookShift application backend or Studio workflow.

The existing application continues to use Muse Spark for planning and object labeling, SAM 3.1 for visual grounding, and Muse Image
for image-editing proposals.

The HALO experiment demonstrates the fine-tuned planner separately. It does not establish completed end-to-end visual editing using
the Qwen adapter.

### Related repositories

- Original NookShift application:
  https://github.com/jaya6400/nookshift/tree/post-train-ai-feature
- HALO fine-tuning implementation:
  https://github.com/jaya6400/halo-nookshift/tree/work
- Fine-tuned adapter:
  https://huggingface.co/jaya6400/nookshift-qwen3-4b-lora
- Dataset:
  https://huggingface.co/datasets/jaya6400/nookshift-dataset

### Full Hugging Space Writeup
- https://huggingface.co/spaces/jaya6400/nookshift-halo-2026

The sections below describe the original application architecture and the proposed integration design. PROPOSED items remain future application work unless explicitly marked as completed above.

## 1. Project Overview

NookShift lets users describe room changes, receive a structured edit plan, and view an AI-generated proposal based on room photographs. This document distinguishes the existing application from a proposed post-trained planner using Qwen3-4B-Instruct-2507.

**EXISTING:** The application is built with Next.js 14 App Router and TypeScript. Application routes and UI are under `src/app/`; shared model and application functionality is under `src/lib/`. The system uses Muse Spark for planning and per-view object labeling, SAM 3.1 for image-space visual grounding, and Muse Image for image edits.

**PROPOSED:** Add an optional server-side planner provider that can use a Qwen3-4B-Instruct-2507 model post-trained with LoRA supervised fine-tuning. The planner will replace only the fresh planning call; it will not replace the existing segmentation or image-editing components.

The repository does not contain a structured room inventory, persistent room-object identities, physical room dimensions, or room-coordinate editing model. The initial planner contract therefore remains the existing text-oriented `Plan` contract.

## 2. Current System Architecture

**EXISTING**

- `src/app/page.tsx` implements the landing page; `src/app/studio/page.tsx` implements the workspace.
- `src/app/api/plan/route.ts` implements `POST /api/plan` for planning and image proposal workflows. It supports a batch request with one to three images and a legacy single-image request.
- `src/app/api/help/route.ts` implements `POST /api/help`, which validates a help request and sends it through Resend when configured. It is not part of the AI editing workflow.
- `src/lib/meta.ts` contains the Meta model API client, model calls, current plan and SAM types, plan parsing, SAM result handling, and image-edit prompt construction.
- The Studio compresses uploaded images in the browser and sends the image data, pixel dimensions, and instruction to `/api/plan`.

### Request flows

**EXISTING batch flow:** A fresh batch request calls Muse Spark once with the instruction and the first uploaded image (`images[0]`). That one plan is shared across the requested views. Each view is then independently processed for object labels/SAM grounding, operation filtering, and Muse Image proposal generation.

**EXISTING retry flow:** A retry supplies `existingPlan`; the route reuses it and processes the selected view without requesting a fresh plan.

**EXISTING refinement flow:** A refinement supplies `existingPlan` and modified operations. The route builds the plan from those submitted operations rather than calling the planner. The request uses the selected view's original image for regeneration.

**EXISTING legacy single-image flow:** A regular single-image request calls Spark for a plan, calls SAM for the first operation target (or a default target), and attempts a Muse Image edit. A submitted edit plan bypasses fresh planning. This route has distinct retry and fallback behavior from the batch path; preserve both paths during initial integration.

```mermaid
flowchart TD
    A["User uploads room image and describes changes"]
    B["NookShift Studio"]
    C["Next.js API: /api/plan"]
    D["Muse Spark: plan generation"]
    E["Shared structured Plan"]
    F["Per-view processing"]
    G["Muse Spark: object labels"]
    H["SAM 3.1: bounding boxes and masks"]
    I["Per-view operation filtering"]
    J["Muse Image: image-editing proposal"]
    K["NookShift Studio results"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
    G --> I
    H --> I
    I --> J
    J --> K
```

## 3. Existing AI Components

### Muse Spark

**EXISTING:** `muse-spark-1.3` is called from `src/lib/meta.ts` through the Meta API's OpenAI-compatible chat-completions interface.

- **Planning:** `callSpark` sends the user instruction and, when available, an image. It parses a JSON-like response into the current plan shape. In the batch route, a planning failure falls back to `MOCK_PLAN`; the legacy single-image flow retries the call and has a broader route-level fallback.
- **Per-view object labeling:** `callSparkViewObjects` separately asks Spark to label objects visible in one image. `detectObjectsForImage` uses those labels as fallback object labels while issuing SAM requests. This functionality is distinct from plan generation and must remain in place when introducing a planner provider.

The Spark plan parser verifies that an operations array exists, but it is not a complete deterministic schema, inventory, or feasibility validator. It also normalizes some output and repairs explicit wall-color requests.

### SAM 3.1

**EXISTING:** `sam-3.1` is called with an image and a text target. The integration parses image-space boxes and masks, with structural parsing supported by `@meta-sam/parser`. Box coordinates are represented on a 0–1000 scale in the fallback parsing path; masks contain raster data and image-space bounds. These outputs ground requested labels in particular images. They do not provide physical room dimensions, stable object identities, or normalized furniture placement coordinates.

For batch requests, per-view processing gathers labels and SAM results, filters operations for the view, and reports applied and skipped operations. The single-image path uses a separate, simpler SAM call. Preserve current SAM behavior initially.

### Muse Image

**EXISTING:** `muse-image-1.0` is called through the image-editing endpoint with the original image, source dimensions when available, and a textual prompt generated from the plan. It produces an image proposal rather than applying typed geometric operations deterministically. In the batch path, image-edit errors are handled per view; proposals can be null. For all-recolor plans, the route may composite original pixels outside selected masks using `sharp`.

Preserve current Muse Image prompts, endpoint behavior, masking/compositing, and error handling during the initial planner experiment.

### Current data contract

**EXISTING:** `src/lib/meta.ts` defines the current `Plan` as `goal: string`, `constraints: string[]`, and `operations: Operation[]`. An `Operation` has an action of `keep`, `remove`, `recolor`, `reposition`, or `swap`, a free-text `target`, optional free-text `value`, and an optional `isRefine` flag used internally. No `add` operation is supported. `SamResults` contains labels, boxes, masks, and confidence values, not persistent room-object records.

The planner's initial output contract below intentionally excludes `isRefine`; that flag is request/UI metadata, not model output.

## 4. Proposed Post-Trained Planner

**PROPOSED:** Add Qwen3-4B-Instruct-2507 as an optional text planner, post-trained with LoRA supervised fine-tuning (SFT). It will translate the design instruction and validated textual context into the existing NookShift plan contract.

The planner is a reasoning and structured-output stage only. It will not segment images, edit pixels, or replace Muse Spark's per-view object labeling. Its initial application integration replaces only the fresh `callSpark` planning call. Existing SAM and Muse Image workflows remain unchanged.

No Qwen training, fine-tuning, Modal deployment, or planner provider integration is currently implemented in this repository.

## 5. Planner Input and Output Contract

### Input

**PROPOSED:** The initial Qwen input should contain:

- The user's room-design instruction.
- Image-derived textual context, if available and generated reliably.
- Relevant existing plan context when the calling workflow has one and the provider is deliberately used for a fresh plan based on that context.

Qwen3-4B-Instruct-2507 is treated as a text model. Do not send it an image under the assumption it can interpret that image. The mechanism for producing reliable image-derived text context is an open design decision. Existing Muse Spark labels are per-view labels used to support SAM fallback behavior; they are not a persistent or comprehensive room inventory and do not establish identities across images.

For multi-view requests, preserve current behavior initially: planning uses the first uploaded image as the context source and produces one shared plan for the batch. Whether to create a richer text representation from that image, use the existing labels, or add another image-to-text step requires validation before implementation.

Retries and refinements should continue to reuse existing plans/edited operations and should not invoke fresh planning unless that existing behavior is intentionally revised in a separately reviewed change.

### Output

**PROPOSED initial compatibility contract:**

```ts
type EditPlan = {
  goal: string;
  constraints: string[];
  operations: Array<{
    action: "keep" | "remove" | "recolor" | "reposition" | "swap";
    target: string;
    value?: string;
  }>;
};
```

This is compatible with the existing `Plan` shape after excluding the internal `isRefine` flag from operation output. Targets and values remain text. This contract does not include stable object IDs, physical dimensions, x/y coordinates, room geometry, or an `add` action. It describes instructions for the existing downstream image-edit workflow, not guaranteed geometric execution.

## 6. Planner Provider Abstraction

**PROPOSED:** Keep provider-specific network requests behind a server-side abstraction near the existing model-client/planning code. The provider should return the compatibility contract, not SAM results or generated images.

```ts
type PlannerInput = {
  instruction: string;
  imageContext?: string;
  existingPlan?: EditPlan;
};

type PlannerResult = {
  plan: EditPlan;
  provider: string;
};

interface PlannerProvider {
  generatePlan(input: PlannerInput): Promise<PlannerResult>;
}
```

The exact `PlannerInput` fields depend on the unresolved image-to-text context decision. `existingPlan` should only be included for a workflow that explicitly requests a fresh plan with prior plan context; current retry and refinement paths bypass fresh planning.

Add a server-side `PLANNER_PROVIDER` environment setting to select the planner implementation. **This setting is proposed and is not currently implemented.** Provider configuration and any credentials must remain server-side. Do not route the per-view Spark object-labeling call through this abstraction.

The abstraction should preserve the current route contracts and support both batch and legacy single-image paths. It should not alter operation application, SAM behavior, Muse Image behavior, or retry/refinement semantics. Provider names, timeout values, fallback policy, and whether Spark remains an explicit selectable provider are implementation decisions to settle before integration.

## 7. Validation and Error Handling

**PROPOSED:** Treat model output as untrusted. Validate it before it reaches downstream code:

1. Parse the response as JSON and require an object with `goal`, `constraints`, and `operations` of the expected types.
2. Require each operation action to be one of the five supported actions; require a non-empty `target`; validate optional `value` type.
3. Reject unsupported fields or define explicitly whether they are ignored. Do not silently convert unknown actions to `keep`.
4. Apply documented size/count limits and reject empty or malformed plans. Limits are not defined yet.
5. Do not claim inventory-reference or geometric feasibility checks until a corresponding data model exists.
6. Pass only validated plans to the existing SAM and Muse Image workflow.

Define provider timeout, bounded retry, fallback, and error reporting behavior while preserving the existing batch and legacy behaviors. A fallback plan must be distinguishable from a successful model plan in logs/metrics. Avoid logging credentials or unnecessary full image/user content. Provider latency and outcome metadata may be recorded without exposing secrets.

Schema validity and plan usefulness are separate concerns; successful validation does not establish that a plan is aesthetically useful or faithfully follows the instruction.

## 8. HALO Training Architecture

**PROPOSED:** Use HALO `ft-hf` as the main competition track for post-training, with Qwen3-4B-Instruct-2507 as the initial candidate and LoRA SFT as the initial method. The exact branch, recipe, model revision, tool versions, dataset format, GPU requirements, and competition rules must be verified against current official HALO/competition documentation before execution. These details are not established by this application repository.

Training data should reflect the finalized planner input and output contracts: instruction plus approved text context as input, and a validated `EditPlan` as target. Do not create training examples that depend on room IDs, physical dimensions, coordinates, or unsupported operations unless those capabilities are separately designed and adopted in the application.

Dataset and run requirements:

- Use documented, reproducible generation and record source/provenance, prompts, versions, and generation parameters.
- Separate training, validation, and test data before prompt or model iteration.
- Prevent near-duplicate/template leakage across splits and preserve a held-out test set.
- Include underspecified, conflicting, infeasible, and supported-operation edge cases, with target behavior defined for each.
- Use fresh evaluation examples where possible; do not tune against the held-out test set.
- Record base model revision, dataset version, training configuration, random seeds, environment, adapter/checkpoint identifiers, and evaluation results.
- Keep large datasets and checkpoints outside the application repository unless competition rules require otherwise.
- Do not use private user room data in public datasets or artifacts without appropriate permission and review.

No training or fine-tuning has been performed as part of this proposal or this document revision.

## 9. Evaluation Strategy

**PROPOSED:** Compare all systems on identical held-out examples and the same planner input contract:

1. Base Qwen3-4B-Instruct-2507 with a fixed prompt.
2. Base Qwen with the prompt and deterministic output validator.
3. LoRA fine-tuned Qwen with the same validator.
4. Existing Muse Spark planner as an application baseline where a comparable input can be supplied.

Evaluate at least three seeds where required by competition rules or the chosen experimental design. Confirm whether the competition mandates three seeds before treating that count as a submission requirement.

Report metrics separately:

- JSON parse rate and schema validity.
- Supported-operation compliance.
- Instruction adherence and completeness of requested actions.
- Constraint satisfaction and consistency with supplied textual context.
- Unsupported claims or invented objects/context.
- Human or rubric-based usefulness of the proposed plan.
- Robustness to ambiguity, conflicts, and infeasible requests.
- General-ability checks outside the narrow room-planning task.
- Latency and cost when evaluating a deployed inference path.

Do not let schema-validity scores stand in for planning correctness. Keep prompts, decoding configuration, scoring rubrics, and evaluation examples fixed and documented for comparisons. Preserve failures and raw evaluation outputs according to the applicable privacy rules. Use fresh examples and contamination checks; do not publish private room data.

## 10. Modal Deployment Architecture

**PROPOSED:** Use Modal as the compute environment for training and, if measurements justify it, for serving the resulting planner. Modal is the intended partner track, subject to confirming exact eligibility requirements, available resources, deadlines, and artifact rules from official competition materials.

Before a full training run, verify the HALO `ft-hf` setup and exact compatible environment on Modal. Run a small GPU smoke test, load the selected base model, complete a minimal LoRA step, save/reload an adapter, and run evaluation. Pin and record the code revision, image/environment, dependencies, and configuration. Do not assume a local HALO checkout and a Modal environment are identical.

For serving, measure cold start, inference latency, throughput, reliability, and cost before selecting a deployment. The serving request/response transport, authentication, endpoint shape, scaling policy, and timeout values have not been selected. Do not add a URL or endpoint contract to the application design until it is verified and approved. Any Modal credentials must be stored server-side and must never be exposed to browser code.

## 11. Integration with NookShift

**PROPOSED initial integration boundary:** Replace only the fresh plan-generation call currently made through `callSpark` in `src/app/api/plan/route.ts` with a server-selected planner provider. Validate the returned `EditPlan`, then adapt it to the existing `Plan` type if needed and continue through the existing route flow.

Preserve all of the following initially:

- Muse Spark per-view object labeling in `detectObjectsForImage`.
- SAM requests, parsing, per-view filtering, and mask handling.
- Muse Image prompt construction and image-edit requests.
- Batch behavior: one plan from the first uploaded image, then processing against each view.
- Retry behavior: reuse `existingPlan` without fresh planning.
- Refinement behavior: use submitted/edited operations without fresh planning.
- The legacy single-image workflow and its response shape/fallback behavior.

Provider selection must be server-side. End-to-end tests should exercise both route forms and confirm that the planner output remains compatible with current Studio state, operation editing, and saved plans.

## 12. Risks and Open Design Decisions

1. **Image-to-text context:** Qwen is treated as a text model. Decide whether and how to produce reliable textual context from the first image. Existing Spark labels are per-view fallback labels, not a persistent room inventory; their suitability and reliability for planner input require validation.
2. **Planner context contract:** Decide which fields, if any, besides instruction and image-derived text are needed. Do not imply physical dimensions, stable IDs, or room geometry exist.
3. **Multi-view semantics:** The current batch plan comes from the first image and is reused. Preserve this initially; any merged or per-view planning behavior is a separate design change.
4. **Provider failure policy:** Specify timeouts, retry limits, fallback behavior, and metrics without unintentionally changing batch and legacy behavior.
5. **Compatibility and saved data:** Existing plans are persisted in local storage. If the schema changes later, define migration or backward-compatibility behavior before rollout.
6. **Action semantics:** `reposition` and `swap` are text instructions to Muse Image, not deterministic scene transforms. Set evaluation expectations accordingly.
7. **HALO and competition requirements:** Verify the required `ft-hf` branch/recipe, model support, Modal partner-track eligibility, GPU limits, deadlines, and artifact rules using official current documentation.
8. **Operational targets:** Set acceptable latency, cost, availability, and privacy requirements before production serving.
9. **Environment configuration:** `PLANNER_PROVIDER` is proposed only. Existing `.env.example` lists some model IDs, but Spark and Image model constants are hard-coded in `src/lib/meta.ts`; configuration behavior should be checked when integration is implemented.

## 13. Implementation Roadmap

**PROPOSED phases:**

1. **Architecture and contract finalization.** Confirm the compatible `EditPlan`, route boundaries, fallback behavior, and official competition requirements.
2. **HALO environment and Modal GPU smoke test.** Verify the `ft-hf` setup and Modal eligibility, then test model loading, a minimal LoRA step, and checkpoint reload.
3. **Planner input/context design.** Determine and validate how textual image context is produced for a text-only Qwen planner. Preserve first-image planning for batches.
4. **Dataset generation and baseline evaluation.** Build leakage-resistant splits and deterministic evaluation; establish base/prompted and existing Spark baselines.
5. **Qwen LoRA fine-tuning.** Begin only after planner input/output contracts and the evaluation pipeline are established and tested.
6. **Model evaluation and iteration.** Compare against baselines on held-out and fresh examples; inspect planning quality separately from schema validity.
7. **Server-side provider integration.** Add provider selection and output validation at the fresh planning call only; preserve existing route behavior.
8. **NookShift end-to-end testing.** Verify batch, legacy single-image, retries, refinements, manual edits, failures, and existing SAM/Muse Image behavior.
9. **Deployment, documentation and competition submission.** Deploy only after correctness, latency, cost, privacy, and competition requirements are satisfied; document reproducibility and artifacts.

Do not start full training until the planner input/output contract and evaluation pipeline are established. A GPU smoke test is an environment check, not a full training run.

## 14. Future Enhancements

**FUTURE, out of scope for initial integration:**

- A structured room inventory with explicit provenance and confidence.
- Persistent object identity across views.
- Physical room measurements or geometric placement coordinates.
- Deterministic scene editing or mask-conditioned placement beyond current Muse Image prompting.
- New operation types such as adding furniture.
- Multi-view context fusion or independent plans per view.

Each future capability requires its own data contract, supported application behavior, validation, and evaluation. Do not train the initial planner against these capabilities before they exist and are explicitly adopted.
