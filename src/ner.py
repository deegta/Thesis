import json
import spacy

def data_preprocessing(data):
    first_el = data["5984073"]["text"]["text"]
    random_el = data["5981402"]["text"]["text"]
    all_text = ""
    limit = 0
    for key in data:
       #print(key)
        all_text += f" {data[key]['text']['text']}"
        limit +=1
        if limit == 30:
            break

    all_text += "Angela Merkel, Barack Obama"
    return all_text

def run_ner(input_text):
    nlp = spacy.load("de_core_news_sm")
    doc = nlp(input_text)
    #print(doc.text)
    for ent in doc.ents:
        if ent.label_ == "PER":
            print(ent.text, ent.start_char, ent.end_char, ent.label_)



if __name__=="__main__":
    with open('taz_2024-01.json', 'r', encoding='utf-8') as file:
        data = json.load(file)
        all_text = data_preprocessing(data)
        test_str = "This is a test about Angela Merkel und Tore-Klose."
        run_ner(all_text)