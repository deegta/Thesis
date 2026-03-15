from transformers import pipeline


model_path = "cardiffnlp/twitter-xlm-roberta-base-sentiment"
sentiment_task = pipeline("sentiment-analysis", model=model_path, tokenizer=model_path)
result = sentiment_task("an kann ja von Bunga-Bunga-Silvio halten was man will, aber auch mit 86 Jahren hat er voll den Durchblick")

print(result)
