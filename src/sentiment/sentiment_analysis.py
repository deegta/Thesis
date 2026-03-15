import pandas as pd
from transformers import pipeline
from tqdm import tqdm


repo_path = "/mount/projekte50/projekte/semrel/Models/Name-Compounds/Thesis/Thesis"

#load file and put into pandas df
input_file = f"{repo_path}/results/testres_pnc_textonly_14.tsv"

df = pd.read_csv(
    input_file,
    sep="\t",
    header=None,
    names=["target", "sentence"]
)

# Remove possible NaNs
df = df.dropna(subset=["sentence"]).reset_index(drop=True)

# load models
print("Loading sentiment model...")
sentiment_model = pipeline(
    "sentiment-analysis",
    model="oliverguhr/german-sentiment-bert"
)

print("Loading hate model...")
hate_model = pipeline(
    "text-classification",
    model="Hate-speech-CNERG/dehatebert-mono-german"
)

print("Loading ml6team German toxic model...")
german_toxic = pipeline(
    "text-classification",
    model="ml6team/distilbert-base-german-cased-toxic-comments",
    tokenizer="ml6team/distilbert-base-german-cased-toxic-comments"
)

print("Loading German irony detector...")
irony_model = pipeline(
    "text-classification",
    model="JacobSKN/german-irony-detector",
    tokenizer="JacobSKN/german-irony-detector"
)


## Run models

# Sentiment
print("Running sentiment analysis...")
sentiment_results = []

for text in tqdm(df["sentence"].tolist()):
    try:
        result = sentiment_model(text[:512])[0]
        sentiment_results.append((result["label"], result["score"]))
    except Exception:
        sentiment_results.append(("ERROR", 0.0))

df["sentiment_label"] = [r[0] for r in sentiment_results]
df["sentiment_score"] = [r[1] for r in sentiment_results]


# Hate
results = []
for text in tqdm(df["sentence"].tolist()):
    result = hate_model(text[:512])[0]
    results.append((result["label"], result["score"]))

df["hate_label"] = [r[0] for r in results]
df["hate_score"] = [r[1] for r in results]


# Toxicity
labels = []
scores = []

print("Running German toxic classification on sentences...")
for text in tqdm(df["sentence"].tolist()):
    res = german_toxic(text[:512])[0]
    labels.append(res["label"])
    scores.append(res["score"])

df["german_toxic_label_ml6"] = labels
df["german_toxic_score_ml6"] = scores


# Irony
irony_labels = []

print("Running irony detection...")
for text in tqdm(df["sentence"].tolist()):
    try:
        result = irony_model(text[:512])[0]
        irony_labels.append(result["label"])
    except Exception:
        irony_labels.append("ERROR")

df["irony_label"] = irony_labels


# Save results
output_file = f"{repo_path}/results/sentiment_testres_pnc_textonly_14.tsv"
df.to_csv(output_file, sep="\t", index=False)

print(f"Done. Saved to {output_file}")
