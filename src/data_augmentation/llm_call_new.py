from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

results_path = "/mount/projekte50/projekte/semrel/Models/Name-Compounds/Thesis/Thesis/results"

model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-3.1-70B-Instruct",
    torch_dtype=torch.bfloat16,
    device_map="auto"
)

tokenizer = AutoTokenizer.from_pretrained(
    "meta-llama/Llama-3.1-70B-Instruct",
    padding_side='left'
)
tokenizer.pad_token = tokenizer.eos_token

SYSTEM_PROMPT = """Du bist ein strikter Klassifikator für deutsche Nominalkomposita.

Eingabe: Ein einzelnes Token (Wort, Hashtag, Handle, Kompositum).
Aufgabe: Entscheide, ob das Token ein Determinativkompositum ist, dessen ZWEITER BESTANDTEIL (Grundwort) ein Personname ist.

NUR AKZEPTIEREN wenn:
- das Token aus mindestens zwei Bestandteilen besteht
- der ZWEITE Bestandteil (Grundwort/Head) ein Personen-Nachname ist
- Beispiele: "Lügen-Merz" ✓, "Cum-Ex-Scholz" ✓, "Flüchtlings-Merkel" ✓

ABLEHNEN wenn:
- das Grundwort kein Personenname ist ("Merkel-Raute" → Grundwort "Raute" ✗)
- kein Kompositum ("Aufmerksamkeitsspanne", "jensscholz", "einfach_Susanne")
- zufällige Zeichen, Zahlen, Base64-Muster

AUSGABE (nur diese eine Zeile):
is_noun_compound: <ja|nein>"""

input_file = f"{results_path}/regexFilter_namesSplit_14_targets.txt"
output_file = f"{results_path}/llmCall_namesSplit_14_llama70b.txt"
batch_size = 8


def classify_batch(prompts):
    batch_texts = []
    for prompt in prompts:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ]
        text = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        batch_texts.append(text)

    model_inputs = tokenizer(
        batch_texts,
        return_tensors="pt",
        padding=True,
        truncation=True,
        max_length=512
    ).to(model.device)

    with torch.no_grad():
        generated_ids = model.generate(
            model_inputs.input_ids,
            attention_mask=model_inputs.attention_mask,
            max_new_tokens=10,  # Only needs to output one short line
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id
        )

    input_len = model_inputs.input_ids.shape[1]
    outputs = [
        tokenizer.decode(ids[input_len:], skip_special_tokens=True).strip()
        for ids in generated_ids
    ]
    return outputs


def is_noun_compound(response: str) -> bool:
    for line in response.split("\n"):
        if line.startswith("is_noun_compound"):
            return line.split(":", 1)[1].strip() == "ja"
    return False


with open(input_file, "r", encoding="utf-8") as f:
    targets = [line.strip() for line in f if line.strip()]

print(f"Total targets: {len(targets)}", flush=True)

with open(output_file, "w", encoding="utf-8") as f_out:
    for i in range(0, len(targets), batch_size):
        print(f"Processing batch {i//batch_size + 1} / {(len(targets) + batch_size - 1)//batch_size}", flush=True)
        batch = targets[i:i+batch_size]
        responses = classify_batch(batch)

        for target, response in zip(batch, responses):
            if is_noun_compound(response):
                f_out.write(target + "\n")
                print(target, flush=True)