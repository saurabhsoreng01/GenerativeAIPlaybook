from data import build_dataset
from tokenizer import CharTokenizer

TEXT = build_dataset()
TOK = CharTokenizer(TEXT)


def test_vocab_size():
    assert TOK.vocab_size == 49              # 48 characters in the data + "?"


def test_roundtrip():
    line = TEXT.split("\n")[0]
    assert TOK.decode(TOK.encode(line)) == line


def test_unknown_char_becomes_question_mark():
    # "M" never appears in the data -> must not crash, becomes "?"
    assert TOK.decode(TOK.encode("Munich")) == "?unich"
