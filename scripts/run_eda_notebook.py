"""Execute the source notebook with the current venv; keep outputs local."""

import os
from pathlib import Path
import sys
import json

import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager
from jupyter_client.kernelspec import KernelSpecManager


ROOT = Path(__file__).resolve().parents[1]
runtime = ROOT / "artifacts/reports/notebook_runtime"
kernel = runtime / "kernels/aquamind"
kernel.mkdir(parents=True, exist_ok=True)
os.environ["IPYTHONDIR"] = str(runtime / "ipython")
os.environ["JUPYTER_RUNTIME_DIR"] = str(runtime)
(kernel / "kernel.json").write_text(json.dumps({"argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
                                              "display_name": "AquaMind local", "language": "python"}), encoding="utf-8")
manager = KernelManager(kernel_name="aquamind", kernel_spec_manager=KernelSpecManager(kernel_dirs=[str(kernel.parent)]),
                        connection_file=str(runtime / "connection.json"))
source = ROOT / "notebooks/01_data_quality_and_eda.ipynb"
notebook = nbformat.read(source, as_version=4)
client = NotebookClient(notebook, km=manager, timeout=120, resources={"metadata": {"path": str(ROOT)}})
client.execute()
destination = ROOT / "artifacts/reports/eda/01_data_quality_and_eda.executed.ipynb"
nbformat.write(notebook, destination)
executed = sum(cell.cell_type == "code" and cell.execution_count is not None for cell in notebook.cells)
print(f"PASS: {executed} code cells executed; {destination.relative_to(ROOT)}")
