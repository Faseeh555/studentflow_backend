import json
import pickle
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

from .text import clean_text

ARTIFACTS_DIR = Path(__file__).resolve().parent.parent / "artifacts"


class UnrecognisedSkillsError(ValueError):
    pass


class StudentFlowEngine:
    def __init__(self, artifacts_dir: Path = ARTIFACTS_DIR) -> None:
        self.model = joblib.load(artifacts_dir / "career_model.joblib")

        skills_payload = json.loads(
            (artifacts_dir / "skills.json").read_text(encoding="utf-8")
        )
        self.mapping: Dict[str, str] = skills_payload.get("mapping", {})
        self.occupations: Dict[str, List[Dict[str, str]]] = skills_payload.get(
            "occupations", {}
        )

        rec_path = artifacts_dir / "internship_recommender.pkl"
        try:
            rec = joblib.load(rec_path)
        except Exception:
            with rec_path.open("rb") as f:
                rec = pickle.load(f)

        self.intern_vectorizer = rec.get("vectorizer")
        self.intern_matrix = rec.get("matrix")
        self.intern_df = self._extract_dataframe(rec)

    @staticmethod
    def _extract_dataframe(rec: Dict[str, Any]) -> pd.DataFrame:
        for key in ("df", "internships", "data"):
            val = rec.get(key)
            if isinstance(val, pd.DataFrame):
                return val
        for val in rec.values():
            if isinstance(val, pd.DataFrame):
                return val
        return pd.DataFrame()

    def _has_known_vocab(self, cleaned: str) -> bool:
        tfidf = self.model.named_steps.get("tfidf")
        if tfidf is None:
            return bool(cleaned)
        vec = tfidf.transform([cleaned])
        return vec.nnz > 0

    def predict_category(self, skills: List[str]) -> str:
        joined = ", ".join(s.strip() for s in skills if s.strip())
        cleaned = clean_text(joined)
        if not cleaned or not self._has_known_vocab(cleaned):
            raise UnrecognisedSkillsError("Skills not recognised")
        return str(self.model.predict([cleaned])[0])

    def compute_skill_gap(
        self, skills: List[str], category: str
    ) -> Optional[Dict[str, Any]]:
        occupation = self.mapping.get(category)
        if not occupation or occupation not in self.occupations:
            return None

        req_items = self.occupations[occupation]
        if not req_items:
            return None

        user_set = {clean_text(s) for s in skills if clean_text(s)}
        have: List[str] = []
        missing: List[str] = []

        for item in req_items:
            key = clean_text(item.get("key") or item.get("name", ""))
            display = item.get("name") or key
            if key in user_set:
                have.append(display)
            else:
                missing.append(display)

        total = len(req_items)
        readiness = round(100.0 * len(have) / total, 1) if total else 0.0
        return {
            "readiness_percent": readiness,
            "have": have,
            "missing": missing,
        }

    def recommend_internships(
        self, skills: List[str], category: str, top_n: int = 5
    ) -> List[Dict[str, Any]]:
        if (
            self.intern_vectorizer is None
            or self.intern_matrix is None
            or self.intern_df.empty
        ):
            return []

        query = clean_text(f"{category} {' '.join(skills)}")
        scores = cosine_similarity(
            self.intern_vectorizer.transform([query]), self.intern_matrix
        ).ravel()

        top_idx = scores.argsort()[::-1][:top_n]
        top_idx = [i for i in top_idx if scores[i] > 0]

        results: List[Dict[str, Any]] = []
        for idx in top_idx:
            row = self.intern_df.iloc[idx]
            city = row.get("location_city")
            country = row.get("location_country")
            loc_parts = [str(p).strip() for p in (city, country) if pd.notna(p) and str(p).strip()]
            location = ", ".join(loc_parts) if loc_parts else None

            company_val = row.get("employer_name")
            company = str(company_val).strip() if pd.notna(company_val) and str(company_val).strip() else None

            url_val = row.get("posting_url") or row.get("application_url")
            url = str(url_val).strip() if pd.notna(url_val) and str(url_val).strip() else None

            results.append(
                {
                    "title": str(row.get("title", "")).strip(),
                    "company": company,
                    "location": location,
                    "url": url,
                    "match_score": round(float(scores[idx]), 3),
                }
            )
        return results

    def analyze(self, skills: List[str]) -> Dict[str, Any]:
        category = self.predict_category(skills)
        gap = self.compute_skill_gap(skills, category)
        internships = self.recommend_internships(skills, category)
        return {
            "category": category,
            "skill_gap": gap,
            "internships": internships,
        }
