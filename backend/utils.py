import re
from typing import Dict, List

from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity

from PyPDF2 import PdfReader
import docx


def _clean(text: str) -> str:
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_text_from_pdf(path: str) -> str:
    text = []
    try:
        with open(path, "rb") as f:
            reader = PdfReader(f)
            for page in reader.pages:
                try:
                    t = page.extract_text() or ""
                except Exception:
                    t = ""
                text.append(t)
    except Exception:
        return ""
    return _clean(" ".join(text))


def extract_text_from_docx(path: str) -> str:
    try:
        d = docx.Document(path)
        paragraphs = [p.text for p in d.paragraphs]
        return _clean(" ".join(paragraphs))
    except Exception:
        return ""


def extract_text_from_txt(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return _clean(f.read())
    except Exception:
        return ""


def extract_text_from_path(path: str) -> str:
    path_l = path.lower()
    if path_l.endswith(".pdf"):
        return extract_text_from_pdf(path)
    if path_l.endswith(".docx"):
        return extract_text_from_docx(path)
    if path_l.endswith(".txt"):
        return extract_text_from_txt(path)
    return ""


def calculate_match_score(resume_text: str, jd_text: str) -> float:
    vectorizer = TfidfVectorizer(stop_words="english")
    X = vectorizer.fit_transform([resume_text, jd_text])
    sim = cosine_similarity(X[0], X[1])[0][0]
    return sim * 100.0


def _tokenize(text: str) -> List[str]:
    tokens = re.findall(r"[a-zA-Z][a-zA-Z+.#/\-]{1,}", text.lower())
    return [t for t in tokens if t not in ENGLISH_STOP_WORDS and len(t) > 2]


def keyword_coverage(jd_text: str, resume_text: str, top_k: int = 20) -> Dict[str, List[str]]:
    vec = TfidfVectorizer(stop_words="english")
    tfidf = vec.fit_transform([jd_text])
    terms = vec.get_feature_names_out()
    scores = tfidf.toarray()[0]
    ranked = sorted(zip(terms, scores), key=lambda x: x[1], reverse=True)
    top_terms = [t for t, _ in ranked[:top_k]]

    resume_tokens = set(_tokenize(resume_text))

    present = []
    missing = []
    for t in top_terms:
        base = re.sub(r"[+./-]", " ", t).split()[0]
        if t in resume_tokens or base in resume_tokens:
            present.append(t)
        else:
            if re.search(rf"\b{re.escape(base)}\b", resume_text):
                present.append(t)
            else:
                missing.append(t)

    return {"top_k": top_terms, "present": present, "missing": missing}
