"""Prompting a pretrained LLM to turn planner requests into TM order messages (release R2)."""
import torch

MODEL_ID = "Qwen/Qwen3-0.6B"

INSTRUCTION = """Convert the planner request into a TM freight order message.
Use exactly this format, on one line:
Order ID: <5 digits> | Quantity: <number> | Origin: <city> | Destination: <city> | Carrier: <carrier> | Status: <status> | Item: <item>
Output only the message.

Request:
{request}"""

def generate_order(model, tokenizer, request, max_new_tokens=80):
    """Return the model's order message for one planner request (greedy decoding)."""
    prompt = make_order_prompt(request, tokenizer)
    inputs = tokenizer(prompt, return_tensors="pt", add_special_tokens=False).to(model.device)
    model.eval()
    with torch.inference_mode():
        output = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False,
                                pad_token_id=tokenizer.pad_token_id)[0]
    new_tokens = output[inputs["input_ids"].shape[1]:]     # only the answer, not the prompt
    return tokenizer.decode(new_tokens, skip_special_tokens=True).strip()

def make_order_prompt(request, tokenizer):
    """Return the chat-formatted prompt for one planner request."""
    return tokenizer.apply_chat_template(
        [{"role": "user", "content": INSTRUCTION.format(request=request)}],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )
