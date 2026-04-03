import pandas as pd
import numpy as np
from typing import Optional

def generate_chart_data(df: pd.DataFrame, chart: str, x: str, y: Optional[str] = None) -> dict:
    """
    Generate chart-ready data from a dataframe.
    Returns a dict with labels and datasets for the frontend.
    """
    # Sanitise column names (handle snake_case from cleaner)
    cols_lower = {c.lower().replace(" ", "_"): c for c in df.columns}
    x_col = cols_lower.get(x.lower().replace(" ", "_"), x)
    y_col = cols_lower.get(y.lower().replace(" ", "_"), y) if y else None

    if x_col not in df.columns:
        return {"error": f"Column '{x}' not found"}

    try:
        if chart == "bar":
            if y_col and y_col in df.columns:
                grouped = df.groupby(x_col)[y_col].sum().sort_values(ascending=False).head(10)
                return {
                    "type": "bar",
                    "labels": [str(k) for k in grouped.index.tolist()],
                    "datasets": [{"label": y_col, "data": [round(v, 2) for v in grouped.values.tolist()]}],
                    "title": f"{y_col} by {x_col}",
                }
            else:
                counts = df[x_col].value_counts().head(10)
                return {
                    "type": "bar",
                    "labels": [str(k) for k in counts.index.tolist()],
                    "datasets": [{"label": "count", "data": counts.values.tolist()}],
                    "title": f"Count by {x_col}",
                }

        elif chart == "line":
            if pd.api.types.is_datetime64_any_dtype(df[x_col]):
                df_sorted = df.sort_values(x_col)
                if y_col and y_col in df.columns:
                    grouped = df_sorted.groupby(df_sorted[x_col].dt.to_period("M"))[y_col].sum()
                    return {
                        "type": "line",
                        "labels": [str(k) for k in grouped.index.tolist()],
                        "datasets": [{"label": y_col, "data": [round(v, 2) for v in grouped.values.tolist()]}],
                        "title": f"{y_col} over time",
                    }
            # Fallback: just plot numeric column values
            if y_col and y_col in df.columns:
                sample = df[[x_col, y_col]].head(30).sort_values(x_col)
                return {
                    "type": "line",
                    "labels": [str(k) for k in sample[x_col].tolist()],
                    "datasets": [{"label": y_col, "data": [round(float(v), 2) if pd.notna(v) else 0 for v in sample[y_col].tolist()]}],
                    "title": f"{y_col} trend",
                }

        elif chart == "scatter":
            if y_col and y_col in df.columns:
                sample = df[[x_col, y_col]].dropna().head(50)
                return {
                    "type": "scatter",
                    "labels": [],
                    "datasets": [{
                        "label": f"{x_col} vs {y_col}",
                        "data": [{"x": round(float(r[x_col]), 2), "y": round(float(r[y_col]), 2)}
                                 for _, r in sample.iterrows()],
                    }],
                    "title": f"{x_col} vs {y_col}",
                }

        elif chart == "pie":
            counts = df[x_col].value_counts().head(8)
            return {
                "type": "pie",
                "labels": [str(k) for k in counts.index.tolist()],
                "datasets": [{"label": x_col, "data": counts.values.tolist()}],
                "title": f"Distribution of {x_col}",
            }

    except Exception as e:
        return {"error": str(e)}

    return {"error": "Could not generate chart data for this combination."}


def auto_generate_charts(df: pd.DataFrame) -> list[dict]:
    """Auto-generate a set of useful charts from the dataframe."""
    charts = []
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
    date_cols = [c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c])]

    # Revenue/value over time
    if date_cols and numeric_cols:
        charts.append(generate_chart_data(df, "line", date_cols[0], numeric_cols[-1]))

    # Bar: top category by value
    if cat_cols and numeric_cols:
        charts.append(generate_chart_data(df, "bar", cat_cols[0], numeric_cols[-1]))

    # Pie: distribution of second cat column
    if len(cat_cols) >= 2:
        charts.append(generate_chart_data(df, "pie", cat_cols[1]))
    elif cat_cols:
        charts.append(generate_chart_data(df, "pie", cat_cols[0]))

    # Scatter: correlation between two numeric cols
    if len(numeric_cols) >= 2:
        charts.append(generate_chart_data(df, "scatter", numeric_cols[0], numeric_cols[1]))

    return [c for c in charts if "error" not in c]