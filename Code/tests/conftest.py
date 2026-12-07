import sys
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
for folder in ("utils", "data", "evaluation", "training"):
    sys.path.insert(0, str(CODE / folder))
