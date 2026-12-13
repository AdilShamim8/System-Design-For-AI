"""pytest config: repo root on sys.path so labs.* imports work everywhere."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
