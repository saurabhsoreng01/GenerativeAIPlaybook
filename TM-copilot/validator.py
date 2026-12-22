"""Checks whether a (generated) order message is a valid SAP TM freight order."""
from data import cities, carriers, statuses, goods

EXPECTED_KEYS = ["Order ID", "Quantity", "Origin", "Destination", "Carrier", "Status", "Item"]


def parse_message(line):
    """Turn one order message into a dict of fields, or None if the template is broken."""
    parts = line.split(" | ")
    if len(parts) != 7:
        return None

    fields = {}
    for part in parts:
        pieces = part.split(": ")
        if len(pieces) != 2:
            return None
        key, value = pieces
        fields[key] = value
    return fields


def is_valid(line):
    """True if the message has the right template AND every field has a sensible value."""
    fields = parse_message(line)
    if fields is None:
        return False
    # a typo like "Destinatoin" would otherwise crash fields["Destination"] with a KeyError
    if list(fields.keys()) != EXPECTED_KEYS:
        return False

    if fields["Origin"] not in cities or fields["Destination"] not in cities:
        return False
    if fields["Origin"] == fields["Destination"]:
        return False
    if fields["Carrier"] not in carriers:
        return False
    if fields["Status"] not in statuses:
        return False
    if fields["Item"] not in goods:
        return False

    order_id = fields["Order ID"]
    if not (order_id.isdigit() and len(order_id) == 5):
        return False

    quantity = fields["Quantity"]
    if not quantity.isdigit():          # check BEFORE int(), otherwise int("4x") crashes
        return False
    if not (1 <= int(quantity) <= 30):
        return False

    return True


def validity_rate(text):
    """Share of complete lines in text that are valid (the last line is dropped: usually cut off)."""
    lines = text.split("\n")[:-1]
    if not lines:
        return 0.0
    return sum(is_valid(line) for line in lines) / len(lines)
