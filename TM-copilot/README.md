# TM-Copilot

A small GPT, written from scratch in PyTorch, that generates SAP Transportation
Management freight-order messages, with an automated validator that measures
how many generated orders are actually valid.

## Files
| File | Contents |
|---|---|
| `data.py` | synthetic order messages (cities, carriers, statuses, goods) |
| `tokenizer.py` | character-level tokenizer with `?` fallback for unknown characters |
| `model.py` | GPT: causal multi-head self-attention, feed-forward, pre-norm residual blocks, `generate` |
| `validator.py` | `parse_message`, `is_valid`, `validity_rate`: business rules for an order |
| `train.py` | trains the model, saves `tm_copilot.pt`, reports validity per temperature |
| `test_*.py` | pytest suite (28 tests) |
| `tm_copilot.ipynb` | step-by-step development notebook with explanations |

## Run
```bash
pip install torch pytest
pytest          # 28 tests, < 1 second
python train.py # ~1 minute on Apple Silicon (MPS)
```

## Results (209,713 parameters, 2,000 steps)
- loss 4.05 -> 0.21 (train ≈ val, no overfitting); theoretical floor ≈ 0.17 from the random fields
- valid orders: ~95-100% at temperature 0.5, ~65-87% at 1.0, 0% at 2.0
  (about 40 messages per run; varies between runs)
- takeaway: use low temperature when an agent writes structured data the system acts on
