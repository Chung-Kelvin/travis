from pathlib import Path
import pandas as pd

TIMEFRAMES = ("D1", "H4", "H1", "M30", "M15")


def add_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Nhận diện cột datetime trước để sắp xếp chuẩn và trích xuất đặc trưng thời gian
    datetime_col = "datetime_utc" if "datetime_utc" in df.columns else (
        "datetime_gmt" if "datetime_gmt" in df.columns else None
    )

    if datetime_col is not None:
        dt_col = pd.to_datetime(df[datetime_col], utc=True, errors="coerce")
        df[datetime_col] = dt_col
        df = df.sort_values(datetime_col).reset_index(drop=True)
        dt_col = df[datetime_col]
    elif "timestamp" in df.columns:
        df = df.sort_values("timestamp").reset_index(drop=True)
        dt_col = pd.to_datetime(df["timestamp"], unit="ms", utc=True, errors="coerce")
    else:
        raise KeyError("Không tìm thấy cột datetime hoặc timestamp để xử lý thời gian.")

    # 1. Moving Averages
    df["ema_9"] = df["close"].ewm(span=9, adjust=False).mean()
    df["ema_21"] = df["close"].ewm(span=21, adjust=False).mean()
    df["sma_50"] = df["close"].rolling(window=50).mean()
    df["sma_200"] = df["close"].rolling(window=200).mean()

    # 2. RSI (14)
    delta = df["close"].diff()
    gain = delta.where(delta > 0, 0).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / (loss + 1e-10)
    df["rsi_14"] = 100 - (100 / (1 + rs))

    # 3. ATR (14) - Đo lường độ biến động
    high_low = df["high"] - df["low"]
    high_close_prev = (df["high"] - df["close"].shift(1)).abs()
    low_close_prev = (df["low"] - df["close"].shift(1)).abs()
    tr = pd.concat([high_low, high_close_prev, low_close_prev], axis=1).max(axis=1)
    df["atr_14"] = tr.rolling(window=14).mean()

    # 4. MACD (12, 26, 9)
    ema_12 = df["close"].ewm(span=12, adjust=False).mean()
    ema_26 = df["close"].ewm(span=26, adjust=False).mean()
    df["macd"] = ema_12 - ema_26
    df["macd_signal"] = df["macd"].ewm(span=9, adjust=False).mean()
    df["macd_hist"] = df["macd"] - df["macd_signal"]

    # 5. Bollinger Bands (20, 2)
    df["bb_middle"] = df["close"].rolling(window=20).mean()
    bb_std = df["close"].rolling(window=20).std()
    df["bb_upper"] = df["bb_middle"] + (bb_std * 2)
    df["bb_lower"] = df["bb_middle"] - (bb_std * 2)

    # 6. Đặc trưng thời gian (Time Features)
    df["hour"] = dt_col.dt.hour
    df["day_of_week"] = dt_col.dt.dayofweek
    df["day"] = dt_col.dt.day
    df["month"] = dt_col.dt.month

    return df


def _resolve_input_file(cleaned_dir: Path, timeframe: str) -> Path | None:
    tf_lower = timeframe.lower()
    candidates = [
        cleaned_dir / f"XAUUSD_{tf_lower}_2020_2023_clean.parquet",
        cleaned_dir / f"XAUUSD_{tf_lower}_2020_2023.parquet",
        cleaned_dir / f"XAUUSD_{tf_lower}_2020_2023_clean.csv",
        cleaned_dir / f"XAUUSD_{tf_lower}_2020_2023.csv",
    ]
    for path in candidates:
        if path.exists():
            return path

    matches = sorted(cleaned_dir.glob(f"*_{tf_lower}_*.parquet")) + sorted(
        cleaned_dir.glob(f"*_{tf_lower}_*.csv")
    )
    return matches[0] if matches else None


def run_feature_pipeline(
    cleaned_dir: Path,
    features_dir: Path,
    timeframes: tuple[str, ...] = TIMEFRAMES,
) -> dict[str, pd.DataFrame]:
    features_dir.mkdir(parents=True, exist_ok=True)
    dataframes: dict[str, pd.DataFrame] = {}

    for timeframe in timeframes:
        input_path = _resolve_input_file(cleaned_dir, timeframe)
        if input_path is None:
            print(f"[Bỏ qua] Không tìm thấy dữ liệu sạch cho khung {timeframe} trong {cleaned_dir}")
            continue

        try:
            if input_path.suffix.lower() == ".parquet":
                df_temp = pd.read_parquet(input_path)
            else:
                df_temp = pd.read_csv(input_path)

            df_feat = add_technical_indicators(df_temp)

            out_path = features_dir / f"XAUUSD_{timeframe.lower()}_features.parquet"
            df_feat.to_parquet(out_path, index=False, compression="snappy")

            dataframes[timeframe] = df_feat
            print(
                f"Đã hoàn thành thêm chỉ báo cho khung {timeframe} | "
                f"Số lượng cột mới: {len(df_feat.columns)} -> {out_path.name}"
            )
        except Exception as e:
            print(f"[Lỗi] Khi xử lý khung {timeframe} ({input_path.name}): {e}")

    return dataframes


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[2]
    cleaned_dir = project_root / "src" / "data" / "cleaned"
    features_dir = project_root / "src" / "data" / "features"

    dfs = run_feature_pipeline(cleaned_dir=cleaned_dir, features_dir=features_dir)

    if "H1" in dfs:
        col_show = "datetime_utc" if "datetime_utc" in dfs["H1"].columns else "datetime_gmt"
        print("\nXem trước dữ liệu H1 sau khi thêm chỉ báo và tính năng:")
        print(dfs["H1"][[col_show, "close", "bb_upper", "bb_middle", "bb_lower"]].tail())