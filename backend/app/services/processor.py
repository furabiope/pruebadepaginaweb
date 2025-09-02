import os, uuid
import pandas as pd
from processors.mail import ProcesadorMAIL
from processors.temu import ProcesadorTEMU

def _detect_type(df: pd.DataFrame) -> str:
    cols = {c.lower().strip() for c in df.columns}
    if "invoice no." in cols and "hawb (eer guide)" in cols:
        return "mail"
    return "temu"

def run_processor(input_path: str) -> str:
    df = pd.read_excel(input_path)
    file_type = _detect_type(df)
    proc = ProcesadorMAIL() if file_type == "mail" else ProcesadorTEMU()
    out_name = f"{uuid.uuid4().hex}_processed.xlsx"
    out_path = f"/app/uploads/output/{out_name}"
    ok, msg = proc.procesar_archivo(input_path, out_path)
    if not ok:
        raise RuntimeError(msg)
    return out_path