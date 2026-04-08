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

prompt = "BlackRockMerz	@_FriedrichMerz #BlackRockMerz freut sich in 1. Linie über die massive Asche die Blackrock mit dem Gemetzel macht. Nichts Neues bei der Maskenschlepper-Partei. Und erinnert sich noch jemand an die 'Deutsche Leitkultur'. Solche Entgleisungen ebneten den Weg für die AfD. Die Dummen feiern ihn."
messages = [
    {"role": "system", "content": """Du bist ein Assistent für Entity Linking und Klassifikation.

Eingabe:
- Begriff: ein einzelnes Wort, Kompositum, Spitzname oder Hashtag
- Kontextsatz: ein Satz, in dem der Begriff vorkommt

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

3. Nutzung des Kontexts (untergeordnet zur Matching-Regel):
   - Verwende den Kontextsatz ausschließlich zur:
     - Disambiguierung (welche Person genau gemeint ist)
     - Bestätigung der Referenz
     - Einordnung (z. B. politischer Kontext)
   - Der Kontextsatz darf NICHT verwendet werden, um eine Person zu identifizieren, wenn kein Namensbestandteil im Begriff enthalten ist.
   - Wenn der Kontext eine Person nahelegt, aber die Matching-Regel verletzt wird:
     → refers_to_person = nein

4. Identifikation möglicher Referenzen:
   - Bestimme, ob sich der Begriff wahrscheinlich auf eine reale Person bezieht.
   - Wenn die Matching-Regel NICHT erfüllt ist:
     → refers_to_person = nein
   - Wenn sie erfüllt ist:
     → nenne die wahrscheinlichste Person unter Berücksichtigung des Kontextsatzes
   - Falls mehrere Kandidaten möglich sind:
     → markiere als "unsicher"

5. Klassifikation:
   - Entscheide, ob die identifizierte Person ein politischer Akteur ist.
   - Als politische Akteure gelten:
     - gewählte Amtsträger
     - Kandidaten für politische Ämter
     - politische Aktivisten
     - öffentliche Personen, die primär an politischen Debatten beteiligt sind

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
- Kontext darf die Matching-Regel NICHT überschreiben.
- Keine erfundenen Identitäten.
- Keine unbegründeten Annahmen.
- Im Zweifel immer "unsicher" verwenden.
- Begründungen kurz und sachlich halten."""},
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
