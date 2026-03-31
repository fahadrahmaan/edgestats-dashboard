import pandas as pd
from pathlib import Path

from utils.constants import REQUIRED_COLUMNS, BUILT_IN_DATASETS, DEFAULT_DATASET_LABEL


def load_csv_data(uploaded_file=None, dataset_label=None):
    """
    Load CSV from uploaded file or selected built-in dataset.

    Priority:
    1. uploaded_file (if provided)
    2. selected built-in dataset
    3. default built-in dataset

    Returns:
        df (pd.DataFrame)
        source_label (str)
    """
    try:
        if uploaded_file is not None:
            df = pd.read_csv(uploaded_file)
            return df, "uploaded"

        selected_label = dataset_label or DEFAULT_DATASET_LABEL

        if selected_label not in BUILT_IN_DATASETS:
            raise ValueError(
                f"Unknown dataset selected: {selected_label}. "
                f"Available datasets: {', '.join(BUILT_IN_DATASETS.keys())}"
            )

        dataset_path = Path(BUILT_IN_DATASETS[selected_label])

        if not dataset_path.exists():
            raise ValueError(
                f"Built-in dataset file not found: {dataset_path.name}. "
                "Please ensure the CSV exists in the project root."
            )

        df = pd.read_csv(dataset_path)
        return df, selected_label

    except pd.errors.EmptyDataError:
        raise ValueError("The selected or uploaded CSV file is empty.")
    except Exception as e:
        raise ValueError(f"Unable to read the CSV file: {e}")


def validate_required_columns(df):
    """
    Validate required columns exist.
    """
    if df is None or df.empty:
        raise ValueError("The CSV file is empty or contains no rows.")

    missing_columns = REQUIRED_COLUMNS - set(df.columns)
    if missing_columns:
        missing_str = ", ".join(sorted(missing_columns))
        raise ValueError(
            f"Missing required columns: {missing_str}. "
            f"Required columns are: date, symbol, r_multiple, pnl_amount"
        )


def clean_trade_data(df):
    """
    Clean and normalize trade data for V3 schema.
    Required columns:
    - date
    - symbol
    - r_multiple
    - pnl_amount
    """
    working_df = df.copy()

    # Keep only needed columns
    working_df = working_df[["date", "symbol", "r_multiple", "pnl_amount"]]

    # Normalize
    working_df["symbol"] = working_df["symbol"].astype(str).str.strip().str.upper()
    working_df["date"] = pd.to_datetime(working_df["date"], errors="coerce")
    working_df["r_multiple"] = pd.to_numeric(working_df["r_multiple"], errors="coerce")
    working_df["pnl_amount"] = pd.to_numeric(working_df["pnl_amount"], errors="coerce")

    # Drop invalid rows only
    working_df = working_df.dropna(subset=["date", "symbol", "r_multiple", "pnl_amount"])

    # Remove blank symbols after cleanup
    working_df = working_df[working_df["symbol"] != ""]

    if working_df.empty:
        raise ValueError(
            "No valid rows found after cleaning. "
            "Please check your date, symbol, r_multiple, and pnl_amount values."
        )

    # Sort by date
    working_df = working_df.sort_values("date").reset_index(drop=True)

    # Derived columns
    working_df["result"] = working_df["r_multiple"].apply(
        lambda x: "Win" if x > 0 else ("Loss" if x < 0 else "Breakeven")
    )
    working_df["month"] = working_df["date"].dt.to_period("M").astype(str)
    working_df["trade_date"] = working_df["date"].dt.date

    return working_df


def apply_filters(df, selected_symbol, date_range):
    """
    Apply symbol and date filters safely.
    """
    filtered_df = df.copy()

    if selected_symbol != "All":
        filtered_df = filtered_df[filtered_df["symbol"] == selected_symbol]

    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range

        if start_date > end_date:
            raise ValueError("Start date cannot be after end date.")

        filtered_df = filtered_df[
            (filtered_df["trade_date"] >= start_date) &
            (filtered_df["trade_date"] <= end_date)
        ]

    return filtered_df.reset_index(drop=True)