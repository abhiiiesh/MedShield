import json
from pathlib import Path

notebook_path = Path("submission_notebook.ipynb")
with open(notebook_path, encoding="utf-8") as f:
    nb = json.load(f)

for idx, cell in enumerate(nb["cells"]):
    print(f"=== CELL {idx+1} ({cell['cell_type'].upper()}) ===")
    print("".join(cell["source"]))
    print("\n" + "="*50 + "\n")
