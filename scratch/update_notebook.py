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
            if 'target_modules=["in_proj", "out_proj", "up_proj", "down_proj", "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj"]' in line or 'target_modules=["in_proj", "out_proj", "up_proj", "down_proj", "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj"]' in line.replace(" ", ""):
                print("Replacing target_modules in cell source...")
                line = line.replace(
                    'target_modules=["in_proj", "out_proj", "up_proj", "down_proj", "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj"]',
                    'target_modules=["in_proj", "out_proj", "q_proj", "v_proj"]'
                )
                updated = True
            new_source.append(line)
        cell["source"] = new_source

if updated:
    with open(notebook_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    print("Successfully updated baseline_training.ipynb!")
else:
    print("Could not find the target modules line to replace.")
