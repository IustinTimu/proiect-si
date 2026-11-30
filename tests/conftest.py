import os
import sys
from pathlib import Path

os.environ.setdefault("EMB_PROVIDER", "mock")  # testele nu ating rețeaua
sys.path.insert(0, str(Path(__file__).parent.parent))  # rulează și cu `pytest` simplu
