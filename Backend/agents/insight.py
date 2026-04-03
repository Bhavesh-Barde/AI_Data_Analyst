import pandas as pd
import numpy as np
import json
import httpx
import re

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2"  # change to "mistral" or "llama3" if preferred

def _call_ollama(prompt: str) -> str:
    """Call local Ollama model. Falls back to rule-based if Ollama not running."""
    try:
        response = httpx.post(
            OLLAMA_URL,
            json={"model": MODEL, "prompt": prompt, "stream": False},
            timeout=60.0,
        )
        response.raise_for_status()
        return response.json().get("response", "")
    except Exception as e:
        return None  # Trigger fallback

def _rule_based_insights(df: pd.DataFrame, question: str = None) -> dict:
    """
    Fully rule-based fallback — works 100% offline, no API needed.
    Generates real, non-trivial insights from the data.
    """
    insights = []
    anomalies = []
    viz = []

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
    date_cols = [c for c in df.columns if "date" in c.lower() or "time" in c.lower()]

    # --- Insight 1: Top performer by numeric column ---
    if cat_cols and numeric_cols:
        group_col = cat_cols[0]
        value_col = numeric_cols[-1]
        grouped = df.groupby(group_col)[value_col].sum().sort_values(ascending=False)
        top = grouped.index[0]
        top_pct = grouped.iloc[0] / grouped.sum() * 100
        bottom = grouped.index[-1]
        insights.append(
            f"'{top}' leads '{group_col}' contributing {top_pct:.1f}% of total '{value_col}', "
            f"while '{bottom}' contributes only {100 - top_pct:.1f}% — a {top_pct / (100 - top_pct):.1f}x gap."
        )
        viz.append({"chart": "bar", "x": group_col, "y": value_col,
                    "title": f"{value_col} by {group_col}"})

    # --- Insight 2: Correlation between numeric cols ---
    if len(numeric_cols) >= 2:
        corr = df[numeric_cols].corr()
        np.fill_diagonal(corr.values, 0)
        max_corr_pair = corr.abs().stack().idxmax()
        corr_val = corr.loc[max_corr_pair]
        direction = "positive" if corr_val > 0 else "negative"
        insights.append(
            f"Strong {direction} correlation ({corr_val:.2f}) between "
            f"'{max_corr_pair[0]}' and '{max_corr_pair[1]}' — "
            f"{'higher one tends to mean higher other' if corr_val > 0 else 'they move in opposite directions'}."
        )
        viz.append({"chart": "scatter", "x": max_corr_pair[0], "y": max_corr_pair[1],
                    "title": f"{max_corr_pair[0]} vs {max_corr_pair[1]}"})

    # --- Insight 3: Distribution skew ---
    if numeric_cols:
        for col in numeric_cols:
            skew = df[col].skew()
            if abs(skew) > 1.0:
                direction = "right (high outliers pull the mean up)" if skew > 0 else "left (low outliers pull the mean down)"
                insights.append(
                    f"'{col}' is heavily skewed {direction} (skew={skew:.2f}). "
                    f"Median ({df[col].median():.1f}) is a better central measure than mean ({df[col].mean():.1f})."
                )
                break

    # --- Insight 4: Category with unusually high/low avg ---
    if len(cat_cols) >= 2 and numeric_cols:
        for cat in cat_cols[1:]:
            if df[cat].nunique() <= 10:
                value_col = numeric_cols[0]
                group_means = df.groupby(cat)[value_col].mean()
                overall_mean = df[value_col].mean()
                outlier_cat = (group_means - overall_mean).abs().idxmax()
                outlier_val = group_means[outlier_cat]
                pct_diff = (outlier_val - overall_mean) / overall_mean * 100
                insights.append(
                    f"'{outlier_cat}' in '{cat}' has a {value_col} average of {outlier_val:.1f}, "
                    f"which is {abs(pct_diff):.0f}% {'above' if pct_diff > 0 else 'below'} the overall mean of {overall_mean:.1f}."
                )
                viz.append({"chart": "bar", "x": cat, "y": value_col,
                            "title": f"Avg {value_col} by {cat}"})
                break

    # --- Anomaly 1: Outliers using IQR ---
    if numeric_cols:
        col = numeric_cols[0]
        Q1, Q3 = df[col].quantile(0.25), df[col].quantile(0.75)
        IQR = Q3 - Q1
        outliers = df[(df[col] < Q1 - 1.5 * IQR) | (df[col] > Q3 + 1.5 * IQR)]
        if len(outliers) > 0:
            anomalies.append(
                f"{len(outliers)} outlier row(s) detected in '{col}' using IQR method "
                f"(expected range: {Q1 - 1.5*IQR:.1f} – {Q3 + 1.5*IQR:.1f})."
            )

    # --- Anomaly 2: Missing data ---
    null_cols = {col: int(df[col].isnull().sum()) for col in df.columns if df[col].isnull().sum() > 0}
    if null_cols:
        worst = max(null_cols, key=null_cols.get)
        anomalies.append(
            f"Missing values found in {len(null_cols)} column(s). "
            f"'{worst}' has the most: {null_cols[worst]} missing ({null_cols[worst]/len(df)*100:.1f}% of rows)."
        )

    # --- Anomaly 3: Constant or near-constant columns ---
    for col in numeric_cols:
        if df[col].std() < 0.001 * abs(df[col].mean() + 1e-9):
            anomalies.append(f"'{col}' has near-zero variance — it may be a constant or error column.")

    # --- Trend viz if date col exists ---
    if date_cols and numeric_cols:
        viz.append({"chart": "line", "x": date_cols[0], "y": numeric_cols[-1],
                    "title": f"{numeric_cols[-1]} over time"})

    # --- Q&A: answer if question provided ---
    answer = None
    if question:
        q = question.lower()
        if any(w in q for w in ["total", "sum"]):
            for col in numeric_cols:
                if col.lower() in q:
                    answer = f"Total {col}: {df[col].sum():,.2f}"
                    break
            if not answer and numeric_cols:
                col = numeric_cols[-1]
                answer = f"Total {col}: {df[col].sum():,.2f}"
        elif any(w in q for w in ["average", "mean", "avg"]):
            for col in numeric_cols:
                if col.lower() in q:
                    answer = f"Average {col}: {df[col].mean():,.2f}"
                    break
            if not answer and numeric_cols:
                col = numeric_cols[-1]
                answer = f"Average {col}: {df[col].mean():,.2f}"
        elif any(w in q for w in ["max", "highest", "most", "top"]):
            for col in numeric_cols:
                if col.lower() in q:
                    idx = df[col].idxmax()
                    answer = f"Max {col}: {df[col].max():,.2f} (row {idx})"
                    break
        elif any(w in q for w in ["min", "lowest", "least"]):
            for col in numeric_cols:
                if col.lower() in q:
                    answer = f"Min {col}: {df[col].min():,.2f}"
                    break
        elif any(w in q for w in ["count", "how many", "rows"]):
            answer = f"Dataset has {len(df)} rows and {len(df.columns)} columns."

        if not answer:
            # Try to find relevant column by name match
            for col in df.columns:
                if col.lower() in q:
                    if pd.api.types.is_numeric_dtype(df[col]):
                        answer = (
                            f"Column '{col}': mean={df[col].mean():.2f}, "
                            f"min={df[col].min():.2f}, max={df[col].max():.2f}, "
                            f"sum={df[col].sum():.2f}"
                        )
                    else:
                        top_vals = df[col].value_counts().head(3).to_dict()
                        answer = f"Top values in '{col}': {top_vals}"
                    break

        if not answer:
            answer = (
                f"Based on the data: {len(df)} rows across {len(df.columns)} columns. "
                f"Key numeric columns: {', '.join(numeric_cols[:3])}. "
                f"Try asking about a specific column name for more precise stats."
            )

    return {
        "insights": insights[:5],
        "anomalies": anomalies[:3],
        "viz_recommendations": viz[:4],
        "answer": answer,
        "engine": "rule-based (Ollama not running)",
    }


def get_insights(df: pd.DataFrame, question: str = None) -> dict:
    """Main entry point: tries Ollama first, falls back to rule-based."""

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    summary = {
        "rows": len(df),
        "columns": list(df.columns),
        "numeric_columns": numeric_cols,
        "categorical_columns": cat_cols,
        "sample_data": df.head(6).replace({np.nan: None}).to_dict(orient="records"),
        "numeric_stats": df[numeric_cols].describe().replace({np.nan: None}).to_dict() if numeric_cols else {},
        "categorical_counts": {col: df[col].value_counts().head(5).to_dict() for col in cat_cols[:3]},
    }

    prompt = f"""You are an expert data analyst. Analyze this dataset and respond ONLY with a valid JSON object.

Dataset:
{json.dumps(summary, default=str)}

{"User question: " + question if question else "Find the most interesting non-obvious patterns."}

Respond with ONLY this JSON structure, no markdown, no explanation:
{{
  "insights": ["insight1", "insight2", "insight3"],
  "anomalies": ["anomaly1", "anomaly2"],
  "viz_recommendations": [
    {{"chart": "bar", "x": "col_name", "y": "col_name", "title": "Chart title"}},
    {{"chart": "line", "x": "col_name", "y": "col_name", "title": "Chart title"}}
  ],
  "answer": "direct answer to user question or null",
  "engine": "ollama"
}}"""

    raw = _call_ollama(prompt)

    if raw:
        try:
            # Extract JSON from response
            match = re.search(r'\{.*\}', raw, re.DOTALL)
            if match:
                result = json.loads(match.group())
                result["engine"] = "ollama"
                return result
        except Exception:
            pass

    # Fallback to rule-based
    return _rule_based_insights(df, question)