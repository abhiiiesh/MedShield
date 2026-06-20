import json
import re
from pathlib import Path

script_path = Path(r"c:\Users\JAINAB\Downloads\NewPyFolder\Kaggles\comp4_NVIDIA\src\train.py")
notebook_path = Path(r"c:\Users\JAINAB\Downloads\NewPyFolder\Kaggles\comp4_NVIDIA\notebooks\baseline_training.ipynb")

# 1. Read generate_cot from train.py
with open(script_path, "r", encoding="utf-8") as f:
    script_content = f.read()

# Match from 'def generate_cot' up to the next top-level def or main logic
# Let's search for def generate_cot(...) -> str:
match = re.search(r"def generate_cot\(.*?\) -> str:.*?(?=\ndef format_prompt)", script_content, re.DOTALL)
if not match:
    raise ValueError("Could not find generate_cot or format_prompt in train.py!")

generate_cot_code = match.group(0).strip()
# Convert to notebook cell lines format (list of strings ending with \n)
new_lines = [line + "\n" for line in generate_cot_code.split("\n")]
# Make sure the last line has \n
if new_lines and not new_lines[-1].endswith("\n"):
    new_lines[-1] += "\n"

# 2. Load and update the notebook
with open(notebook_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

updated = False
for cell in nb["cells"]:
    if cell["cell_type"] == "code":
        source_str = "".join(cell["source"])
        if "def generate_cot(" in source_str:
            # We want to replace the definition in the cell source
            # Let's locate the generate_cot definition and replace it
            cell_source = cell["source"]
            start_idx = -1
            end_idx = -1
            for i, line in enumerate(cell_source):
                if "def generate_cot(" in line:
                    start_idx = i
                if start_idx != -1 and "def format_prompt(" in line:
                    end_idx = i
                    break
            
            if start_idx != -1 and end_idx != -1:
                print(f"Syncing generate_cot in notebook cell (lines {start_idx} to {end_idx})...")
                cell["source"] = cell_source[:start_idx] + new_lines + ["\n"] + cell_source[end_idx:]
                updated = True
                break

if updated:
    with open(notebook_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    print("Successfully synchronized baseline_training.ipynb with train.py!")
else:
    print("Could not find the generate_cot function in the notebook cells to replace.")
