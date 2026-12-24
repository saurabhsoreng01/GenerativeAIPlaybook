"""Live demo of TM-Copilot R2:  python demo_r2.py ["planner request"]

Loads Qwen3-0.6B plus the trained LoRA adapter from r2-adapter/ (no training needed),
turns planner requests into order messages and checks each one with the validator.
"""
import sys
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

from order_llm import MODEL_ID, generate_order
from validator import is_valid


# Piece 1: base model + adapter
def load(adapter_path="r2-adapter"):
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    base = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=torch.float32).to(device)
    model = PeftModel.from_pretrained(base, adapter_path)
    model.eval()
    return model, tokenizer


# Piece 2: one request -> one order, validated and timed
def convert(model, tokenizer, request):
    start = time.perf_counter()
    order = generate_order(model, tokenizer, request)
    seconds = time.perf_counter() - start
    mark = "✅" if is_valid(order) else "❌"
    print(f"\nRequest: {request}\n{mark} {order}   ({seconds:.1f} s)")


# Piece 3: known phrasing, unseen phrasing, messy request
EXAMPLES = [
    # known phrasing (training templates, new values)
    "Please create a freight order for electronics (19 pieces). Route: Kaiserslautern to Bremen. "
    "Carrier: DSV. Order number 41190, status is delivered.",
    # unseen phrasing (German, held out from training)
    "Hallo, bitte 1 clothing von Bremen nach Hamburg mit Kuehne+Nagel schicken. Auftrag 18718, status delivered.",
    # messy: typo in the city, no status given -> shows the limit (OI-9)
    "need 7 books from Munchen to Berlin with DHL asap, order 55021",
]


# Piece 4: request from the command line, else the examples
if __name__ == "__main__":
    model, tokenizer = load()
    print(f"Loaded {MODEL_ID} + adapter on {model.device}")
    requests = sys.argv[1:] or EXAMPLES
    for r in requests:
        convert(model, tokenizer, r)
