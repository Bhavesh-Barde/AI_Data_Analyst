import pandas as pd
import numpy as np
import io

def clean_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """
    Clean a dataframe and return (cleaned_df, list_of_actions_taken).
    """
    actions = []
    original_rows = len(df)

    # 1. Strip whitespace from string columns
    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].str.strip()
        actions.append(f"Stripped whitespace from '{col}'")

    # 2. Drop fully duplicate rows
    dupes = df.duplicated().sum()
    if dupes > 0:
        df = df.drop_duplicates()
        actions.append(f"Removed {dupes} duplicate row(s)")

    # 3. Auto-parse date columns
    for col in df.columns:
        if "date" in col.lower() or "time" in col.lower():
            try:
                df[col] = pd.to_datetime(df[col], infer_datetime_format=True)
                actions.append(f"Parsed '{col}' as datetime")
            except Exception:
                pass

    # 4. Fill numeric nulls with median
    for col in df.select_dtypes(include=[np.number]).columns:
        nulls = df[col].isnull().sum()
        if nulls > 0:
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
            actions.append(f"Filled {nulls} nulls in '{col}' with median ({median_val:.2f})")

    # 5. Fill categorical nulls with mode
    for col in df.select_dtypes(include=["object"]).columns:
        nulls = df[col].isnull().sum()
        if nulls > 0:
            mode_val = df[col].mode()[0] if not df[col].mode().empty else "Unknown"
            df[col] = df[col].fillna(mode_val)
            actions.append(f"Filled {nulls} nulls in '{col}' with mode ('{mode_val}')")

    # 6. Standardise column names: lowercase + underscores
    original_cols = list(df.columns)
    df.columns = [c.lower().replace(" ", "_").replace("-", "_") for c in df.columns]
    renamed = [(o, n) for o, n in zip(original_cols, df.columns) if o != n]
    if renamed:
        actions.append(f"Standardised {len(renamed)} column name(s) to snake_case")

    rows_removed = original_rows - len(df)
    if rows_removed > 0:
        actions.append(f"Total rows removed: {rows_removed}")

    return df, actions