from __future__ import annotations
import sys, re, json
from typing import Dict, Tuple, List

WEIGHTS: Dict[str, float] = {
    "python": 1.5, "java": 1.2, "sql": 1.3, "flask": 1.3, "django": 1.3,
    "react": 1.2, "node": 1.1, "docker": 1.2, "kubernetes": 1.5,
    "aws": 1.4, "gcp": 1.3, "azure": 1.3, "rest": 1.1, "graphql": 1.2,
    "pandas": 1.2, "numpy": 1.1, "machine learning": 1.6, "nlp": 1.3,
    "ci/cd": 1.2, "git": 1.0, "linux": 1.1, "microservices": 1.4
}

def normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9\s/+\-\.]", " ", text.lower())

def tokenize(text: str) -> List[str]:
    return [t for t in normalize(text).split() if t]

def score(text: str, jd: str) -> Tuple[float, Dict[str, Dict[str, float]]]:
    tokens_text = set(tokenize(text))
    tokens_jd = set(tokenize(jd))

    present, missing = {}, {}
    total = 0.0

    for k, w in WEIGHTS.items():
        # multi-word support
        in_text = k in " ".join(tokens_text) if " " in k else k in tokens_text
        in_jd = k in " ".join(tokens_jd) if " " in k else k in tokens_jd
        if in_jd and in_text:
            present[k] = {"weight": w}
            total += w
        elif in_jd:
            missing[k] = {"weight": w}

    return total, {"present": present, "missing": missing}

def read_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f: return f.read()

def main():
    if len(sys.argv) < 3:
        print("Usage: python resume_score.py <resume.txt> <job.txt>")
        sys.exit(1)
    resume, job = read_file(sys.argv[1]), read_file(sys.argv[2])
    total, detail = score(resume, job)
    rank = "Excellent" if total >= 10 else "Good" if total >= 6 else "Fair" if total >= 3 else "Low"
    print(json.dumps({
        "score": round(total, 2),
        "rank": rank,
        "present": sorted(detail["present"].keys(), key=lambda k: -WEIGHTS[k]),
        "missing_top": sorted(detail["missing"].keys(), key=lambda k: -WEIGHTS[k])[:8]
    }, indent=2))

if __name__ == "__main__":
    main()
