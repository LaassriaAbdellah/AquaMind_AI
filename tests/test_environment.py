"""One offline check of the installed MVP stack and local package."""

import importlib
from importlib.metadata import version


def test_mvp_environment():
    import aquamind

    assert aquamind.__version__ == version("aquamind-ai")
    for module in (
        "numpy", "pandas", "scipy.stats", "scipy.optimize",
        "sklearn.linear_model", "openpyxl", "plotly.graph_objects", "streamlit",
    ):
        importlib.import_module(module)
