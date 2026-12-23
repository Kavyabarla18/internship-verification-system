import sys, pandas as pd
from datasets import Dataset
from transformers import AutoModelForSequenceClassification, AutoTokenizer, Trainer, TrainingArguments

name = "google/muril-base-cased"  # multilingual model for Indian languages
df = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "data/sample.csv").dropna()
tok = AutoTokenizer.from_pretrained(name)
data = Dataset.from_pandas(df, preserve_index=False).map(
    lambda x: tok(x["text"], truncation=True, max_length=256, padding="max_length"), batched=True)
data = data.train_test_split(test_size=0.25, seed=42)
model = AutoModelForSequenceClassification.from_pretrained(name, num_labels=2)
trainer = Trainer(model=model, train_dataset=data["train"], eval_dataset=data["test"],
                  args=TrainingArguments("models/checkpoints", num_train_epochs=3,
                                         per_device_train_batch_size=8, learning_rate=2e-5))
trainer.train()
print(trainer.evaluate())
model.save_pretrained("models/muril")
tok.save_pretrained("models/muril")
