from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent
RAW_DATA_DIR = DATA_DIR / "raw_data"
OUTPUT_DIR = DATA_DIR / "cleaned"

FILE_PATHS = {
    "D1": RAW_DATA_DIR / "XAUUSD_d1_2020_2023.csv",
    "H4": RAW_DATA_DIR / "XAUUSD_h4_2020_2023.csv",
    "H1": RAW_DATA_DIR / "XAUUSD_h1_2020_2023.csv",
    "M30": RAW_DATA_DIR / "XAUUSD_m30_2020_2023.csv",
    "M15": RAW_DATA_DIR / "XAUUSD_m15_2020_2023.csv",
}


def _read_file(path: Path) -> pd.DataFrame:
    if path.suffix.lower() == ".parquet":
        return pd.read_parquet(path)
    return pd.read_csv(path)


def load_and_clean_timeframes(
    file_paths: dict[str, Path] = FILE_PATHS,
    output_dir: Path | None = OUTPUT_DIR,
    save_parquet: bool = True,
) -> dict[str, pd.DataFrame]:
    dataframes: dict[str, pd.DataFrame] = {}

    if save_parquet and output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)

    for timeframe, path in file_paths.items():
        if not path.exists():
            print(f"[Bỏ qua] Không tìm thấy {timeframe}: {path}")
            continue

        try:
            df_temp = _read_file(path)

            # Giữ nguyên cột timestamp gốc, tạo thêm cột datetime_utc từ timestamp (ms)
            df_temp["datetime_utc"] = pd.to_datetime(
                df_temp["timestamp"], unit="ms", utc=True, errors="coerce"
            )

            # Đưa datetime_utc lên ngay sau timestamp mà không sửa giá trị timestamp
            cols = list(df_temp.columns)
            cols.remove("datetime_utc")
            cols.insert(cols.index("timestamp") + 1, "datetime_utc")
            df_temp = df_temp[cols]

            if save_parquet and output_dir is not None:
                out_path = output_dir / f"{path.stem}_clean.parquet"
                df_temp.to_parquet(out_path, index=False, compression="snappy")

            dataframes[timeframe] = df_temp
            print(f"Đã xử lý xong dữ liệu {timeframe} - Số dòng: {len(df_temp)}")
        except Exception as e:
            print(f"Lỗi khi xử lý file {timeframe}: {e}")

    return dataframes


if __name__ == "__main__":
    dfs = load_and_clean_timeframes()
    if "M30" in dfs:
        print("\nXem trước dữ liệu M30 sau khi làm sạch:")
        print(dfs["M30"][["timestamp", "datetime_utc"]].head())