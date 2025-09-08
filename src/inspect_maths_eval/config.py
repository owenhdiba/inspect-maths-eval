from pathlib import Path  # noqa: D100

# Project root (parent of src/)
SRC_ROOT = Path(__file__).parent
PROJECT_ROOT = Path(__file__).parent.parent.parent

# Data directories
DATA_DIR = PROJECT_ROOT / "data"

# Sandbox configuration
SANDBOX_DIR = SRC_ROOT / "sandboxes"

# Specific paths
DATASET_PATH = DATA_DIR / "dataset.csv"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)

# maximum number of problems to solve
MAX_PROBLEMS = 2
