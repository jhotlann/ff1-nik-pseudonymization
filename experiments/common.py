import hashlib
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)


def demo_key(label):
    return hashlib.sha256(f"makalah-demo|{label}".encode()).digest()


def save(rows, name):
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS / name, index=False)
    print(f"\n== {name}\n{df.to_string(index=False)}")
