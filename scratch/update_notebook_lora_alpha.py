import json
from pathlib import Path

notebook_path = Path(r"c:\Users\JAINAB\Downloads\NewPyFolder\Kaggles\comp4_NVIDIA\notebooks\baseline_training.ipynb")

with open(notebook_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

updated = False
for cell in nb["cells"]:
    if cell["cell_type"] == "code":
        new_source = []
        for line in cell["source"]:
            if "lora_alpha=16" in line or "lora_alpha = 16" in line:
                print(f"Replacing lora_alpha in line: {line.strip()}")
                line = line.replace("lora_alpha=16", "lora_alpha=32").replace("lora_alpha = 16", "lora_alpha = 32")
                updated = True
            new_source.append(line)
        cell["source"] = new_source

if updated:
    with open(notebook_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    print("Successfully updated lora_alpha in baseline_training.ipynb!")
else:
    print("Could not find lora_alpha line to replace in the notebook.")
