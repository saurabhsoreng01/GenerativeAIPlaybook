"""Synthetic SAP TM freight-order messages: the training data for TM-Copilot."""
import random

cities = ["Berlin", "Kaiserslautern", "Hamburg", "Bremen"]
carriers = ["DHL", "DB Schenker", "Kuehne+Nagel", "DSV"]
statuses = ["delivered", "in transit", "loaded", "planned"]
goods = ["electronics", "clothing", "furniture", "books"]

def generate_order_message():
    """Return one random order message, e.g. 'Order ID: 93810 | Quantity: 4 | Origin: Berlin | ...'."""
    order_id = random.randint(10000, 99999)
    quantity = random.randint(1, 30)
    origin, destination = random.sample(cities, 2)
    carrier = random.choice(carriers)
    status = random.choice(statuses)
    item = random.choice(goods)

    message = f"Order ID: {order_id} | Quantity: {quantity} | Origin: {origin} | Destination: {destination} | Carrier: {carrier} | Status: {status} | Item: {item}"

    return message


def build_dataset(n_messages=5000, seed=42):
    """Return n_messages order messages joined by newlines (same seed -> same text)."""
    random.seed(seed)
    return "\n".join(generate_order_message() for _ in range(n_messages))
