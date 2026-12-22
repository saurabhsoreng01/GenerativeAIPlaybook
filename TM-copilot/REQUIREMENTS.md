# TM-Copilot: Requirements Specification

| Attribute | Value |
|---|---|
| Document | TM-Copilot Requirements Specification |
| Version | 1.0 |
| Baseline | **BL-1** ("Ex2 stage": char-level GPT + validator + pytest) |
| Date | 2026-12-22 |
| Status | Content: complete for BL-1 · Validation: by tests where marked · Agreement: author only |
| Method | TORE levels (Project → Business → Interaction → System), IREB context analysis, attribute scheme, MoSCoW + Wiegers prioritization, trace matrix, change management |

**Sentence convention (Rupp-style template):**
"The system **shall** …" = Must · "The system **should** …" = Should · "The system **may** …" = Could.
Every requirement has a unique ID that never changes: `FR` = functional, `QR` = quality, `CO` = constraint, `BR` = business rule.

---

## 1. Project level (TORE)

### 1.1 Topic
TM-Copilot is a small generative AI system for SAP Transportation Management (TM). It drafts freight-order messages, checks them against business rules and measures how often the AI produces valid output. It is built in stages, one stage per course exercise (Ex2 GPT → Ex3 LoRA → Ex4 DeepEval → Ex6 RAG → agent).

### 1.2 Stakeholders (onion model)

| Layer | Stakeholder | Interest / goal | Source of requirements? |
|---|---|---|---|
| The system | TM-Copilot (model + validator) | – | – |
| Directly affected (users) | **TM planner / dispatcher** | Gets correct freight-order drafts quickly | Yes (persona P1) |
| Directly affected (users) | **QA engineer for AI features** | Can measure and test AI output quality | Yes (persona P2) |
| Directly affected (system actor) | **AI agent (future)** | Calls TM-Copilot as a tool; needs machine-checkable output | Yes (later stage) |
| Containing system | **Developer (student)** | Understandable code, fast tests, runs on a laptop | Yes |
| Containing system | SAP S/4HANA TM (target landscape) | Fixed order schema, no invalid orders | Yes, as constraint |
| Wider environment | Lecturer / interviewer | Can see RE, testing and ML knowledge | Yes (goal G4) |
| Wider environment | Carriers (DHL, DB Schenker, …) | Receive correct orders | Indirect |

### 1.3 Goals

| ID | Goal |
|---|---|
| G1 | Reduce manual work in entering freight orders. |
| G2 | **Never pass an invalid order on silently.** Every AI output is checked. |
| G3 | Make AI quality measurable (validity rate, loss) and repeatable. |
| G4 | Serve as a portfolio piece for the SAP TM Werkstudent role (agentic AI, QA of AI features). |

### 1.4 Addressed tasks / processes
- Create a freight order (order ID, item, quantity, origin, destination, carrier, status).
- Check an order before it goes to the carrier.
- Test AI features before release (QA process).

---

## 2. Context analysis

### 2.1 System context
```mermaid
flowchart LR
    P[TM planner] -->|prompt / start text| TC
    QA[QA engineer] -->|runs tests, validity check| TC
    DEV[Developer] -->|trains model| TC
    subgraph TC[TM-Copilot]
        GEN[GPT generator] --> VAL[Validator]
    end
    DATA[(Synthetic order data)] --> TC
    TC -->|valid drafts + validity rate| P
    TC -. future .-> S4[SAP S/4HANA TM]
    AG[AI agent] -. future tool call .-> TC
```

### 2.2 Boundaries
| In scope (system) | Gray zone (may change) | Out of scope (context) |
|---|---|---|
| Synthetic data generator, tokenizer, GPT model, training, generation, validator, tests | Connection to an AI agent (final stage), RAG over TM documents (Ex6) | Real S/4HANA connection, posting orders, real customer data, user interface, authentication |

### 2.3 Personas
- **P1 – Lena, TM dispatcher (34), Saarbrücken.** Enters 60 orders a day by hand. She wants drafts she can trust. A wrong city costs her a phone call with the carrier. She does not care about the model, only whether the draft is valid.
- **P2 – Jonas, QA engineer for AI features (28).** He must sign off AI features before release. He wants a number ("x % valid") and an automated test that fails when quality drops.

---

## 3. Business level

### 3.1 As-is
Planners type freight orders by hand into TM. Typing errors (wrong city, wrong carrier name, quantity out of range) are found late, often by the carrier.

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
Fields in this order: Order ID, Quantity, Origin, Destination, Carrier, Status, Item (`EXPECTED_KEYS` in [validator.py](validator.py)).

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
| UC-4 | Train / retrain the model | Developer | FR-01, FR-02, FR-03 |

### 4.2 Interaction data
- Input: start text (default: newline), number of characters, temperature.
- Output: generated text, valid/invalid per line, validity rate in %.

---

## 5. Requirements list (system level)

Attribute scheme used: **ID · Name · Description · Type · Priority (MoSCoW) · Source · Status · Version.**
Status values: *implemented* (code exists) → *verified* (automated test passes) / *measured* (checked by a run, not an automated test) / *open*.

### 5.1 Functional requirements

| ID | Name | Description | Prio | Source | Status | Ver. |
|---|---|---|---|---|---|---|
| FR-01 | Synthetic data | The system **shall** generate synthetic order messages that all follow BR-01…BR-06. | Must | G3, Developer | verified | 1.0 |
| FR-02 | Reproducible data | The system **shall** generate the same dataset for the same seed. | Must | G3 | verified | 1.0 |
| FR-03 | Tokenizer | The system **shall** map every character of the dataset to an ID and back without loss. | Must | Developer | verified | 1.0 |
| FR-04 | Unknown characters | The tokenizer **shall** map unknown characters to `?` instead of raising an error. | Should | P2 (robustness) | verified | 1.0 |
| FR-05 | Causal generation | When predicting a character, the model **shall** use only earlier characters. | Must | Developer | verified | 1.0 |
| FR-06 | Temperature | The system **shall** let the user set the sampling temperature for generation. | Must | P2 | implemented | 1.0 |
| FR-07 | Validate message | The system **shall** decide for any text line whether it satisfies BR-01…BR-06. | Must | G2, P1 | verified | 1.0 |
| FR-08 | No crash on garbage | The validator **shall** return "invalid" (not an exception) for any malformed line, including misspelled field names. | Must | CR-001 | verified | 1.1 |
| FR-09 | Validity rate | The system **shall** report the percentage of valid lines in generated text and **shall** ignore the last, possibly cut-off line. | Must | P2, G3 | verified | 1.0 |
| FR-10 | Save model | The system **should** save the trained weights, config and vocabulary to one file. | Should | Developer | implemented | 1.0 |
| FR-11 | Unique order IDs | The validator **should** report duplicate order IDs within a batch. | Should | BR-07, CR-002 | open | – |
| FR-12 | End of message | The system **may** stop generation at an end-of-message token instead of after a fixed number of characters. | Could | Open issue OI-2 | open | – |

### 5.2 Quality requirements

| ID | Name | Description | Prio | Source | Status |
|---|---|---|---|---|---|
| QR-01 | Validity at low temperature | At temperature 0.5, at least **95 %** of generated messages **shall** be valid, measured over ≥ 1000 messages. | Must | G2, P1 | measured: 92–100 % on only ~40 messages → **not yet proven** |
| QR-02 | Learning check | After training, validation loss **shall** be below 0.30 (untrained ≈ 4.0, theoretical floor ≈ 0.17). | Must | G3 | measured: 0.205 |
| QR-03 | No overfitting | Train and validation loss **should** differ by less than 0.05. | Should | G3 | measured: 0.211 vs 0.205 |
| QR-04 | Fast tests | The whole test suite **shall** run in under 10 seconds on the developer laptop. | Must | P2, Developer | measured: 0.54 s |
| QR-05 | Fast training | Training (2000 iterations) **should** finish in under 5 minutes on Apple MPS or CPU. | Should | Developer | measured |
| QR-06 | Sane start | The untrained model's loss **shall** be within 0.5 of ln(vocab size) ≈ 3.89. | Must | Developer | verified |
| QR-07 | Small model | The model **should** have fewer than 250 000 parameters (current: 209 713). | Should | CO-02 | verified |

### 5.3 Constraints

| ID | Constraint |
|---|---|
| CO-01 | Python 3 and PyTorch; tests with pytest. |
| CO-02 | Must run locally on a laptop (MPS or CPU), no cloud GPU. |
| CO-03 | Only synthetic data; no real customer or order data. |
| CO-04 | Message format is fixed by the TM order schema (Section 3.4). |
| CO-05 | Human in the loop: TM-Copilot only drafts; a person confirms. |

---

## 6. Prioritization

### 6.1 MoSCoW summary (BL-1)
- **Must:** FR-01, FR-02, FR-03, FR-05, FR-06, FR-07, FR-08, FR-09, QR-01, QR-02, QR-04, QR-06
- **Should:** FR-04, FR-10, FR-11, QR-03, QR-05, QR-07
- **Could:** FR-12
- **Won't (this release):** real S/4HANA connection, user interface

### 6.2 Wiegers matrix for the backlog (next stages)
Scale 1–9. Weights: benefit W_B = 2, detriment W_D = 1, cost W_C = 1, risk W_R = 0.5.

- Value = B·W_B + D·W_D
- %Value = Value / ΣValue (same for cost and risk)
- **Priority = %Value / (%Cost·W_C + %Risk·W_R)**

| ID | Feature | Benefit | Detriment | Value | %Value | Cost | %Cost | Risk | %Risk | **Priority** | Rank |
|---|---|---|---|---|---|---|---|---|---|---|---|
| F5 | Duplicate order-ID check (FR-11) | 4 | 5 | 13 | 12.1 | 1 | 3.8 | 1 | 4.8 | **1.951** | 1 |
| F2 | DeepEval regression suite (Ex4) | 7 | 7 | 21 | 19.6 | 3 | 11.5 | 2 | 9.5 | **1.204** | 2 |
| F3 | RAG over TM documents (Ex6) | 8 | 5 | 21 | 19.6 | 6 | 23.1 | 4 | 19.0 | **0.602** | 3 |
| F6 | End-of-message token (FR-12) | 3 | 2 | 8 | 7.5 | 2 | 7.7 | 2 | 9.5 | **0.600** | 4 |
| F1 | LoRA fine-tuning (Ex3) | 8 | 6 | 22 | 20.6 | 6 | 23.1 | 5 | 23.8 | **0.588** | 5 |
| F4 | Tool-using TM agent (final) | 9 | 4 | 22 | 20.6 | 8 | 30.8 | 7 | 33.3 | **0.433** | 6 |
| | **Total** | | | 107 | 100 | 26 | 100 | 21 | 100 | | |

> The scores are estimates by the author. Change them, and the ranking changes. The course order (Ex3 before Ex4) is a constraint that can override this ranking.

---

## 7. Traceability

### 7.1 Trace matrix (vertical, post-RS: requirement → code → test)

| Requirement | Code | Test(s) |
|---|---|---|
| FR-01 | `data.py: generate_order_message` | `test_generator_only_makes_valid_messages` |
| FR-02 | `data.py: build_dataset` | `test_dataset_is_reproducible` |
| FR-03 | `tokenizer.py: CharTokenizer` | `test_vocab_size`, `test_roundtrip` |
| FR-04 | `tokenizer.py: encode` | `test_unknown_char_becomes_question_mark` |
| FR-05 | `model.py: Head` (tril mask buffer) | `test_causal_mask_no_peeking`, `test_mask_is_buffer_not_parameter` |
| FR-06 | `model.py: generate` | `test_generate_adds_tokens_and_keeps_train_mode` (shape only; temperature itself not tested) |
| FR-07 | `validator.py: parse_message, is_valid` | `test_parse_good_message`, `test_good_message_is_valid`, `test_each_rule_rejects` (10 cases) |
| FR-08 | `validator.py: parse_message, EXPECTED_KEYS` | `test_parse_broken_template_returns_none` (3 cases), `test_typo_in_field_name_does_not_crash` |
| FR-09 | `validator.py: validity_rate` | `test_validity_rate_drops_cut_off_last_line` |
| FR-10 | `train.py: __main__` | – **gap** |
| FR-11, FR-12 | – | – (open) |
| QR-01 | `train.py: __main__` (prints validity) | – **gap**: measured by hand, no automated test |
| QR-02, QR-03, QR-05 | `train.py: train, estimate_loss` | – measured by a training run |
| QR-06 | `model.py: GPT.forward` | `test_untrained_loss_is_near_random_guessing` |
| QR-07 | `model.py: GPT` | `test_parameter_count` |
| (model interface) | `model.py: GPT.forward` | `test_shapes_and_optional_loss` |

Business rules → requirement: BR-01…BR-06 → FR-07; BR-07 → FR-11.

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

---

## 8. Versioning and baselines

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-22 | First full set of requirements for the Ex2 stage. |
| 1.1 (FR-08) | 2026-12-22 | FR-08 tightened after CR-001. |

**Baseline BL-1** = this document (v1.0, FR-08 at v1.1) + the code and the 28 passing tests in the same git commit.
Only whole, validated versions go into a baseline. The next baseline (BL-2) follows after the Ex3 stage.

---

## 9. Change management

Rule: **no requirement in a baseline is changed without an approved change request.**
Process: submit CR → analyse impact (requirements, code, tests) → decision by the change control board (here: the developer, with the lecturer or reviewer as an optional second opinion) → implement → update the trace matrix → new version.

| CR | Date | What | Why | Importance | Affected | Decision | Status |
|---|---|---|---|---|---|---|---|
| CR-001 | 2026-12-22 | Validator must not crash on misspelled field names | Real model output `Destinatoin: …` caused a `KeyError` | High (breaks QR-01 measurement) | FR-08, validator.py, test_validator.py | Accepted | **Implemented**: `EXPECTED_KEYS` check + regression test |
| CR-002 | 2026-12-22 | Check uniqueness of order IDs | 163 duplicate order IDs in the 5000-message dataset; TM requires unique IDs | Medium | BR-07, FR-11, data.py, validator.py | Accepted for BL-2 | **Open** |

---

## 10. Open issues

| ID | Issue | Possible action |
|---|---|---|
| OI-1 | QR-01 is measured on only ~40 messages per temperature, so it is not yet proven. | Generate ≥ 1000 messages and add an automated test with a fixed seed. |
| OI-2 | No end-of-message token, so the last line is often cut off. | FR-12 / F6. |
| OI-3 | `dropout = 0.1` in GPTConfig is not used. | Use it in the model or remove it from the config. |
| OI-4 | Results on Apple MPS are nondeterministic (validity varies between runs). | Report ranges; use CPU for exact reproducibility. |
| OI-5 | Temperature 1.0 gives only 65–87 % validity. | Use T = 0.5 by default; always run the validator after generation (G2). |
