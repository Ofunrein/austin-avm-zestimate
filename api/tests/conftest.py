"""Load the real avm package before sibling tests install empty stubs."""
import sys
from pathlib import Path

_ml_src = Path(__file__).resolve().parents[2] / "ml" / "src"
if _ml_src.is_dir():
    src = str(_ml_src)
    if src not in sys.path:
        sys.path.insert(0, src)

import avm.features  # noqa: E402,F401
