import os
from typing import Dict, List, Any
from dotenv import load_dotenv
import google.generativeai as genai


load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


def analyze_text(text: str) -> Dict[str, Any]:
    """Call Gemini to extract topics, sentiment (-1..1), and interest label."""
    if not GEMINI_API_KEY:
        # Fallback mock for local dev
        return {
            "topics": ["economy", "security"],
            "sentiment": 0.1,
            "interest_label": "undecided",
        }

    model = genai.GenerativeModel("gemini-1.5-pro")
    prompt = (
        "You are analyzing Nigerian voter replies. "
        "Extract a JSON with: topics (array of keywords), sentiment (-1..1), "
        "and interest_label (e.g., 'core_supporter', 'leaning', 'undecided', 'opposition').\n\n"
        f"Text: {text}"
    )
    resp = model.generate_content(prompt)
    # Basic parsing; in production consider robust JSON extraction
    try:
        import json
        data = json.loads(resp.text)
        return data
    except Exception:
        return {"topics": ["general"], "sentiment": 0.0, "interest_label": "undecided"}


def compute_persuasion_score(sentiment: float, interest_label: str) -> int:
    base = 50 + int(sentiment * 30)
    label_bonus = {
        "core_supporter": 30,
        "leaning": 15,
        "undecided": 0,
        "opposition": -20,
    }.get(interest_label, 0)
    return max(0, min(100, base + label_bonus))


def segment_kmeans(features: List[List[float]], n_clusters: int = 5) -> List[int]:
    try:
        from sklearn.cluster import KMeans
        km = KMeans(n_clusters=n_clusters, n_init="auto")
        labels = km.fit_predict(features)
        return labels.tolist()
    except Exception:
        # Fallback: naive segmentation by bucketing first feature
        if not features:
            return []
        mins = min(f[0] for f in features)
        maxs = max(f[0] for f in features)
        span = (maxs - mins) or 1.0
        def bucket(x):
            idx = int(((x - mins) / span) * n_clusters)
            return max(0, min(n_clusters - 1, idx))
        return [bucket(f[0]) for f in features]