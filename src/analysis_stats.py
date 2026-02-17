import pandas as pd
import json

repo_path = "/mount/projekte50/projekte/semrel/Models/Name-Compounds/Thesis/Thesis"


input_file = f"{repo_path}/results/sentiment_testres_pnc_textonly_14.tsv"

df = pd.read_csv(input_file, sep="\t")

# columns: ['target', 'sentence', 'sentiment_label', 'sentiment_score', 'hate_label', 'hate_score', 'german_toxic_label_ml6','german_toxic_score_ml6', 'irony_label']
#{target1:{count:5, positive:2, negative:10, neutral:7, HATE:11, NON_HATE:3, toxic:11, non_toxic:3, LABEL_1:5, LABEL_0:0}}
stats = {}

for r in df.itertuples(index=False):
    if r.target not in stats.keys():
        stats[r.target] = {"count":1, "positive":0, "negative":0, "neutral":0, "HATE":0, "NON_HATE":0, "toxic":0, "non_toxic":0, "LABEL_1":0, "LABEL_0":0}
        stats[r.target][r.sentiment_label] += 1
        stats[r.target][r.hate_label] += 1
        stats[r.target][r.german_toxic_label_ml6] += 1
        stats[r.target][r.irony_label] += 1

    else:
        stats[r.target]["count"] += 1
        stats[r.target][r.sentiment_label] += 1
        stats[r.target][r.hate_label] += 1
        stats[r.target][r.german_toxic_label_ml6] += 1
        stats[r.target][r.irony_label] += 1


with open(f"{repo_path}/results/sentiment_nums_testres_pnc_textonly_14.json", 'w') as file:
    file.write(json.dumps(stats, indent=4)) 

