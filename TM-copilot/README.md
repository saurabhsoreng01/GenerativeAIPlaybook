# TM-Copilot

A small GPT, written from scratch in PyTorch, that generates SAP Transportation
Management freight-order messages, with an automated validator that measures
how many generated orders are actually valid (release R1). Release R2 adds a
LoRA-fine-tuned Qwen3-0.6B that turns a free-text planner request into an
order message.

## Files
| File | Contents |
|---|---|
| `data.py` | synthetic order messages (cities, carriers, statuses, goods) |
| `tokenizer.py` | character-level tokenizer with `?` fallback for unknown characters |
| `model.py` | GPT: causal multi-head self-attention, feed-forward, pre-norm residual blocks, `generate` |
| `validator.py` | `parse_message`, `is_valid`, `validity_rate`: business rules for an order |
| `train.py` | trains the model, saves `tm_copilot.pt`, reports validity per temperature |
| `demo_r2.py` | R2 live demo: `python demo_r2.py ["request"]`, validates and times each order |
| `order_llm.py` | R2: prompt (`make_order_prompt`) and greedy generation (`generate_order`) for request → order |
| `r2-adapter/` | R2: trained LoRA adapter (18.4 MB); load with `PeftModel.from_pretrained` on Qwen3-0.6B |
| `test_*.py` | pytest suite (33 tests) |
| `tm_copilot.ipynb` | step-by-step development notebook with explanations |

## Run
```bash
pip install torch pytest transformers peft trl "datasets==4.8.5"
pytest          # 33 tests, ~4 seconds (R2 tests load the Qwen tokenizer)
python train.py # ~1 minute on Apple Silicon (MPS)
```

## R1 results (209,713 parameters, 2,000 steps)
- loss 4.05 -> 0.21 (train ≈ val, no overfitting); theoretical floor ≈ 0.17 from the random fields
- valid orders: ~95-100% at temperature 0.5, ~65-87% at 1.0, 0% at 2.0
  (about 40 messages per run; varies between runs)
- takeaway: use low temperature when an agent writes structured data the system acts on

## R2: planner request → order with LoRA
Example (unseen phrasing):
```
in:  Hallo, bitte 1 clothing von Bremen nach Hamburg mit Kuehne+Nagel schicken. Auftrag 18718, status delivered.
out: Order ID: 18718 | Quantity: 1 | Origin: Bremen | Destination: Hamburg | Carrier: Kuehne+Nagel | Status: delivered | Item: clothing
```

Setup: Qwen3-0.6B (float32, Apple MPS), LoRA r=16, alpha=64 on q/k/v/o projections
(4.6 M trainable parameters = 0.76 %), 1000 synthetic requests from 6 phrasings,
1 epoch, ~7 minutes. Loss only on the order message, same prompt for training and inference.

| Test set (50 requests each) | Validity before → after | Exact match before → after |
|---|---|---|
| Known phrasings (new requests) | 38 % → **100 %** | 24 % → **100 %** |
| Unseen phrasings (2 held out, incl. German) | 86 % → **100 %** | 84 % → **100 %** |

"Before" = the base model with the same prompt. Its errors were capitalisation
(`Planned` instead of `planned`), wrong quantities and wrong order IDs.

Reproduce: run the R2 cells in `tm_copilot.ipynb` (section *Applying LoRA*): splits →
base-model baseline → LoRA config → training → evaluation of the adapter loaded from disk.
Run the baseline before `get_peft_model`, which changes the model in place.

Live demo (no training needed, uses `r2-adapter/`): `python demo_r2.py`, or pass your own request in quotes.

Limits:
- synthetic data from 8 phrasings; real requests are messier
- 0 errors in 50 only bounds the error rate below ≈ 6 %
- the validator checks format, not truth: 7 base-model outputs were *valid* but had a wrong quantity
