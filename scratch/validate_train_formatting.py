import sys
from pathlib import Path
import pandas as pd

# Add src folder to python path
sys.path.append(str(Path(r"C:\Users\JAINAB\Downloads\NewPyFolder\Kaggles\comp4_NVIDIA\src")))

from train import format_prompt, generate_cot

# Load train.csv and test first few rows
train_csv_path = r"C:\Users\JAINAB\Downloads\NewPyFolder\Kaggles\comp4_NVIDIA\data\train.csv"
print(f"Loading sample from {train_csv_path}...")
df = pd.read_csv(train_csv_path).head(5)

print("\nFormatting with concise=True (default):")
for idx, row in df.iterrows():
    res = format_prompt(row, concise=True)
    print(f"\n--- Row {idx} ---")
    print(res["text"])

print("\nFormatting with concise=False:")
for idx, row in df.iterrows():
    res = format_prompt(row, concise=False)
    print(f"\n--- Row {idx} ---")
    print(res["text"])
