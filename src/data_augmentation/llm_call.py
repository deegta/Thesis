from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

results_path = "/mount/projekte50/projekte/semrel/Models/Name-Compounds/Thesis/Thesis/results"

model = AutoModelForCausalLM.from_pretrained(
    "DiscoResearch/Llama3-DiscoLeo-Instruct-8B-v0.1",
    torch_dtype="auto",
    device_map="cuda:0"
)

tokenizer = AutoTokenizer.from_pretrained("DiscoResearch/Llama3-DiscoLeo-Instruct-8B-v0.1")
tokenizer.pad_token = tokenizer.eos_token

SYSTEM_PROMPT = """Du bist ein Assistent für Entity Linking und Klassifikation.

Eingabe: Ein einzelnes Wort, Kompositum, Spitzname oder Hashtag.
Aufgabe: Bestimme, ob der Begriff eine reale Person bezeichnet und ob diese ein politischer Akteur ist.

MATCHING-REGEL (strikt):
Eine Person darf NUR identifiziert werden, wenn ihr Name oder ein eindeutiger Namensbestandteil im Begriff vorkommt.
- Erlaubt: Vorname, Nachname, bekannte Kurzformen (z.B. "Cum-Ex-Scholz" → Scholz, "Lügen-Merz" → Merz)
- Nicht erlaubt: reine Assoziationen oder thematische Nähe ohne Namensbezug

KLASSIFIKATION:
Politische Akteure: Politiker, Umweltaktivisten, Lobbyisten, Personen mit politischem Bezug.

UNSICHERHEIT: Bei mehrdeutigen Begriffen NICHT raten → "unsicher".

AUSGABE:
refers_to_person: <ja|nein|unsicher>
person: <Name oder "keine">
political_actor: <ja|nein|unsicher>
confidence: <niedrig|mittel|hoch>
explanation: <ein Satz>"""

input_file = f"{results_path}/short_llm_targets.txt"
output_file = f"{results_path}/llm_short.txt"
batch_size = 16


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
    ).to("cuda:0")

    with torch.no_grad():
        generated_ids = model.generate(
            model_inputs.input_ids,
            attention_mask=model_inputs.attention_mask,
            max_new_tokens=64,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id
        )

    input_len = model_inputs.input_ids.shape[1]
    outputs = [
        tokenizer.decode(ids[input_len:], skip_special_tokens=True).strip()
        for ids in generated_ids
    ]
    return outputs


def is_person(response: str) -> bool:
    for line in response.split("\n"):
        if line.startswith("refers_to_person"):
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
            if is_person(response):
                f_out.write(target + "\n")
                print(target, flush=True)