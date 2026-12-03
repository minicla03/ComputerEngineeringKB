# Thesis Research Log

**Project:** Surgical Scene Segmentation  
**Period:** November 2026  
**Purpose:** Technical and scientific log of experiments, decisions, problems, solutions, and methodological choices.

---

# 04/11/2026 — Experimental Protocol Definition

## Objective

Define a consistent experimental protocol for comparing architectures belonging to different model families.

## Activities

- Defined the benchmark around three architectural families:
  - CNNs
  - Transformers
  - State Space Models (SSMs)
- Established a literature-driven experimental methodology.
- Analysed the problem of dataset split selection.

## Decisions

The following hierarchy was established for dataset splits:

1. Use the **official dataset split**, whenever available.
2. If no official split is available, use a split/protocol established in the literature.
3. Only when neither is available, define a common and reproducible split.

Stratification should be used when appropriate to preserve class distributions across splits.

## Rationale

The goal is to avoid arbitrary choices in dataset splitting and ensure a fair and reproducible comparison between models.

## Status

**Completed**

---

# 05/11/2026 — CholecSeg8k Stratified Split

## Objective

Define a reproducible train/validation split for CholecSeg8k.

## Activities

- Analysed the structure of CholecSeg8k.
- Evaluated frame-level versus video-level splitting.
- Investigated class imbalance.
- Evaluated the use of `iterative-stratification` / `iterstrat`.

## Decision

Use a **video/group-level split** instead of a frame-level split.

The split should also be stratified in order to preserve the class distribution as much as possible.

## Rationale

Frames originating from the same video are highly correlated.

A frame-level random split could therefore place very similar frames from the same surgical video in both training and validation, resulting in data leakage and an overly optimistic evaluation.

A video-level split provides a more realistic measure of generalisation to unseen surgical videos.

## Problems

Some classes are extremely rare, particularly **Hepatic Vein**.

This makes standard stratification difficult because the number of groups containing rare classes may be very small.

## Important Observation

A target ratio such as `70/30` does not guarantee that every class will be represented in both splits.

The percentage refers to the desired proportion of groups/examples, while class coverage depends on the actual distribution of classes across videos.

## Status

**In progress**

---

# 06/11/2026 — Project Code Review

## Objective

Verify the correctness of the experimental infrastructure before running large-scale experiments.

## Activities

Reviewed:

- dataset loading;
- dataset splits;
- preprocessing;
- augmentations;
- model integration;
- Trainer;
- Tester;
- metrics;
- Hydra configuration;
- checkpoint handling;
- W&B logging;
- compatibility between components.

## Problems Identified

Several potential issues were identified:

- possible mismatch in the number of DSAD classes;
- CholecSeg8k currently has no test split;
- possible loss of augmentations inside `TransformFactory`;
- possible Mask2Former output/Trainer incompatibility;
- different models may return incompatible output structures;
- shape consistency needs to be checked throughout the pipeline;
- checkpoint and resume behaviour requires verification;
- dataset/model configuration should be checked before training.

## Decision

Introduce a common model output contract.

The expected output should be conceptually represented as:

- `logits`: `[B, C, H, W]`
- `loss`: scalar

Model-specific output conversion should be handled by the model wrapper/adapter rather than by the generic Trainer.

## Rationale

Different architectures can expose different output structures.

The Trainer should remain architecture-agnostic and operate on a standardised representation.

## Status

**In progress**

---

# 06/11/2026 — Mask2Former Integration

## Objective

Integrate Mask2Former into the common segmentation benchmark.

## Activities

- Analysed the Mask2Former wrapper.
- Investigated its output structure.
- Analysed compatibility with semantic segmentation metrics.
- Investigated compatibility with Dice loss.

## Problem

Mask2Former produces predictions through a query/mask-based representation rather than directly returning a conventional semantic segmentation tensor.

This creates compatibility issues with the existing loss and metric pipeline.

## Decision

Use a model-specific adapter/wrapper to convert Mask2Former outputs into the common segmentation representation.

The generic Trainer should not contain Mask2Former-specific logic.

## Important Constraint

Existing working Mask2Former code should not be broken while modifying the integration.

## Status

**In progress**

---

# 06/11/2026 — U-Mamba Environment

## Objective

Prepare the environment required to integrate U-Mamba.

## Configuration

- Python: `3.10`
- PyTorch: `2.0.1`
- CUDA: `11.8`

## Activities

- Checked PyTorch/CUDA compatibility.
- Prepared a dedicated environment.
- Investigated required dependencies.

## Decision

Keep an environment compatible with the original U-Mamba requirements instead of arbitrarily upgrading PyTorch/CUDA.

## Rationale

U-Mamba and related custom components may depend on specific versions of PyTorch, CUDA, or third-party libraries.

Changing versions without a clear reason could introduce compatibility problems unrelated to the actual experiment.

## Status

**Environment prepared**

---

# 07–10/11/2026 — Training Configuration

## Objective

Make the training pipeline configurable enough to support multiple datasets and models without modifying the source code.

## Activities

Reviewed the Hydra training configuration.

Reference configuration:

- Batch size: `4`
- Gradient accumulation: `1`
- Maximum epochs: `50`
- Evaluation frequency: `1`
- Workers: `4`
- Pin memory: enabled
- Precision: `16-mixed`
- Initialisation: scratch
- Optimizer: AdamW
- Learning rate: `1e-4`
- Weight decay: `1e-5`
- Scheduler: cosine
- Early stopping: enabled
- Early stopping patience: `10`
- Early stopping metric: Dice

## Decision

Maintain a clear separation between:

**Configuration → Dataset → Transforms → Model → Trainer → Metrics → Logging**

## Rationale

The same experimental infrastructure should be reusable across different datasets and model architectures.

## Status

**In progress**

---

# 07–10/11/2026 — Notebook for Sanity Checks

## Objective

Create a notebook equivalent to `start_experiment.py` for rapid experimentation and debugging.

## Problem

Running every experiment through SLURM can be inefficient when the purpose is only to test a small code or configuration change.

## Decision

Create a configurable notebook capable of reproducing the main training pipeline:

**Hydra Configuration → Dataset → Split → Transforms → DataLoader → Model → Loss → Optimizer → Training → Validation → Metrics → Checkpoint / W&B**

## Intended Uses

The notebook should be useful for:

- sanity checks;
- debugging;
- shape verification;
- preprocessing verification;
- forward-pass tests;
- loss tests;
- backward-pass tests;
- short training runs;
- overfitting tests on a small subset.

## Important Decision

Before submitting a full SLURM job, perform an **overfit test on a small number of samples**.

If the model cannot overfit a small controlled subset, the full training should not be launched.

## Status

**In progress**

---

# 11/11/2026 — Mask2Former Training Error

## Objective

Run Mask2Former on CholecSeg8k using the common training pipeline.

## Experiment

Configuration:

- Dataset: `baseline/cholec_seg8k`
- Training: `baseline/cholec_seg8k`
- Model: `baseline/mask2former`
- Learning rate override tested: `1e-3`

## Problem

The experiment failed during `trainer.fit()`.

The error indicated an incompatibility somewhere between the model output and the downstream training pipeline.

## Analysis

The following components need to be checked independently:

1. Input shape.
2. Model output shape.
3. Output-to-segmentation conversion.
4. Target/label shape.
5. Loss computation.
6. Backward pass.
7. Metric computation.

## Decision

Do not immediately modify the generic Trainer.

First isolate the failing component using small-scale tests.

## Status

**Debugging**

---

# 13/11/2026 — Current Status

## Overall Status

The project is currently in the **experimental infrastructure stabilisation phase**, before systematic benchmark execution.

## Methodological Decisions Established

The following principles have been defined:

- literature-driven experimental protocol;
- official dataset splits whenever available;
- literature-established splits when official splits are unavailable;
- reproducible custom splits otherwise;
- video/group-level splitting for video-based datasets when appropriate;
- stratification where appropriate;
- common preprocessing and training protocol;
- centralised Hydra configuration;
- common model/Trainer interface;
- model-specific adapters where necessary;
- W&B experiment logging;
- preflight tests before full experiments;
- notebook-based sanity checks.

## Current Priorities

### 1. Stabilise Dataset Splits

For CholecSeg8k:

- verify video-level splitting;
- verify stratification;
- verify that groups are mutually exclusive;
- verify absence of data leakage;
- document class distributions;
- document video/group names and frame counts.

### 2. Stabilise Model Interfaces

Ensure that every model can expose a common segmentation output to the Trainer.

### 3. Fix and Validate Mask2Former

First:

- minimal forward pass;
- output shape verification;
- loss verification;
- backward verification;
- metric verification.

Then:

- short training;
- full training.

### 4. Complete the Sanity-Check Notebook

The notebook should reproduce the same pipeline as `start_experiment.py` while allowing rapid execution of small experiments.

### 5. Start Full Benchmark

Only after the infrastructure passes the preflight tests.

---

# Decision Log

| Date | Decision | Rationale | Status |
|---|---|---|---|
| 04/11 | Use a literature-driven protocol | Reproducibility and fair comparison | Definitive |
| 04/11 | Prefer official dataset splits | Avoid arbitrary splitting | Definitive |
| 04/11 | Use literature splits when official splits are unavailable | Consistency with previous research | Definitive |
| 05/11 | Split CholecSeg8k at video/group level | Avoid leakage between correlated frames | Definitive |
| 05/11 | Use stratification where appropriate | Preserve class distribution | To be validated |
| 06/11 | Standardise model outputs | Keep Trainer architecture-agnostic | In progress |
| 06/11 | Use a model-specific adapter for Mask2Former | Isolate architecture-specific logic | In progress |
| 06/11 | Use a dedicated U-Mamba environment | Preserve compatibility with required dependencies | Defined |
| 07–10/11 | Centralise training configuration with Hydra | Reproducibility and configurability | In progress |
| 07–10/11 | Create a configurable sanity-check notebook | Reduce debugging time and SLURM usage | In progress |
| 12/11 | Introduce preflight/contract tests | Detect structural errors before full training | Planned |

---

# Open Questions

- [ ] Is the CholecSeg8k stratification method valid for all relevant classes?
- [ ] How should extremely rare classes such as Hepatic Vein be handled?
- [ ] Should CholecSeg8k have a test split for the final benchmark?
- [ ] Is the common model output contract sufficient for all architectures?
- [ ] Is Mask2Former correctly converted from query-based predictions to semantic segmentation?
- [ ] Are all preprocessing and augmentation configurations actually propagated to the dataset?
- [ ] Are all datasets using the correct number of classes?
- [ ] Are all official dataset splits being respected?
- [ ] Does every experiment guarantee group/video-level separation where required?
- [ ] Does the notebook reproduce `start_experiment.py` sufficiently for debugging?
- [ ] Can every model pass the same preflight tests?

---

# General Experimental Principles

The following principles should be maintained throughout the thesis:

1. **No data leakage.**
2. **Dataset splits must be reproducible.**
3. **Official splits take priority over custom splits.**
4. **Literature-established protocols take priority over arbitrary choices.**
5. **Model-specific implementation details should not contaminate the generic Trainer.**
6. **Every experiment must be reproducible from its configuration.**
7. **Changes to the experimental protocol must be documented in this log.**
8. **A failed experiment is still recorded.**
9. **A hyperparameter change should be recorded together with its motivation.**
10. **Full-scale experiments should only be run after passing sanity/preflight checks.**

