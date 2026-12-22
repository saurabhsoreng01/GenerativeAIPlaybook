import random

import pytest

from data import build_dataset, generate_order_message
from validator import is_valid, parse_message, validity_rate

GOOD = ("Order ID: 93810 | Quantity: 4 | Origin: Berlin | Destination: Hamburg | "
        "Carrier: Kuehne+Nagel | Status: in transit | Item: clothing")


def test_parse_good_message():
    fields = parse_message(GOOD)
    assert fields["Origin"] == "Berlin"
    assert fields["Quantity"] == "4"          # values stay strings
    assert len(fields) == 7


@pytest.mark.parametrize("line", [
    "hello",
    "Order ID: 94400 Quantity: 5 | Origin: BremCarmesla",   # real temperature-2.0 output
    "",
])
def test_parse_broken_template_returns_none(line):
    assert parse_message(line) is None


def test_good_message_is_valid():
    assert is_valid(GOOD)


# one bad case per rule: each line breaks exactly one thing
@pytest.mark.parametrize("old, new", [
    ("Berlin", "Munich"),                     # unknown city
    ("Hamburg", "Berlin"),                    # same city twice
    ("Kuehne+Nagel", "DBer Schenker"),        # unknown carrier (real model output)
    ("in transit", "lost"),                   # unknown status
    ("clothing", "cars"),                     # unknown item
    ("93810", "44"),                          # Order ID too short (real model output)
    ("93810", "9381x"),                       # Order ID not a number
    ("Quantity: 4", "Quantity: 99"),          # quantity too big
    ("Quantity: 4", "Quantity: 0"),           # quantity too small
    ("Quantity: 4", "Quantity: 4x"),          # quantity not a number (must not crash)
])
def test_each_rule_rejects(old, new):
    assert not is_valid(GOOD.replace(old, new))


def test_typo_in_field_name_does_not_crash():
    # regression test: this used to raise KeyError: 'Destination'
    assert not is_valid(GOOD.replace("Destination", "Destinatoin"))


def test_generator_only_makes_valid_messages():
    # the data generator and the validator must agree with each other
    random.seed(0)
    assert all(is_valid(generate_order_message()) for _ in range(1000))


def test_validity_rate_drops_cut_off_last_line():
    text = GOOD + "\n" + GOOD + "\nOrder ID: 4"
    assert validity_rate(text) == 1.0


def test_dataset_is_reproducible():
    assert build_dataset(100, seed=1) == build_dataset(100, seed=1)
