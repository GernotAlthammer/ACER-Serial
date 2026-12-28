"""Validate all model files (runs without Home Assistant)."""

import importlib.util
from pathlib import Path
import sys

path = Path(__file__).parents[1] / "custom_components/acer_serial/models.py"
spec = importlib.util.spec_from_file_location("acer_models", path)
models = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = models
spec.loader.exec_module(models)


def test_all_model_files_load():
    for file in models.BUILTIN_DIR.glob("*.json"):
        models.load_model(file)


def test_x1261():
    model = models.load_models()["acer_x1261"]
    assert len(model.commands) == 36
    assert model.commands["power_on"].code == bytes.fromhex("2A2030204952203030310D")
    assert model.commands["language"].code == b"* 0 IR 049\r"
