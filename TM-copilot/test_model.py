import math

import torch

from model import GPT, GPTConfig, Head, generate

CONFIG = GPTConfig(vocab_size=49)


def make_model():
    torch.manual_seed(0)
    return GPT(CONFIG)                         # CPU: tests must run anywhere


def test_parameter_count():
    assert sum(p.numel() for p in make_model().parameters()) == 209_713


def test_shapes_and_optional_loss():
    model = make_model()
    idx = torch.randint(0, 49, (2, 10))
    logits, loss = model(idx)
    assert logits.shape == (2, 10, 49)
    assert loss is None                        # no targets -> no loss, same return shape


def test_untrained_loss_is_near_random_guessing():
    model = make_model()
    idx = torch.randint(0, 49, (4, 64))
    _, loss = model(idx, idx)
    assert abs(loss.item() - math.log(49)) < 0.5     # ln(49) = 3.89


def test_causal_mask_no_peeking():
    # changing a FUTURE token must not change the predictions for earlier positions
    model = make_model().eval()
    idx = torch.randint(0, 49, (1, 20))
    changed = idx.clone()
    changed[0, 15] = (idx[0, 15] + 1) % 49
    a, _ = model(idx)
    b, _ = model(changed)
    assert torch.allclose(a[:, :15], b[:, :15])         # positions 0-14 untouched
    assert not torch.allclose(a[:, 15:], b[:, 15:])     # position 15 onwards does see it


def test_mask_is_buffer_not_parameter():
    head = Head(CONFIG, head_size=16)
    assert sum(p.numel() for p in head.parameters()) == 3 * 64 * 16
    assert "tril" in dict(head.named_buffers())


def test_generate_adds_tokens_and_keeps_train_mode():
    model = make_model()
    out = generate(model, torch.zeros((1, 1), dtype=torch.long), max_new_tokens=100, config=CONFIG)
    assert out.shape == (1, 101)               # longer than context_length -> cropping works
    assert model.training                      # generate switches back to train mode
