from fastapi import APIRouter, UploadFile, File, HTTPException
import pandas as pd
import numpy as np
import io

router = APIRouter()

def clean_for_json(obj):
    """Recursively replace NaN/Inf with None for JSON serialization."""
    if isinstance(obj, dict):
        return {k: clean_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_for_json(i) for i in obj]
    elif isinstance(obj, float) and (np.isnan(obj) or np.isinf(obj)):
        return None
    return obj

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    if not file.filename.endswith((".csv", ".xlsx", ".xls")):
        raise HTTPException(400, "Only CSV and Excel files are supported.")

    contents = await file.read()
    try:
        if file.filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(contents))
        else:
            df = pd.read_excel(io.BytesIO(contents))
    except Exception as e:
        raise HTTPException(400, f"Could not parse file: {e}")

    # Basic type inference labels
    type_labels = {}
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            type_labels[col] = "numeric"
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            type_labels[col] = "datetime"
        else:
            # Try parsing as date
            try:
                pd.to_datetime(df[col], infer_datetime_format=True)
                type_labels[col] = "datetime"
            except Exception:
                type_labels[col] = "categorical"

    preview = df.head(8).replace({np.nan: None}).to_dict(orient="records")

    return clean_for_json({
        "filename": file.filename,
        "rows": len(df),
        "columns": list(df.columns),
        "dtypes": {col: str(df[col].dtype) for col in df.columns},
        "type_labels": type_labels,
        "preview": preview,
        "nulls": df.isnull().sum().to_dict(),
        "numeric_summary": df.describe().replace({np.nan: None}).to_dict(),
    })