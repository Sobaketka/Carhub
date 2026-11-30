import subprocess
import sys
from pathlib import Path


def main():
    folder = Path(__file__).resolve().parent.parent
    app_file = folder / "web" / "app.py"

    subprocess.run(
        [sys.executable, "-m", "streamlit", "run", str(app_file)],
        cwd=folder
    )


if __name__ == "__main__":
    main()
