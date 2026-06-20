import pandas as pd
import re

df = pd.read_csv('c:/Users/JAINAB/Downloads/NewPyFolder/Kaggles/comp4_NVIDIA/data/train.csv')

# 1. Inspect unit conversion
print("=== UNIT CONVERSION ===")
unit_rows = df[df['prompt'].str.contains('unit conversion|convert the following measurement', case=False, na=False)].head(3)
for idx, row in unit_rows.iterrows():
    print("PROMPT:")
    print(row['prompt'])
    print(f"ANSWER: {row['answer']}")
    print("-" * 40)

# 2. Inspect physics / gravity
print("\n=== PHYSICS / GRAVITY ===")
gravity_rows = df[df['prompt'].str.contains('gravitational constant|falling distance', case=False, na=False)].head(3)
for idx, row in gravity_rows.iterrows():
    print("PROMPT:")
    print(row['prompt'])
    print(f"ANSWER: {row['answer']}")
    print("-" * 40)

# 3. Inspect decryption
print("\n=== DECRYPTION ===")
decrypt_rows = df[df['prompt'].str.contains('encryption rules are used on text|decrypt the following text', case=False, na=False)].head(2)
for idx, row in decrypt_rows.iterrows():
    print("PROMPT:")
    print(row['prompt'])
    print(f"ANSWER: {row['answer']}")
    print("-" * 40)
