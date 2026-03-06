from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

device = "cpu"

model = AutoModelForCausalLM.from_pretrained(
    "DiscoResearch/Llama3-DiscoLeo-Instruct-8B-v0.1",
    torch_dtype="auto",
    device_map="auto"
)
model.to(device)

tokenizer = AutoTokenizer.from_pretrained("DiscoResearch/Llama3-DiscoLeo-Instruct-8B-v0.1")

prompt = "Bezieht sich die vorne genannte Person tatsächlich auf eine Person im Satz? Antworte nur Ja oder Nein. Plagiat-Giffey	@heuteshow Der machts wenigsten ehrlich, nicht wie Plagiat-Giffey oder Nichtskönner Kühnert - Lange und Konsorten."
messages = [
    {"role": "system", "content": "Du bist ein hilfreicher Assistent und überprüfst, ob sich Sätze auf den zu Beginn genannten Politiker beziehen. Antworte nur mit Ja oder Nein."},
    {"role": "user", "content": prompt}
]
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)
model_inputs = tokenizer([text], return_tensors="pt").to(device)

generated_ids = model.generate(
    model_inputs.input_ids,
    max_new_tokens=512
)
generated_ids = [
    output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
]

response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]

print(response)
