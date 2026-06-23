"""Execute every lab notebook in process and fail on the first error."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    os.chdir(ROOT)
    sys.path.insert(0, str(ROOT))
    notebooks = sorted((ROOT / "labs").glob("*.ipynb"))
    if not notebooks:
        raise SystemExit("no notebooks found")
    for path in notebooks:
        notebook = json.loads(path.read_text())
        namespace = {"__name__": "__notebook__"}
        for index, cell in enumerate(notebook.get("cells", []), start=1):
            if cell.get("cell_type") != "code":
                continue
            source = "".join(cell.get("source", []))
            try:
                exec(compile(source, str(path), "exec"), namespace)
            except Exception as exc:  # pragma: no cover - command-line diagnostics
                raise RuntimeError(f"{path.relative_to(ROOT)} cell {index} failed") from exc
        print(f"executed {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
