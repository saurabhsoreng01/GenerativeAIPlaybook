import pytest
from transformers import AutoTokenizer

from data import build_request_dataset, TRAIN_TEMPLATES, TEST_TEMPLATES, REQUEST_TEMPLATES
from order_llm import MODEL_ID, make_order_prompt
from validator import is_valid, parse_message


def test_every_completion_is_valid():
    # the "correct answers" we train on must pass our own validator
    pairs = build_request_dataset(n=200, seed=0, templates=REQUEST_TEMPLATES)
    assert all(is_valid(p["completion"]) for p in pairs)


def test_request_dataset_is_reproducible():
    # same seed -> same test set, so before/after numbers are comparable
    assert (build_request_dataset(50, seed=1, templates=TRAIN_TEMPLATES)
            == build_request_dataset(50, seed=1, templates=TRAIN_TEMPLATES))


def test_every_value_appears_in_request():
    # no impossible examples: the model can only copy what is actually in the text
    for p in build_request_dataset(n=200, seed=0, templates=REQUEST_TEMPLATES):
        fields = parse_message(p["completion"])
        for value in fields.values():
            assert value in p["prompt"]


def test_held_out_templates_never_in_training():
    # no data leakage: the test_unseen score only means something if this holds
    assert not set(TRAIN_TEMPLATES) & set(TEST_TEMPLATES)
    for p in build_request_dataset(n=500, seed=0, templates=TRAIN_TEMPLATES):
        assert not p["prompt"].startswith(("Update for order", "Hallo"))


@pytest.fixture(scope="module")
def tokenizer():
    return AutoTokenizer.from_pretrained(MODEL_ID)        # loaded once for all tests below


def test_order_prompt_format(tokenizer):
    # training and inference must use exactly this prompt (no train/serve mismatch)
    request = "Book 3 books from Berlin to Bremen with DHL, order 12345, status planned."
    prompt = make_order_prompt(request, tokenizer)
    assert request in prompt
    assert "Order ID: <5 digits>" in prompt                 # the format line from INSTRUCTION
    assert prompt.endswith("<think>\n\n</think>\n\n")       # thinking disabled
