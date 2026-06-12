"""Generate deterministic synthetic CSV files used by the notebooks."""

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from hcai.datasets import (  # noqa: E402
    make_admissions_data,
    make_collaboration_data,
    make_preference_data,
)


DATA = ROOT / "data"


def main() -> None:
    DATA.mkdir(exist_ok=True)
    datasets = {
        "admissions.csv": make_admissions_data(),
        "preferences.csv": make_preference_data(),
        "collaboration.csv": make_collaboration_data(),
    }
    for filename, frame in datasets.items():
        path = DATA / filename
        frame.to_csv(path, index=False)
        print(f"wrote {len(frame):>4} rows to {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
