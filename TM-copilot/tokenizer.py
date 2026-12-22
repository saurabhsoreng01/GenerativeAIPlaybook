"""Character-level tokenizer with an unknown-character fallback."""


class CharTokenizer:
    """Maps each character to an ID. Characters not seen in training become '?'."""

    def __init__(self, text):
        self.unk = "?"
        self.chars = sorted(set(text) | {self.unk})
        self.vocab_size = len(self.chars)
        self.char_to_id = {ch: i for i, ch in enumerate(self.chars)}
        self.id_to_char = {i: ch for i, ch in enumerate(self.chars)}
        # [ ] on purpose: crash loudly if "?" is missing
        self.unk_id = self.char_to_id[self.unk]

    def encode(self, s):
        return [self.char_to_id.get(ch, self.unk_id) for ch in s]

    def decode(self, ids):
        return "".join(self.id_to_char[i] for i in ids)
