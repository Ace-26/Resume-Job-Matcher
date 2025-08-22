from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse
import os
import shutil
import tempfile

from utils import extract_text_from_path, calculate_match_score, keyword_coverage

app = FastAPI(title="Mini ATS – Resume ↔ JD Matcher")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SUPPORTED_EXTS = {".pdf", ".docx", ".txt"}

@app.get("/")
def root():
    return {"status": "ok", "message": "Mini ATS API running"}


@app.post("/upload/")
async def upload_files(resume: UploadFile = File(...), jd: UploadFile = File(...)):
    def _suffix(name: str) -> str:
        return os.path.splitext(name)[1].lower()

    res_ext = _suffix(resume.filename)
    jd_ext = _suffix(jd.filename)

    if res_ext not in SUPPORTED_EXTS or jd_ext not in SUPPORTED_EXTS:
        raise HTTPException(
            status_code=400,
            detail=f"Only PDF, DOCX, or TXT supported. Got resume={res_ext}, jd={jd_ext}",
        )

    res_tmp = tempfile.NamedTemporaryFile(delete=False, suffix=res_ext)
    jd_tmp = tempfile.NamedTemporaryFile(delete=False, suffix=jd_ext)

    try:
        with res_tmp as f:
            shutil.copyfileobj(resume.file, f)
        with jd_tmp as f:
            shutil.copyfileobj(jd.file, f)

        resume_text = extract_text_from_path(res_tmp.name)
        jd_text = extract_text_from_path(jd_tmp.name)

        if not resume_text.strip():
            raise HTTPException(400, detail="Could not extract text from resume. Is it a scanned PDF?")
        if not jd_text.strip():
            raise HTTPException(400, detail="Could not extract text from job description.")

        score = calculate_match_score(resume_text, jd_text)
        coverage = keyword_coverage(jd_text, resume_text, top_k=20)

        return JSONResponse(
            {
                "match_score_percent": round(score, 2),
                "keywords": {
                    "checked_top_k": coverage["top_k"],
                    "present": coverage["present"],
                    "missing": coverage["missing"],
                },
            }
        )
    finally:
        for p in (res_tmp.name, jd_tmp.name):
            try:
                os.remove(p)
            except Exception:
                pass
