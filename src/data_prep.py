import sys
from pathlib import Path

import pandas as pd


def _get_base_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


BASE_DIR = _get_base_dir()
RAW_PATH = BASE_DIR / "data" / "raw" / "sales.csv"
PROCESSED_PATH = BASE_DIR / "data" / "processed" / "sales_clean.csv"


def prepare_data(
    raw_path: Path = RAW_PATH, output_path: Path = PROCESSED_PATH
) -> pd.DataFrame:
    df = pd.read_csv(raw_path)

    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df["status"] = df["status"].astype(str).str.strip().str.lower()
    df = df.drop_duplicates().copy()
    df["receita"] = df["quantidade"] * df["preco_unitario"]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, sep=";", decimal=",", index=False)
    return df


def load_clean_data(path: Path = PROCESSED_PATH) -> pd.DataFrame:
    if not path.exists():
        return prepare_data(output_path=path)
    return pd.read_csv(path, sep=";", decimal=",", parse_dates=["data"])


if __name__ == "__main__":
    cleaned = prepare_data()
    print(f"Dados limpos salvos em {PROCESSED_PATH} ({len(cleaned)} linhas).")
