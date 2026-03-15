from transformers import pipeline

classifier = pipeline(
    "text-classification",
    model="jagoldz/gahd"
)

result = classifier("Ich hasse Ausländer")

print(result)
