import sys
from pathlib import Path

# Ensure project root is in path
root = Path(__file__).parent.parent
sys.path.insert(0, str(root))

from src.interface.app import main

if __name__ == "__main__":
    main()
