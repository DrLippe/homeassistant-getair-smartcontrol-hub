"""Load standalone integration modules without installing Home Assistant."""

from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

PACKAGE_NAME = "smartcontrol_hub"
PACKAGE_PATH = (
    Path(__file__).resolve().parents[1]
    / "custom_components"
    / PACKAGE_NAME
)


def load_module(name: str):
    """Import a protocol module while skipping the Home Assistant entry point."""
    if PACKAGE_NAME not in sys.modules:
        package = types.ModuleType(PACKAGE_NAME)
        package.__path__ = [str(PACKAGE_PATH)]
        sys.modules[PACKAGE_NAME] = package

    module_name = f"{PACKAGE_NAME}.{name}"
    if module_name in sys.modules:
        return sys.modules[module_name]

    specification = importlib.util.spec_from_file_location(
        module_name, PACKAGE_PATH / f"{name}.py"
    )
    if specification is None or specification.loader is None:
        raise ImportError(f"Unable to load integration module {module_name}")
    module = importlib.util.module_from_spec(specification)
    sys.modules[module_name] = module
    specification.loader.exec_module(module)
    return module
