"""Synthetic SAP TM freight-order messages: the training data for TM-Copilot."""
import random

cities = ["Berlin", "Kaiserslautern", "Hamburg", "Bremen"]
carriers = ["DHL", "DB Schenker", "Kuehne+Nagel", "DSV"]
statuses = ["delivered", "in transit", "loaded", "planned"]
goods = ["electronics", "clothing", "furniture", "books"]

def generate_order_fields():
    """Return one random order message as a dictionary of fields."""
    order_id = random.randint(10000, 99999)
    quantity = random.randint(1, 30)
    origin, destination = random.sample(cities, 2)
    carrier = random.choice(carriers)
    status = random.choice(statuses)
    item = random.choice(goods)

    return {
        "Order ID": order_id,
        "Quantity": quantity,
        "Origin": origin,
        "Destination": destination,
        "Carrier": carrier,
        "Status": status,
        "Item": item
    }

def fields_to_message(fields):
    """Convert a dictionary of order fields to a single string message."""
    return " | ".join(f"{key}: {value}" for key, value in fields.items())

# Planner requests in different wordings and field orders, so the model learns
# the meaning of each value, not its position. {0[Name]} = fields["Name"].
REQUEST_TEMPLATES = [
    "Book {0[Quantity]} {0[Item]} from {0[Origin]} to {0[Destination]} with {0[Carrier]}, order {0[Order ID]}, status {0[Status]}.",
    "Hi, can you ship {0[Quantity]} units of {0[Item]} to {0[Destination]}? Pick-up in {0[Origin]}, carrier {0[Carrier]}. Ref {0[Order ID]}, currently {0[Status]}.",
    "Order {0[Order ID]}: {0[Carrier]} takes {0[Quantity]}x {0[Item]}, {0[Origin]} -> {0[Destination]} ({0[Status]}).",
    "Please create a freight order for {0[Item]} ({0[Quantity]} pieces). Route: {0[Origin]} to {0[Destination]}. Carrier: {0[Carrier]}. Order number {0[Order ID]}, status is {0[Status]}.",
    "{0[Carrier]} shipment {0[Order ID]} is {0[Status]}: {0[Quantity]} {0[Item]} going from {0[Origin]} to {0[Destination]}.",
    "Need {0[Quantity]} {0[Item]} delivered to {0[Destination]} from our {0[Origin]} warehouse. Use {0[Carrier]}. ID {0[Order ID]}, mark it as {0[Status]}.",
    "Update for order {0[Order ID]}: status {0[Status]}. {0[Quantity]} {0[Item]}, {0[Origin]} to {0[Destination]}, handled by {0[Carrier]}.",
    "Hallo, bitte {0[Quantity]} {0[Item]} von {0[Origin]} nach {0[Destination]} mit {0[Carrier]} schicken. Auftrag {0[Order ID]}, status {0[Status]}.",
]

# The last two templates are never used in training: they test whether the model
# understands wording it has not seen (incl. Deutsch), not just memorized patterns.
TRAIN_TEMPLATES = REQUEST_TEMPLATES[:6]
TEST_TEMPLATES = REQUEST_TEMPLATES[6:]

def fields_to_request(fields, templates=REQUEST_TEMPLATES):
    """Turn a dict of fields into a natural-language planner request."""
    template = random.choice(templates)
    return template.format(fields)

def generate_order_message():
    """Return one random order message, e.g. 'Order ID: 93810 | Quantity: 4 | Origin: Berlin | ...'."""
    
    return fields_to_message(generate_order_fields())


def build_dataset(n_messages=5000, seed=42):
    """Return n_messages order messages joined by newlines (same seed -> same text)."""
    random.seed(seed)
    return "\n".join(generate_order_message() for _ in range(n_messages))

def build_request_dataset(n, seed, templates):
    """Return n {"prompt": request, "completion": message} pairs (same seed -> same data)."""
    random.seed(seed)
    pairs = []
    for _ in range(n):
        fields = generate_order_fields()
        pairs.append({
            "prompt": fields_to_request(fields, templates),
            "completion": fields_to_message(fields)
        })
    return pairs
