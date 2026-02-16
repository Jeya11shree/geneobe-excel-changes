import os
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.exc import IntegrityError
import pandas as pd

from llm_extractor import extract_rows_from_pdf
from models import init_db, SessionLocal, GeneNutrientEvidence

UPLOAD_DIR = "./uploads"
EXCEL_DIR = "./excel_outputs"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(EXCEL_DIR, exist_ok=True)

app = FastAPI(title="Gene–Nutrient Evidence API", version="0.1.0")

@app.get("/")
def root():
    return {"message": "Gene–Nutrient Evidence API is running"}

# Excel column order
COLS = [
    "S.No", "traits", "gene", "gene_name", "gene_description", "rsid",
    "nucleotide_change", "nutrient_involved", "risk_allele",
    "normal_allele", "year_of_study", "ethnicity",
    "putative_disease_risk", "sample_size", "study_type",
    "findings", "reference", "pubmed_id", "pdf_filename"
]

# ---------------- DB INSERT (RAW, NO FILTER / NO DEDUPE) ----------------
def insert_row(session, item):
    valid_cols = set(GeneNutrientEvidence.__table__.columns.keys())
    data = {k: v for k, v in item.items() if k in valid_cols}
    obj = GeneNutrientEvidence(**data)
    session.add(obj)
    session.flush()
    return obj.id

# ---------------- EXCEL LOGIC (FILTER + DEDUPE) ----------------
def write_excel_per_pdf(rows, pdf_filename):
    base = os.path.splitext(pdf_filename)[0]
    excel_path = os.path.join(EXCEL_DIR, f"{base}.xlsx")

    filtered = []
    seen = set()  # deduplication key

    for r in rows:
        # ---------- FILTRATION ----------
        if not any(r.get(k) for k in ["gene", "traits", "rsid"]):
            continue

        # ---------- DEDUPLICATION ----------
        key = (
            (r.get("gene") or "").lower().strip(),
            (r.get("nutrient_involved") or "").lower().strip(),
            (r.get("reference") or "").lower().strip()
        )
        if key in seen:
            continue
        seen.add(key)

        filtered.append(r)

    data_cols = [c for c in COLS if c != "S.No"]
    df = pd.DataFrame(filtered, columns=data_cols)
    df.insert(0, "S.No", range(1, len(df) + 1))
    df = df[COLS]

    df.to_excel(excel_path, index=False)
    print(f"Excel created: {excel_path} ({len(df)} rows)")
    return excel_path, len(df)

# ---------------- API: UPLOAD PDF ----------------
@app.post("/api/upload_pdf")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files allowed")

    pdf_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(pdf_path, "wb") as f:
        f.write(await file.read())

    # LLM + RAG extraction
    rows = extract_rows_from_pdf(pdf_path)
    if not rows:
        return {"status": "no rows extracted"}

    # DB insert (RAW)
    session = SessionLocal()
    inserted_ids = []
    try:
        for r in rows:
            inserted_ids.append(insert_row(session, r))
        session.commit()
    except IntegrityError:
        session.rollback()
    finally:
        session.close()

    # Excel (FILTER + DEDUPE)
    excel_path, excel_rows = write_excel_per_pdf(rows, file.filename)

    return {
        "status": "ok",
        "pdf": file.filename,
        "rows_extracted": len(rows),
        "rows_inserted_db": len(inserted_ids),
        "rows_written_excel": excel_rows,
        "excel_file": excel_path
    }

# ---------------- API: DOWNLOAD EXCEL ----------------
@app.get("/api/download_excel/{pdf_name}")
def download_excel(pdf_name: str):
    base = os.path.splitext(pdf_name)[0]
    excel_path = os.path.join(EXCEL_DIR, f"{base}.xlsx")

    if not os.path.exists(excel_path):
        raise HTTPException(status_code=404, detail="Excel not found")

    return FileResponse(excel_path, filename=f"{base}.xlsx")

# ---------------- STARTUP ----------------
@app.on_event("startup")
def startup_event():
    init_db()
