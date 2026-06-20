import json
from pathlib import Path

notebook_path = Path(r"c:\Users\JAINAB\Downloads\NewPyFolder\Kaggles\comp4_NVIDIA\notebooks\baseline_training.ipynb")

with open(notebook_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

# The first code cell is at index 2
cell = nb["cells"][2]
assert cell["cell_type"] == "code"

# Prepend the GPU check code to the cell source list
gpu_check_lines = [
    "import torch\n",
    "if not torch.cuda.is_available():\n",
    "    raise SystemError(\"GPU accelerator is NOT enabled! Please go to Notebook Settings -> Accelerator and select a GPU (e.g., GPU T4 x2 or GPU L4) to run this notebook.\")\n",
    "\n"
]

# Avoid duplicate insertion if already run
if not any("GPU accelerator is NOT enabled" in line for line in cell["source"]):
    cell["source"] = gpu_check_lines + cell["source"]
    with open(notebook_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
    print("Successfully prepended GPU check to baseline_training.ipynb!")
else:
    print("GPU check is already present in the notebook.")
