from datasets import load_dataset

# Info to self: huggingface token already set in system using export HUGGINGFACE_HUB_TOKEN
# dataset includes train dev test
ds = load_dataset("Alienmaster/SB10k")

for i in range(5):
    print(ds["train"][i])