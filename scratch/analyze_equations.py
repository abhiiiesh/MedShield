import pandas as pd
import re

df = pd.read_csv('c:/Users/JAINAB/Downloads/NewPyFolder/Kaggles/comp4_NVIDIA/data/train.csv')

# Filter for equation rows
eq_rows = df[df['prompt'].str.contains("transformation rules is applied to equations|symbolic transformation rules applied to equations", case=False, na=False)]
print(f"Total equation rows: {len(eq_rows)}")

# Group by prompt patterns or inspect a variety of them
for idx, row in eq_rows.head(25).iterrows():
    print(f"=== ROW {idx} ===")
    print(row['prompt'].strip())
    print(f"ANSWER: {row['answer']}")
    print("-" * 50)
