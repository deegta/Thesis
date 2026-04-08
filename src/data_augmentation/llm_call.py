from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

results_path = "/mount/projekte50/projekte/semrel/Models/Name-Compounds/Thesis/Thesis/results"

device = "cpu"

model_name = "DiscoResearch/Llama3-DiscoLeo-Instruct-8B-v0.1"

model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)
model.to(device)

tokenizer = AutoTokenizer.from_pretrained(model_name)


SYSTEM_PROMPT = """Du bist ein Assistent für Entity Linking und Klassifikation.
Eingabe: Begriff: ein einzelnes Wort, Kompositum, Spitzname oder Hashtag
Deine Aufgabe ist es zu bestimmen, ob der Begriff sich auf eine reale Person bezieht und falls ja, ob diese Person ein politischer Akteur ist.

Gehe strikt nach folgenden Schritten vor:

1. Analyse des Begriffs:
   - Erkenne, ob es sich um ein Kompositum, einen Spitznamen, ein Alias oder eine informelle Bezeichnung handelt.
   - Zerlege den Begriff, wenn sinnvoll, in seine Bestandteile.

2. Strenge Matching-Regel (WICHTIG):
   - Eine Person darf NUR dann identifiziert werden, wenn ihr Name oder ein eindeutiger Namensbestandteil im Begriff selbst vorkommt.

   - Erlaubt sind:
     - Vorname (z. B. "Luisa")
     - Nachname (z. B. "Scholz")
     - klar erkennbare Namensvarianten oder sehr bekannte Kurzformen

   - WICHTIG:
     - Auch wenn der Begriff erweitert, verändert oder negativ konnotiert ist
       (z. B. durch Präfixe, Suffixe, politische Schlagwörter oder Spottbegriffe),
       gilt die Matching-Regel weiterhin.

     - Beispiele:
       - "Cum-Ex-Scholz" → enthält "Scholz" → Person muss identifiziert werden
       - "Lügen-Merz" → enthält "Merz" → Person muss identifiziert werden

   - NICHT erlaubt:
     - reine Assoziationen ohne Namensbezug
     - thematische oder inhaltliche Nähe ohne Namensüberschneidung

3. Identifikation möglicher Referenzen:
   - Bestimme, ob sich der Begriff wahrscheinlich auf eine reale Person bezieht.
   - Wenn die Matching-Regel NICHT erfüllt ist:
     → refers_to_person = nein
   - Falls mehrere Kandidaten möglich sind:
     → markiere als "unsicher"

5. Klassifikation:
   - Entscheide, ob die identifizierte Person ein politischer Akteur ist.
   - Als politische Akteure gelten:
      - Politiker
      - Umweltaktivisten
      - Lobbyisten
      - Personen mit sonstigem politischen Bezug

6. Umgang mit Unsicherheit:
   - Wenn der Begriff mehrdeutig, nischig oder unbekannt ist, NICHT raten.
   - Verwende "unsicher", wenn die Evidenz nicht ausreicht.

Ausgabeformat (streng einhalten):

refers_to_person: <ja|nein|unsicher>
person: <vollständiger Name oder "keine">
political_actor: <ja|nein|unsicher>
confidence: <niedrig|mittel|hoch>
explanation: <kurze, schrittweise Begründung>

Zusätzliche Regeln:
- Wenn kein Namensbestandteil im Begriff enthalten ist → KEINE Person zuordnen.
- Keine erfundenen Identitäten.
- Keine unbegründeten Annahmen.
- Im Zweifel immer "unsicher" verwenden.
- Begründungen kurz und sachlich halten.
"""


def classify_instance(user_prompt: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt}
    ]

    text = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    model_inputs = tokenizer([text], return_tensors="pt").to(device)

    with torch.no_grad():
        generated_ids = model.generate(
            model_inputs.input_ids,
            max_new_tokens=256
        )

    generated_ids = [
        output_ids[len(input_ids):]
        for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
    ]

    response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
    return response.strip()


def is_person(response: str) -> bool:
    for line in response.split("\n"):
        if line.startswith("refers_to_person"):
            return line.split(":", 1)[1].strip() == "ja"
    return False


# --- FILES ---
input_file = f"{results_path}/testres_namessplit_textonly_23_filtered.tsv_targets.txt"          # one target per line
output_file = f"{results_path}/llm.txt"


# --- PROCESS ---
with open(input_file, "r", encoding="utf-8") as f_in, \
     open(output_file, "w", encoding="utf-8") as f_out:

    for line in f_in:
        target = line.strip()
        if not target:
            continue

        response = classify_instance(target)

        if is_person(response):
            f_out.write(target + "\n")