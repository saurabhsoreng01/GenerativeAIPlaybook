# TM-Copilot: Requirements Specification

| Attribute | Value |
|---|---|
| Document | TM-Copilot Requirements Specification (user + system requirements) |
| Version | 1.2 (changed, not yet validated; last validated: 1.0) |
| Baseline | **BL-1** (Release R1: order generator, validator, automated tests) · **BL-2** proposed (Release R2: request-to-order model), pending CCB review |
| Date | 2026-12-24 |
| Status | Content: complete for R1 and R2 · Validation: by automated tests where marked · Agreement: pending CCB review |
| Method | TORE levels (Project → Business → Interaction → System), IREB context analysis, attribute scheme, MoSCoW + Wiegers prioritization, trace matrix, change management |

**Sentence convention:**
"The system **shall** …" = Must · "The system **should** …" = Should · "The system **may** …" = Could · "The system **will** …" = planned for a later release · "The system **can** …" = idea, not yet planned (see waiting room, Section 15).

**Sentence template:** `[When <condition>,] THE SYSTEM <name> SHALL|SHOULD|MAY <process> | PROVIDE <whom> WITH THE ABILITY TO <process> | BE ABLE TO <process> <object> <details>`. State-driven requirements may use the EARS form `While <state>, the <system> shall <response>`.

**Writing rules:** one requirement per sentence (no "and" between two demands); active voice; no weak words (*fast, several, sufficient, appropriate, usual, about, to be determined*): every quality requirement carries a number; each requirement has a source and, where it is not obvious, a rationale (marked *Rationale:*); terms are used as defined in the glossary (Section 11).
Every requirement has a unique ID that never changes: `G` = goal, `BR` = business rule, `FR` = functional, `QR` = quality, `CO` = constraint.

**User vs. developer requirements.** Sections 1–4 describe the problem from the users' view (user requirements). Section 5 describes what the system must do (developer/system requirements). Every system requirement traces back to a goal, business rule, persona or change request (Section 7).

---

## 1. Project level (TORE)

### 1.1 Topic
TM-Copilot is a generative AI assistant for transportation management (TM). It drafts freight-order messages, checks every draft against the business rules, and measures how often the AI produces valid output. It is delivered in incremental releases (Section 1.5).

### 1.2 Stakeholders (onion model)

| Layer | Stakeholder | Role | Interest / goal | Influence | Source of requirements? |
|---|---|---|---|---|---|
| The system | TM-Copilot (model + validator) | – | – | – | – |
| Directly affected (users) | **TM planner / dispatcher** | Primary user, daily use | Gets correct freight-order drafts quickly | High | Yes (persona P1) |
| Directly affected (users) | **QA engineer for AI features** | Signs off releases | Can measure and test AI output quality | High | Yes (persona P2) |
| Directly affected (system actor) | **AI agent** (release R5) | Calls TM-Copilot as a tool | Needs machine-checkable output | Medium | Yes |
| Containing system | **Development team / ML engineer** | Builds, trains, maintains | Understandable code, fast tests, runs on local hardware | Medium | Yes |
| Containing system | **Product owner** | Prioritizes backlog, chairs CCB | Value per release | High | Yes |
| Containing system | Transportation management system (target landscape, e.g. SAP S/4HANA TM) | Receives orders later | Fixed order schema, no invalid orders | High | Yes, as constraint |
| Wider environment | Carriers (DHL, DB Schenker, …) | Receive orders | Correct orders | Low | Indirect |
| Wider environment | Data protection officer | Compliance | No real customer data in training | Medium | Yes, as constraint (CO-03) |

**Importance/influence matrix** (scale 1–5; importance = how much the success of the system depends on the stakeholder's needs; influence = power over the project).

| Quadrant | Stakeholders | Imp. / Infl. | Handling |
|---|---|---|---|
| A: high importance, high influence | Product owner, QA engineer | 5/5, 4/4 | Manage closely: part of the CCB, sign off every baseline. |
| B: high importance, low influence | TM planner, AI agent (R5) | 5/2, 4/1 | Protect their interests: show generated drafts (prototype reviews), represent the planner in the CCB. |
| C: low importance, high influence | Development team / ML engineer, TM system owner | 2/4, 2/4 | Give the rationale for each requirement so they do not block it; agree constraints early (CO-01…CO-04). |
| D: low importance, low influence | Carriers, data protection officer | 1/1, 2/2 | Inform: document format (Section 3.4) and the synthetic-data rule (CO-03). |

### 1.3 Goals

| ID | Goal |
|---|---|
| G1 | Reduce manual work in entering freight orders. |
| G2 | **Never pass an invalid order on silently.** Every AI output is checked. |
| G3 | Make AI quality measurable (validity rate, loss) and repeatable. |

**Goal tree (AND/OR refinement).** A goal is reached when *all* AND-children are reached, or *one* OR-child.

```mermaid
graph TD
  G1["G1 Less manual order entry"] -->|AND| G1a["Drafts are generated (FR-05, FR-06)"]
  G1 -->|AND| G1b["Drafts are mostly valid (QR-01)"]
  G2["G2 No invalid order passes silently"] -->|AND| G2a["Every draft is validated (FR-07)"]
  G2 -->|AND| G2b["Validator never crashes (FR-08)"]
  G2 -->|AND| G2c["A person confirms (CO-05)"]
  G1b -->|OR| T1["Low temperature T = 0.5"]
  G1b -->|OR| T2["More training / larger model (R2+)"]
  G3["G3 Quality measurable and repeatable"] -->|AND| G3a["Validity rate is reported (FR-09)"]
  G3 -->|AND| G3b["Same seed → same data (FR-02)"]
  G3 -->|AND| G3c["Automated tests (QR-04, QR-06)"]
  G1b -.supports.-> G2
```
Soft goal (not measurable on its own): *planners trust the drafts*. It is operationalized by QR-01 and FR-09.

### 1.4 Addressed tasks / processes
- Create a freight order (order ID, item, quantity, origin, destination, carrier, status).
- Check an order before it goes to the carrier.
- Test AI features before release (QA process).

### 1.5 Release plan (TORE incremental strategy)

| Release | Content | Status |
|---|---|---|
| **R1** | Synthetic order data, character-level GPT generator, rule-based validator, automated tests | **Delivered (BL-1)** |
| **R2** | LoRA fine-tuning of a pretrained language model (Qwen3-0.6B): free-text planner request → order message | **Delivered (BL-2 proposed)** |
| R3 | LLM evaluation and regression suite (e.g. DeepEval); duplicate order-ID check (FR-11, deferred from R2) | Planned |
| R4 | Retrieval-augmented generation (RAG) over TM documents | Planned |
| R5 | Tool-using TM agent that calls generator and validator | Planned |

Order of R2–R5 follows the Wiegers ranking (Section 6.2) unless the product owner decides otherwise. For R2 the product owner chose F1 (LoRA, rank 5) before F5 (rank 1), because the evaluation suite (F2) and the agent (F4) depend on a model that reads free-text requests (conflict C-4, Section 14).

---

## 2. Context analysis

### 2.1 System context
```mermaid
flowchart LR
    P[TM planner] -->|prompt / start text| TC
    QA[QA engineer] -->|runs tests, validity check| TC
    DEV[ML engineer] -->|trains model| TC
    subgraph TC[TM-Copilot]
        GEN[GPT generator] --> VAL[Validator]
    end
    DATA[(Synthetic order data)] --> TC
    TC -->|valid drafts + validity rate| P
    TC -. later release .-> TMS[TM system]
    AG[AI agent] -. later release .-> TC
```

### 2.2 Boundaries
| In scope (system) | Gray zone (may change) | Out of scope (context) |
|---|---|---|
| Synthetic data generator, tokenizer, GPT model, training, generation, validator, tests | Agent interface (R5), RAG over TM documents (R4) | Live connection to a TM system, posting orders, real customer data, graphical user interface, authentication |

### 2.3 Personas
- **P1 – Lena, TM dispatcher (34), Saarbrücken.** Enters about 60 freight orders a day by hand. Wants drafts that can be trusted; a wrong city means a phone call with the carrier. Not interested in the model itself, only in whether a draft is valid.
- **P2 – Jonas, QA engineer for AI features (28).** Must sign off AI features before each release. Needs a number ("x % valid") and an automated test that fails when quality drops.

---

## 3. Business level

### 3.1 As-is
Planners type freight orders by hand into the TM system. Typing errors (wrong city, wrong carrier name, quantity out of range) are found late, often by the carrier.

### 3.2 To-be
TM-Copilot drafts the order → the **validator** checks every draft against the business rules → only valid drafts are shown to the planner → the planner reviews and confirms (human in the loop). QA measures the validity rate per release.

### 3.3 System responsibilities
1. Generate order messages in the fixed TM format.
2. Reject every message that breaks a business rule, without crashing.
3. Report the share of valid messages (validity rate).

### 3.4 Business data: order message
```
Order ID: 48213 | Quantity: 12 | Origin: Berlin | Destination: Hamburg | Carrier: DHL | Status: in transit | Item: pallets
```
Fields of an order: Order ID, Quantity, Origin, Destination, Carrier, Status, Item (`EXPECTED_KEYS` in [validator.py](validator.py)).

### 3.5 Business rules

| ID | Rule |
|---|---|
| BR-01 | A message has exactly 7 fields, separated by ` \| `, each as `Name: value`, with the field names in the fixed order. |
| BR-02 | Origin and destination are cities from the allowed city list. |
| BR-03 | Origin ≠ destination. |
| BR-04 | Carrier, status and item are values from their allowed lists. |
| BR-05 | Order ID is exactly 5 digits. |
| BR-06 | Quantity is a whole number from 1 to 30. |
| BR-07 | Order IDs are unique *(not yet enforced, see CR-002)*. |

---

## 4. Interaction level

### 4.1 Use cases
| ID | Use case | Actor | System functions |
|---|---|---|---|
| UC-1 | Generate order drafts | Planner, agent | FR-04, FR-05, FR-06 |
| UC-2 | Validate one message | Planner, QA, agent | FR-07, FR-08 |
| UC-3 | Measure validity rate | QA engineer | FR-09 |
| UC-4 | Train / retrain the model | ML engineer | FR-01, FR-02, FR-03, FR-14, FR-15, FR-17 |
| UC-5 | Convert planner request to order | Planner, agent | FR-13, FR-16 |

**UC-2 in full (use-case template)**

| Field | Content |
|---|---|
| ID | UC-2 |
| Goal | The actor knows whether one order message may be passed on. |
| Actor | TM planner (also QA engineer, AI agent) |
| Preconditions | A text line exists (generated or typed). |
| Description | 1. Actor hands over one text line. 2. System splits the line into fields at `\|`. 3. System checks that exactly the seven expected field names are present (BR-01). 4. System checks each value against BR-02…BR-06. 5. System returns *valid* or *invalid*. |
| Exceptions | 2a. Line has the wrong number of fields → *invalid*. 3a. Field name misspelled (e.g. `Destinatoin`) → *invalid*, no error (FR-08). 4a. Value not numeric or not in the allowed list → *invalid*. |
| Business rules | BR-01…BR-06 |
| Quality requirements | QR-04 (tests run in < 10 s) |
| System functions | FR-07, FR-08 |
| Postconditions | The result is *valid* or *invalid*; the line itself is unchanged. |

**UC-5 in full (use-case template)**

| Field | Content |
|---|---|
| ID | UC-5 |
| Goal | The planner gets an order draft from a request written in their own words. |
| Actor | TM planner (also AI agent) |
| Preconditions | The base model and the adapter are available locally (FR-15, CO-07). |
| Description | 1. Actor enters one free-text request (English or German). 2. System wraps the request in the fixed instruction prompt (FR-16). 3. System generates one order message with greedy decoding and stops at the end-of-message token. 4. The calling component validates the message (UC-2). 5. The draft and the validation result are shown to the actor. |
| Exceptions | 4a. Message is *invalid* → it is shown as invalid and not passed on (G2). 1a. Request lacks a field or names an unknown value → not handled in R2 (OI-9). |
| Business rules | BR-01…BR-06 |
| Quality requirements | QR-08, QR-09, QR-12 |
| System functions | FR-13, FR-16 |
| Postconditions | A draft exists; a person confirms it before it reaches the TM system (CO-05). |

### 4.2 Interaction data
- Input: start text (default: newline), number of characters, temperature.
- Output: generated text, valid/invalid per line, validity rate in %.
- R2 input: one free-text planner request. R2 output: one order message; for evaluation also validity rate and exact-match rate in %.

### 4.3 Logical UI structure
R1 has no graphical interface (out of scope). Interaction is through Python functions and the command line (`python3 train.py`, `pytest`).

---

## 5. Requirements list (system level)

**Attribute scheme:** ID · Name · Description · Type · Priority (MoSCoW) · Source · Status · Version · Release.
Status values: *implemented* (code exists) → *verified* (automated test passes) / *measured* (checked by a run, not an automated test) / *open*.

### 5.1 Functional requirements

| ID | Name | Description | Prio | Source | Status | Ver. | Rel. |
|---|---|---|---|---|---|---|---|
| FR-01 | Synthetic data | The system **shall** generate synthetic order messages that all follow BR-01…BR-06. | Must | G3, CO-03 | verified | 1.0 | R1 |
| FR-02 | Reproducible data | The system **shall** generate the same dataset for the same seed. | Must | G3 | verified | 1.0 | R1 |
| FR-03 | Tokenizer | The system **shall** map every character of the dataset to an ID and back without loss. | Must | ML engineer | verified | 1.0 | R1 |
| FR-04 | Unknown characters | The tokenizer **shall** map unknown characters to `?` instead of raising an error. | Should | P2 (robustness) | verified | 1.0 | R1 |
| FR-05 | Causal generation | When predicting a character, the model **shall** use only earlier characters. | Must | ML engineer | verified | 1.0 | R1 |
| FR-06 | Temperature | The system **shall** let the user set the sampling temperature for generation. | Must | P2 | implemented | 1.0 | R1 |
| FR-07 | Validate message | The system **shall** decide for any text line whether it satisfies BR-01…BR-06. | Must | G2, P1 | verified | 1.0 | R1 |
| FR-08 | No crash on garbage | The validator **shall** return "invalid" (not an exception) for any malformed line, including misspelled field names. | Must | CR-001 | verified | 2.0 | R1 |
| FR-09 | Validity rate | The system **shall** report the percentage of valid lines in generated text and **shall** ignore the last, possibly cut-off line. | Must | P2, G3 | verified | 1.0 | R1 |
| FR-10 | Save model | The system **should** save the trained weights, config and vocabulary to one file. | Should | ML engineer | implemented | 1.0 | R1 |
| FR-11 | Unique order IDs | The validator **should** report duplicate order IDs within a batch. | Should | BR-07, CR-002 | open (deferred) | 0.2 | R3 |
| FR-12 | End of message | The system **may** stop generation at an end-of-message token instead of after a fixed number of characters. | Could | OI-2 | open | 0.1 | – |
| FR-13 | Request to order | When given a free-text planner request, the system **shall** return exactly one order message in the format of Section 3.4. | Must | G1, UC-5 | measured (QR-08, QR-09) | 1.0 | R2 |
| FR-14 | Held-out phrasings | The system **shall** keep the request phrasings of the unseen-phrasing test set out of the training data. *Rationale:* otherwise QR-09 measures memorization, not understanding. | Must | G3 | verified | 1.0 | R2 |
| FR-15 | Separate adapter | The system **shall** save the fine-tuned weights as an adapter file, separate from the base model. | Should | CO-02, ML engineer | measured (QR-08/QR-09 ran on the adapter loaded from disk) | 1.0 | R2 |
| FR-16 | Same prompt | The system **shall** build the prompt for training and for inference with the same function. *Rationale:* a different prompt at inference is a train/serve mismatch. | Must | ML engineer | verified | 1.0 | R2 |
| FR-17 | Grounded training data | Every value in a training order message **shall** appear in its request. *Rationale:* the model must never be trained to invent values. | Must | G2 | verified | 1.0 | R2 |

### 5.2 Quality requirements
Every quality requirement is quantified (number + measurement method) and tagged with its ISO/IEC 25010:2023 product quality characteristic. Not yet covered: security, compatibility, interaction capability, safety; they become relevant with the TM interface (R4) and the agent (R5).

| ID | Name | ISO 25010:2023 | Description | Prio | Source | Status |
|---|---|---|---|---|---|---|
| QR-01 | Validity at low temperature | Functional suitability (correctness) | At temperature 0.5, at least **95 %** of generated messages **shall** be valid, measured over ≥ 1000 messages. | Must | G2, P1 | measured: 92–100 % on only ~40 messages → **not yet proven** |
| QR-02 | Learning check | Functional suitability (correctness) | After training, validation loss **shall** be below 0.30 (untrained ≈ 4.0, theoretical floor ≈ 0.17). | Must | G3 | measured: 0.205 |
| QR-03 | No overfitting | Functional suitability (correctness) | Train and validation loss **should** differ by less than 0.05. | Should | G3 | measured: 0.211 vs 0.205 |
| QR-04 | Fast tests | Maintainability (testability) | The whole test suite **shall** run in under 10 seconds on a standard laptop. | Must | P2 | measured: 4.1 s (33 tests; R1 alone 0.54 s) |
| QR-05 | Fast training | Performance efficiency (time behaviour) | Training (2000 iterations) **should** finish in under 5 minutes on Apple MPS or CPU. | Should | ML engineer | measured |
| QR-06 | Sane start | Reliability (faultlessness) | The untrained model's loss **shall** be within 0.5 of ln(vocab size) ≈ 3.89. | Must | ML engineer | verified |
| QR-07 | Small model | Performance efficiency (resource utilization) | The model **should** have fewer than 250 000 parameters (current: 209 713). | Should | CO-02 | verified |
| QR-08 | Exact match, known phrasings | Functional suitability (correctness) | On 50 requests in the training phrasings (requests not used in training), at least **95 %** of generated order messages **shall** equal the expected message exactly. | Must | G1, P1 | measured: **100 %** (50/50); base model without adapter: 24 % |
| QR-09 | Exact match, unseen phrasings | Functional suitability (correctness) | On 50 requests in phrasings never used in training (incl. German), at least **90 %** of generated order messages **shall** equal the expected message exactly. | Must | G1, FR-14 | measured: **100 %** (50/50); base model without adapter: 84 % |
| QR-10 | Small adapter | Performance efficiency (resource utilization) | The adapter file **should** be smaller than 50 MB. | Should | CO-02 | measured: 18.4 MB (4 587 520 parameters = 0.76 % of the model) |
| QR-11 | Fine-tuning time | Performance efficiency (time behaviour) | Fine-tuning on 1000 examples (1 epoch) **should** finish in under 15 minutes on Apple MPS. | Should | CO-02 | measured: 6 min 46 s |
| QR-12 | Response time | Performance efficiency (time behaviour) | Converting one request **should** take less than 2 seconds on Apple MPS. | Should | P1 | measured: ≈ 1.2 s |

### 5.3 Constraints

| ID | Constraint |
|---|---|
| CO-01 | Python 3 and PyTorch; tests with pytest. |
| CO-02 | Must run locally (Apple MPS or CPU); no cloud GPU required. |
| CO-03 | Only synthetic data; no real customer or order data. |
| CO-04 | Message format is fixed by the TM order schema (Section 3.4). |
| CO-05 | Human in the loop: TM-Copilot only drafts; a person confirms. |
| CO-06 | On Apple MPS, fine-tuning uses LoRA on full-precision (float32) weights; 4-bit quantization (bitsandbytes) is not available there. |
| CO-07 | Base model for R2: Qwen3-0.6B (open weights, runs locally, see CO-02). The adapter works only with exactly this base model. |

### 5.4 Condensed views
- **Open requirements:** FR-11 (deferred to R3), FR-12; QR-01 not yet proven.
- **Must share:** 18 of 29 requirements (FR + QR) are Must.
- **Verified by automated test:** FR-01–05, FR-07–09, FR-14, FR-16, FR-17, QR-06, QR-07 (13 of 29 FR + QR). R2 model quality (QR-08…QR-12) is measured by a run, not by a unit test.

---

## 6. Prioritization

### 6.1 MoSCoW summary (R1)
- **Must:** FR-01, FR-02, FR-03, FR-05, FR-06, FR-07, FR-08, FR-09, QR-01, QR-02, QR-04, QR-06
- **Should:** FR-04, FR-10, FR-11, QR-03, QR-05, QR-07
- **Could:** FR-12
- **Won't (this release):** live TM-system connection, graphical user interface

**MoSCoW summary (R2)**
- **Must:** FR-13, FR-14, FR-16, FR-17, QR-08, QR-09
- **Should:** FR-15, QR-10, QR-11, QR-12
- **Won't (this release):** FR-11 (deferred to R3, CR-002)

### 6.2 Wiegers matrix for the backlog (R2–R5)
Scale 1–9. Weights: benefit W_B = 2, detriment W_D = 1, cost W_C = 1, risk W_R = 0.5.

- Value = B·W_B + D·W_D
- %Value = Value / ΣValue (same for cost and risk)
- **Priority = %Value / (%Cost·W_C + %Risk·W_R)**

| ID | Feature | Benefit | Detriment | Value | %Value | Cost | %Cost | Risk | %Risk | **Priority** | Rank |
|---|---|---|---|---|---|---|---|---|---|---|---|
| F5 | Duplicate order-ID check (FR-11) | 4 | 5 | 13 | 12.1 | 1 | 3.8 | 1 | 4.8 | **1.951** | 1 |
| F2 | LLM evaluation / regression suite | 7 | 7 | 21 | 19.6 | 3 | 11.5 | 2 | 9.5 | **1.204** | 2 |
| F3 | RAG over TM documents | 8 | 5 | 21 | 19.6 | 6 | 23.1 | 4 | 19.0 | **0.602** | 3 |
| F6 | End-of-message token (FR-12) | 3 | 2 | 8 | 7.5 | 2 | 7.7 | 2 | 9.5 | **0.600** | 4 |
| F1 | LoRA fine-tuning | 8 | 6 | 22 | 20.6 | 6 | 23.1 | 5 | 23.8 | **0.588** | 5 |
| F4 | Tool-using TM agent | 9 | 4 | 22 | 20.6 | 8 | 30.8 | 7 | 33.3 | **0.433** | 6 |
| | **Total** | | | 107 | 100 | 26 | 100 | 21 | 100 | | |

> Scores are team estimates. If they change, the ranking changes. Technical dependencies (for example, an evaluation suite is more useful once a fine-tuned model exists) may justify a different order; the product owner decides.
>
> R2 decision: F1 was delivered first for exactly this dependency reason; F5 moves to R3 (C-4, CR-002).

---

## 7. Traceability

### 7.1 Trace matrix (vertical, post-RS: requirement → code → test)

| Requirement | Code | Test(s) |
|---|---|---|
| FR-01 | `data.py: generate_order_message`, `build_request_dataset` | `test_generator_only_makes_valid_messages`, `test_every_completion_is_valid` |
| FR-02 | `data.py: build_dataset`, `build_request_dataset` | `test_dataset_is_reproducible`, `test_request_dataset_is_reproducible` |
| FR-03 | `tokenizer.py: CharTokenizer` | `test_vocab_size`, `test_roundtrip` |
| FR-04 | `tokenizer.py: encode` | `test_unknown_char_becomes_question_mark` |
| FR-05 | `model.py: Head` (tril mask buffer) | `test_causal_mask_no_peeking`, `test_mask_is_buffer_not_parameter` |
| FR-06 | `model.py: generate` | `test_generate_adds_tokens_and_keeps_train_mode` (shape only; temperature itself not tested) |
| FR-07 | `validator.py: parse_message, is_valid` | `test_parse_good_message`, `test_good_message_is_valid`, `test_each_rule_rejects` (10 cases) |
| FR-08 | `validator.py: parse_message, EXPECTED_KEYS` | `test_parse_broken_template_returns_none` (3 cases), `test_typo_in_field_name_does_not_crash` |
| FR-09 | `validator.py: validity_rate` | `test_validity_rate_drops_cut_off_last_line` |
| FR-10 | `train.py: __main__` | – **gap** |
| FR-11, FR-12 | – | – (open; FR-11 deferred to R3) |
| FR-13 | `order_llm.py: generate_order` | – measured by a run (QR-08, QR-09); no unit test, because it needs the model |
| FR-14 | `data.py: TRAIN_TEMPLATES, TEST_TEMPLATES` | `test_held_out_templates_never_in_training` |
| FR-15 | `peft: save_pretrained`, `PeftModel.from_pretrained` (notebook, R2 cells) | – measured: evaluation ran on the adapter loaded from disk |
| FR-16 | `order_llm.py: make_order_prompt` | `test_order_prompt_format` |
| FR-17 | `data.py: build_request_dataset`, `REQUEST_TEMPLATES` | `test_every_value_appears_in_request` |
| QR-01 | `train.py: __main__` (prints validity) | – **gap**: measured by hand, no automated test |
| QR-02, QR-03, QR-05 | `train.py: train, estimate_loss` | – measured by a training run |
| QR-06 | `model.py: GPT.forward` | `test_untrained_loss_is_near_random_guessing` |
| QR-07 | `model.py: GPT` | `test_parameter_count` |
| QR-08…QR-12 | `tm_copilot.ipynb` (R2 cells: `evaluate`, training, adapter loading) | – measured by a run |
| (model interface) | `model.py: GPT.forward` | `test_shapes_and_optional_loss` |

Pre-RS traces: G2 → BR-01…BR-06 → FR-07, FR-08; G3 → FR-01, FR-02, FR-09, QR-02, QR-03; BR-07 → FR-11. R2: G1 → UC-5 → FR-13, FR-16, QR-08, QR-12; G3 → FR-14, QR-09; G2 → FR-17.

### 7.2 Trace graph (horizontal + vertical, one example)
```mermaid
flowchart LR
    G2[G2: never pass invalid order] --> BR[BR-01..BR-06]
    BR --> FR07[FR-07 validate]
    CR1[CR-001 typo crash] --> FR08[FR-08 no crash]
    FR07 --> V[validator.py]
    FR08 --> V
    V --> T1[test_each_rule_rejects]
    V --> T2[test_typo_in_field_name_does_not_crash]
    G2 --> QR01[QR-01 ≥95% valid]
    QR01 -.gap.-> X[no automated test yet]
```

### 7.3 Mapping to ISO/IEC/IEEE 29148 (user requirements specification)

| TORE element | This document | ISO 29148 URS section |
|---|---|---|
| Topic | 1.1 | 1.1 |
| Goals | 1.3 | 1.2 |
| Tasks | 1.4 | 1.3.1 |
| To-be | 3.2 | 1.3.2 |
| Stakeholders | 1.2 | 1.3.3 |
| System responsibilities | 3.3 | 3.3 / 3.9 |
| Business data | 3.4, 3.5 | 3.8 / 3.11 |
| Interactions | 4.1 | 3.2 / 3.7 |
| System functions | 5.1 | 3.1 / 3.5 |
| Interaction data | 4.2 | 3.6 / 3.10 |
| UI structure | 4.3 | 3.4 |
| As-is | 3.1 | Appendix |

**System requirements (ISO 29148 SRS outline)**

| SRS section | This document |
|---|---|
| 1 Introduction: purpose, scope, product overview, definitions | 1.1, 2.1–2.2, 11 |
| 2 References | ISO/IEC/IEEE 29148:2018, ISO/IEC 25010:2023 |
| 3 Requirements: functions, performance, usability, interfaces, logical data, design constraints, attributes | 5.1, 5.2, 4.3, 3.4, 5.3, 5.1 attribute scheme |
| 4 Verification (parallel to Section 3) | 7.1 (test per requirement), 13 |
| 5 Appendices: assumptions, dependencies, acronyms | 15, 11 |

Volere sections that are used as well: 5 naming conventions (Section 11), 6 facts and assumptions (15), 18 open issues (10), 23 risks (15), 26 waiting room (15).

---

## 8. Versioning and baselines

Version rule: whole numbers (1.0, 2.0) = validated; increments (0.1, 1.1) = changed but not yet validated.

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-22 | First complete requirements set for release R1. |
| FR-08 2.0 | 2026-12-22 | FR-08 tightened after CR-001; validated by regression test. |
| FR-11 0.1 | 2026-12-22 | FR-11 added after CR-002; not yet validated. |
| 1.1 | 2026-12-22 | Added glossary, sentence template, stakeholder matrix, goal tree, full UC-2, ISO 25010 tags, elicitation, validation, negotiation, assumptions/risks. Not yet validated; the content of BL-1 is unchanged. |
| FR-11 0.2 | 2026-12-24 | Release moved from R2 to R3 (CR-002 note); content unchanged. |
| 1.2 | 2026-12-24 | Release R2: UC-5, FR-13…FR-17, QR-08…QR-12, CO-06, CO-07, OI-6…OI-9, RK-4, RK-5, A-4, C-4, glossary terms; trace matrix extended; QR-04 re-measured. Not yet validated. |

**Baseline BL-1** = this document (v1.0) + the code and the 28 passing tests in the same commit.
Only validated versions go into a baseline.

**Baseline BL-2 (proposed)** = this document + the R2 code (`data.py`, `order_llm.py`), the adapter `r2-adapter/` and the 33 passing tests in the same commit. It becomes a baseline after CCB review, which validates v1.2 as 2.0.

---

## 9. Change management

Rule: **no requirement in a baseline is changed without an approved change request.**

**Change control board (CCB):** product owner (chair / change manager), ML engineer, QA engineer, user representative (TM planner).

Process: submit CR → impact analysis (requirements, code, tests) → CCB decision → implement → update trace matrix → new version.

| CR | Date | Requested by | What | Why | Importance | Affected | Decision | Release | Status |
|---|---|---|---|---|---|---|---|---|---|
| CR-001 | 2026-12-22 | QA engineer | Validator must not crash on misspelled field names | Real model output `Destinatoin: …` caused a `KeyError` | High (blocks QR-01 measurement) | FR-08, validator.py, test_validator.py | Accepted | R1 | **Implemented**: `EXPECTED_KEYS` check + regression test |
| CR-002 | 2026-12-22 | ML engineer | Check uniqueness of order IDs | 163 duplicate order IDs in the 5000-message dataset; TM requires unique IDs | Medium | BR-07, FR-11, data.py, validator.py | Accepted | R3 (moved from R2) | **Open**: deferred on 2026-12-24, because the R2 scope was the LoRA model |

---

## 10. Open issues

| ID | Issue | Possible action |
|---|---|---|
| OI-1 | QR-01 is measured on only ~40 messages per temperature, so it is not yet proven. | Generate ≥ 1000 messages and add an automated test with a fixed seed. |
| OI-2 | No end-of-message token, so the last line is often cut off. | FR-12 / F6. |
| OI-3 | `dropout = 0.1` in GPTConfig is not used. | Use it in the model or remove it from the config. |
| OI-4 | Results on Apple MPS are nondeterministic (validity varies between runs). | Report ranges; use CPU for exact reproducibility. |
| OI-5 | Temperature 1.0 gives only 65–87 % validity. | Use T = 0.5 by default; always run the validator after generation (G2). |
| OI-6 | The validator checks format, not truth: 7 of 50 base-model outputs were *valid* but had a wrong quantity. | Grounding check: every value in the output must appear in the request (R3). |
| OI-7 | QR-08 and QR-09 are measured on 50 requests each. 0 errors in 50 only bounds the true error rate below ≈ 6 % (95 % confidence, rule of three). | Measure on ≥ 300 requests per set (R3). |
| OI-8 | R2 fine-tuning and evaluation exist only as notebook cells. | Move them into a script (like `train.py`) with a fixed seed. |
| OI-9 | Requests come from 8 phrasings and always contain all seven fields; real requests contain typos, missing fields, unknown values and several orders. | Robustness test set (R3); define the expected behaviour for incomplete requests. |

---

## 11. Glossary

Every term below is used with exactly this meaning. Synonyms are not used (e.g. always *order message*, never "order line" or "record").

| Term | Definition |
|---|---|
| Order message | One line of text describing a freight order with the seven fields of Section 3.4. |
| Field | A `Name: value` pair in an order message; fields are separated by `\|`. |
| Valid | An order message that satisfies BR-01…BR-06. |
| Validator | The component that decides *valid* / *invalid* for one order message (FR-07). |
| Validity rate | Share of valid order messages among all complete generated messages, in % (FR-09). |
| Draft | A generated order message before a person confirms it (CO-05). |
| Temperature (T) | Sampling parameter: low T = predictable output, high T = varied output. |
| Token | The smallest unit the model reads: one character in R1; a sub-word piece of the base model's tokenizer in R2. |
| Vocabulary | The set of all tokens the tokenizer knows. |
| Loss | Cross-entropy of the model's predictions; lower is better. |
| Planner | TM planner / dispatcher (persona P1). |
| Baseline | A frozen, validated set of requirements + code + tests (Section 8). |
| CR | Change request (Section 9). |
| Planner request | A free-text instruction from a planner that contains the data for one order (UC-5). |
| Base model | The pretrained language model that R2 adapts (Qwen3-0.6B, CO-07); its weights are not changed. |
| LoRA | Low-rank adaptation: training small extra matrices next to frozen base-model weights. |
| Adapter | The file with the trained LoRA weights (FR-15); it works only together with its base model. |
| Exact match | Share of order messages that equal the expected message character by character, in % (QR-08, QR-09). |
| Known / unseen phrasing | A request wording that is / is not used in the training data (FR-14). |

---

## 12. Elicitation

| Source | Technique | Result |
|---|---|---|
| TM order schema, freight-order examples | Document analysis | Field list and value rules (3.4, BR-01…BR-06) |
| Existing TM system screens | Product analysis | Order IDs must be unique (BR-07), statuses are a fixed list |
| TM planner | Semi-structured interview (guideline below) | Goals G1, G2; persona P1; CO-05 |
| QA engineer | Semi-structured interview | G3, QR-01, QR-04, FR-09 |
| Planner + QA | Prototyping: generated drafts at T = 0.5 / 1.0 / 2.0 shown on screen ("I know it when I see it") | QR-01 target, default temperature (Section 14) |
| Model output | Analysis of failures | CR-001 (misspelled field names), OI-2 (cut-off last line) |

**Interview guideline (planner).** Procedure: preparation → start (purpose, consent to notes) → conduction → end (summary) → follow-up (interviewee reviews the written notes).
1. Walk me through how you enter a freight order today.
2. Which fields do you fill in most often by hand?
3. What happens when an order with a wrong field reaches the carrier?
4. How many wrong drafts in 100 would you still accept?
5. What would you need to see before you trust a generated draft?

Rules: open, non-leading questions ("How …", not "Wouldn't it be good if …"); active listening; paraphrase answers back.
Biases to watch for: Hawthorne effect (people work differently when observed), social desirability, recency (only last week's problems are mentioned), halo effect, sponsorship bias (answers that please the product owner).

---

## 13. Validation

Principles: the author does not validate their own requirements; finding defects and fixing them are separate steps; each perspective is checked by the matching stakeholder; validation results are documented.

**Technique:** inspection (planning → overview → individual checking → logging meeting → rework → follow-up). Roles: moderator (product owner), author (ML engineer), reader, inspectors (QA engineer, planner representative), scribe.

**Perspective-based reading**

| Perspective | Question while reading |
|---|---|
| User (planner) | Do the use cases and business rules match the real ordering process? |
| Tester (QA) | Can I write a test with a clear pass/fail for each requirement? |
| Developer | Can I implement each requirement without guessing? Is any requirement a design decision in disguise? |

**Checklist** (ISO 29148 criteria)

| Level | Criterion | Check |
|---|---|---|
| Individual requirement | Necessary | Traces to a goal, rule, persona or CR (Section 7)? |
| | Unambiguous | Only one reading; no weak words; glossary terms? |
| | Complete | Condition, actor, action, object, and number (for QRs)? |
| | Verifiable | Test or measurement named? |
| | Adequate / understandable | The stakeholder confirms it says what they meant? |
| Whole document | Consistent | No two requirements contradict? |
| | Non-redundant | Each demand stated once? |
| | Complete | Every goal refined to requirements? |
| | Modifiable / traceable | Unique, stable IDs; trace matrix up to date? |
| | Conformant | Follows the template and the ISO 29148 outline? |

**Inspection log (v1.1)**

| # | Location | Finding | Type | Action | Status |
|---|---|---|---|---|---|
| D-1 | FR-06 | Temperature has no automated test. | Not verifiable yet | Add test: T = 0.5 vs T = 2.0 gives different validity on fixed seed. | Open |
| D-2 | QR-01 | Measured on ~40 messages only. | Incomplete verification | See OI-1. | Open |
| D-3 | QR-04, QR-05 | Names "Fast tests" / "Fast training" are weak words. | Ambiguity (name only) | Accepted: the description has a number. | Closed |
| D-4 | FR-09 | Two demands in one sentence ("report … and ignore …"). | Not atomic | Split into FR-09a/FR-09b at next CR. | Open |
| D-5 | QR-05 | "standard laptop" / "Apple MPS or CPU" not specified. | Ambiguity | Name reference hardware at next CR. | Open |

---

## 14. Negotiation and conflicts

| ID | Conflict | Type | Parties | Resolution | Result |
|---|---|---|---|---|---|
| C-1 | The planner wants varied drafts (higher temperature); QR-01 needs ≥ 95 % validity, which only T ≤ 0.5 reaches. | Interest conflict | Planner vs QA engineer | Compromise | Default T = 0.5 (FR-06); higher T allowed, but every draft goes through the validator (G2). |
| C-2 | The ML engineer wants to save time on tests; the QA engineer wants ≥ 1000 messages for QR-01. | Interest conflict | ML engineer vs QA engineer | Agreement | Large measurement runs outside the unit tests; unit tests stay below 10 s (QR-04). |
| C-3 | Use real order data for better quality vs privacy. | Value conflict | ML engineer vs data protection officer | Overruling by constraint | Only synthetic data (CO-03). |
| C-4 | The Wiegers ranking puts the duplicate-ID check (F5) first; the evaluation suite (F2) and the agent (F4) depend on a model that reads free-text requests (F1). | Interest conflict (value vs dependency) | QA engineer vs ML engineer | Product-owner decision | F1 delivered in R2; F5 deferred to R3 (CR-002). |

---

## 15. Assumptions, risks and waiting room

**Assumptions**
- A-1 The order format of Section 3.4 stays stable during R1–R3.
- A-2 Synthetic data is close enough to real orders for the validity rate to be meaningful.
- A-3 A person reviews every draft before it reaches the TM system (CO-05).
- A-4 A planner request contains all seven fields (true for the synthetic data, FR-17; not guaranteed in real use, OI-9).

**Risks**

| ID | Risk | Effect | Mitigation |
|---|---|---|---|
| RK-1 | Synthetic data differs from real orders (A-2 wrong). | Validity rate looks better than in real use. | Review samples with planners; anonymized real formats later. |
| RK-2 | Results vary between runs on Apple MPS. | QR-01 cannot be reproduced. | Measure on CPU with fixed seed (OI-4). |
| RK-3 | Duplicate order IDs reach the TM system. | Rejected or overwritten orders. | FR-11 (R3). |
| RK-4 | Library versions break on a new Python release (`datasets` 4.1.1 fails on Python 3.15). | Fine-tuning cannot start. | Use tested versions (`datasets` 4.8.5); smoke-test training on a few examples before a full run. |
| RK-5 | The adapter is loaded on a different base model. | Wrong or garbled order messages. | The adapter config records the base model ID (CO-07); load only through `PeftModel.from_pretrained`. |

**Waiting room** (ideas, not planned; "can")
- The system can suggest corrections for an invalid field instead of only rejecting it.
- The system can explain why a message is invalid (which rule failed).
- The system can learn new carriers without retraining.
