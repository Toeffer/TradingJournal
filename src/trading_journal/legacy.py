"""Load historical validators under their original versioned rules."""
import importlib.util
from pathlib import Path
import sys


def module(root, name):
    path = Path(root) / "scripts" / (name + ".py")
    spec = importlib.util.spec_from_file_location("tj_legacy_" + name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = result
    spec.loader.exec_module(result)
    return result
