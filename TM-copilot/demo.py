"""Live demo of TM-Copilot:  python demo.py

Loads the trained model from tm_copilot.pt (no training needed),
generates freight-order messages and checks every line with the validator.
"""
import sys

import torch

from model import GPT, generate
from tokenizer import CharTokenizer
from validator import is_valid, validity_rate


# Piece 1: load the checkpoint saved by train.py
def load_checkpoint(path="tm_copilot.pt"):
    # weights_only=False: the file also holds the GPTConfig object, not only tensors
    # map_location="cpu": works on any laptop and gives repeatable results
    return torch.load(path, map_location="cpu", weights_only=False)


# Piece 2: rebuild the model and the tokenizer from the checkpoint
def build(checkpoint):
    config = checkpoint["config"]
    model = GPT(config)
    model.load_state_dict(checkpoint["model"])
    model.eval()
    # chars already contains "?", so the tokenizer gets exactly the same vocabulary
    tokenizer = CharTokenizer("".join(checkpoint["chars"]))
    return model, tokenizer, config


# Piece 3 + 4: generate text, then check every line
def demo(model, tokenizer, config, temperature=0.5, n_chars=5000, seed=0, show=10):
    torch.manual_seed(seed)
    start = torch.tensor([tokenizer.encode("\n")], dtype=torch.long)
    out = generate(model, start, n_chars, config, temperature=temperature)
    text = tokenizer.decode(out[0].tolist())[1:]  # drop the start "\n", else line 1 is empty

    print(f"\n=== Temperature {temperature} ===")
    lines = text.split("\n")[:-1]               # last line is usually cut off
    for line in lines[:show]:
        print(("✅ " if is_valid(line) else "❌ ") + line)
    n_valid = sum(is_valid(line) for line in lines)
    print(f"... {len(lines) - show} more lines" if len(lines) > show else "")
    print(f"{n_valid} of {len(lines)} lines valid")
    print(f"Validity rate: {validity_rate(text):.1%}")  # validity_rate returns 0..1


if __name__ == "__main__":
    # optional: python demo.py 0.5 2.0   (default: 0.5 and 2.0)
    temperatures = [float(t) for t in sys.argv[1:]] or [0.5, 2.0]
    model, tokenizer, config = build(load_checkpoint())
    print(f"Loaded TM-Copilot: {sum(p.numel() for p in model.parameters()):,} parameters")
    for t in temperatures:
        demo(model, tokenizer, config, temperature=t)
