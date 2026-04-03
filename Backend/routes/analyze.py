from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
import pandas as pd
import numpy as np
import io

from agents.insight import get_insights
from agents.cleaner import clean_dataframe
from agents.viz import auto_generate_charts, generate_chart_data

router = APIRouter()

def clean_for_json(obj):
    if isinstance(obj, dict):
        return {k: clean_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_for_json(i) for i in obj]
    elif isinstance(obj, float) and (np.isnan(obj) or np.isinf(obj)):
        return None
    return obj

def load_df(contents: bytes, filename: str) -> pd.DataFrame:
    if filename.endswith(".csv"):
        return pd.read_csv(io.BytesIO(contents))
    return pd.read_excel(io.BytesIO(contents))


@router.post("/analyze")
async def analyze(
    file: UploadFile = File(...),
    question: str = Form(default=None),
):
    if not file.filename.endswith((".csv", ".xlsx", ".xls")):
        raise HTTPException(400, "Only CSV and Excel files supported.")

    contents = await file.read()
    try:
        df = load_df(contents, file.filename)
    except Exception as e:
        raise HTTPException(400, f"Parse error: {e}")

    # Clean
    df_clean, clean_actions = clean_dataframe(df.copy())

    # Insights
    insights_result = get_insights(df_clean, question)

    # Auto charts
    charts = auto_generate_charts(df_clean)

    # Extra charts from AI recommendations
    for rec in insights_result.get("viz_recommendations", []):
        chart_type = rec.get("chart", "bar")
        x = rec.get("x")
        y = rec.get("y")
        if x and x in df_clean.columns:
            extra = generate_chart_data(df_clean, chart_type, x, y)
            if "error" not in extra and extra not in charts:
                charts.append(extra)

    return clean_for_json({
        "filename": file.filename,
        "rows": len(df_clean),
        "columns": list(df_clean.columns),
        "preview": df_clean.head(20).replace({np.nan: None}).to_dict(orient="records"),
        "clean_actions": clean_actions,
        "insights": insights_result.get("insights", []),
        "anomalies": insights_result.get("anomalies", []),
        "answer": insights_result.get("answer"),
        "engine": insights_result.get("engine", "rule-based"),
        "charts": charts[:5],
    })


@router.post("/download-clean")
async def download_clean(file: UploadFile = File(...)):
    """Download the cleaned version of the uploaded file."""
    contents = await file.read()
    try:
        df = load_df(contents, file.filename)
    except Exception as e:
        raise HTTPException(400, f"Parse error: {e}")

    df_clean, _ = clean_dataframe(df.copy())
    output = io.BytesIO()
    df_clean.to_csv(output, index=False)
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=cleaned_{file.filename}"},
    )