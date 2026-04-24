from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

results_path = "/mount/projekte50/projekte/semrel/Models/Name-Compounds/Thesis/Thesis/results"

model = AutoModelForCausalLM.from_pretrained(
    "DiscoResearch/Llama3-DiscoLeo-Instruct-8B-v0.1",
    torch_dtype="auto",
    device_map="cuda:0"
)

tokenizer = AutoTokenizer.from_pretrained("DiscoResearch/Llama3-DiscoLeo-Instruct-8B-v0.1", padding_side='left')
tokenizer.pad_token = tokenizer.eos_token

SYSTEM_PROMPT = """Du bist ein strikter Klassifikator für politische Spitznamen und Namenskomposita.

Eingabe: Ein einzelnes Token (Wort, Hashtag, Handle, Kompositum).
Aufgabe: Bestimme, ob das Token ein bewusst gebildetes Kompositum oder einen Spitznamen darstellt,
der sich auf eine real existierende politische Person bezieht.

SOFORTIGE ABLEHNUNG wenn:
- zufällige Zeichen/Zahlen/Base64-Muster ("IeFv1IRxxi")
- gewöhnliche deutsche Wörter ohne Eigennamen ("Aufmerksamkeitsspanne", "Betreuungslücke")
- reine Vornamen oder generische Handles ("einfach_Susanne", "Heike_Koblenz", "dirtysimone")
- unveränderte bürgerliche Namen als Handle ("jensscholz", "gabrielefischer") — kein Kompositum
- zufällige Namensähnlichkeit in Usernamen ("michnat_merkel" → kein Kompositum)

NUR AKZEPTIEREN wenn:
- ein eindeutiger Nachname einer bekannten politischen Person steckt im Kompositum oder Spitznamen
- das Token eine bewusste Wertung/Modifikation enthält, nicht nur ein Name oder Handle ist
- Beispiele: "Lügen-Merz", "Cum-Ex-Scholz", "Flüchtlings-Merkel", "CumexOlaf"

AUSGABE:
refers_to_person: <ja|nein|unsicher>
person: <Vollständiger Name oder "keine">
political_actor: <ja|nein|unsicher>
confidence: <niedrig|mittel|hoch>
explanation: <ein Satz>"""

input_file = f"{results_path}/regexFilter_namesSplit_14_targets.txt"
output_file = f"{results_path}/llmCall_namesSplit_14.txt"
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