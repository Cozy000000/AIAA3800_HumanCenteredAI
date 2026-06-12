"""Execute every lab notebook in memory and fail on the first error."""

from pathlib import Path

import nbformat
from nbconvert.preprocessors import ExecutePreprocessor


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    notebooks = sorted((ROOT / "labs").glob("*.ipynb"))
    if not notebooks:
        raise SystemExit("no notebooks found")
    for path in notebooks:
        notebook = nbformat.read(path, as_version=4)
        executor = ExecutePreprocessor(timeout=180, kernel_name="python3")
        executor.preprocess(notebook, {"metadata": {"path": str(ROOT)}})
        print(f"executed {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

