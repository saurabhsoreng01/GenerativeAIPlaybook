"""Train TM-Copilot end to end:  python train.py

Builds the dataset, trains the GPT, saves it to tm_copilot.pt and reports
the share of valid generated orders per temperature.
"""
import torch

from data import build_dataset
from model import GPT, GPTConfig, generate
from tokenizer import CharTokenizer
from validator import validity_rate


def get_batch(data, config, device):
    """Random (x, y) batch; y is x shifted one character to the right."""
    ix = torch.randint(len(data) - config.context_length, (config.batch_size,))
    x = torch.stack([data[i:i + config.context_length] for i in ix])
    y = torch.stack([data[i + 1:i + config.context_length + 1] for i in ix])
    return x.to(device), y.to(device)


@torch.no_grad()
def estimate_loss(model, splits, config, device, eval_iters=50):
    """Average loss over eval_iters batches for each split, e.g. {'train': 0.21, 'val': 0.20}."""
    model.eval()
    out = {}
    for name, data in splits.items():
        losses = [model(*get_batch(data, config, device))[1].item() for _ in range(eval_iters)]
        out[name] = sum(losses) / len(losses)
    model.train()
    return out


def train(max_iters=2000, eval_interval=200, seed=42):
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    text = build_dataset()
    tokenizer = CharTokenizer(text)
    config = GPTConfig(vocab_size=tokenizer.vocab_size)

    data = torch.tensor(tokenizer.encode(text), dtype=torch.long)
    n = int(0.9 * len(data))
    splits = {"train": data[:n], "val": data[n:]}

    torch.manual_seed(seed)
    model = GPT(config).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=config.learning_rate)

    for step in range(max_iters):
        if step % eval_interval == 0:
            losses = estimate_loss(model, splits, config, device)
            print(f"step {step:4d} | train {losses['train']:.4f} | val {losses['val']:.4f}")
        xb, yb = get_batch(splits["train"], config, device)
        _, loss = model(xb, yb)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

    losses = estimate_loss(model, splits, config, device)
    print(f"final     | train {losses['train']:.4f} | val {losses['val']:.4f}")
    return model, tokenizer, config, device


if __name__ == "__main__":       # only runs with `python train.py`, not on import
    model, tokenizer, config, device = train()
    torch.save({"model": model.state_dict(), "config": config, "chars": tokenizer.chars}, "tm_copilot.pt")
    print("saved tm_copilot.pt")

    start = torch.tensor([tokenizer.encode("Order ID: ")], dtype=torch.long, device=device)
    for t in [0.5, 1.0, 2.0]:
        torch.manual_seed(0)
        out = generate(model, start, max_new_tokens=5000, config=config, temperature=t)
        rate = validity_rate(tokenizer.decode(out[0].tolist()))
        print(f"temperature {t}: {100 * rate:.1f}% valid")
