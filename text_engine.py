import re
from collections import Counter
import math

STOP = set("""a an the and or but if while with to of in on for from by is are was were be been being it this that these those as at into about than then we our their they them can may might will would should could have has had not no do does did such also using use used""".split())

def clean_text(text):
    return re.sub(r"\s+", " ", text or "").strip()

def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", clean_text(text)) if len(s.split()) > 5]

def keywords(text, n=10):
    words = re.findall(r"[A-Za-z][A-Za-z-]{2,}", text.lower())
    counts = Counter(w for w in words if w not in STOP)
    return [w for w, _ in counts.most_common(n)]

def summarize_text(text, sentence_count=5):
    ss = sentences(text)
    if not ss:
        return "Not enough readable text to summarize. If this is a scanned PDF, add OCR support (see README)."
    freq = Counter(w for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in STOP)
    scored = []
    for i, sentence in enumerate(ss):
        terms = re.findall(r"[a-z]{3,}", sentence.lower())
        score = sum(freq[t] for t in terms) / max(1, math.sqrt(len(terms)))
        scored.append((score, i, sentence))
    chosen = sorted(scored, reverse=True)[:sentence_count]
    return " ".join(s for _, _, s in sorted(chosen, key=lambda x: x[1]))

def classify_text(text):
    terms = set(keywords(text, 30))
    categories = {
        "Computer Science / AI": {"model", "learning", "neural", "algorithm", "data", "network", "intelligence", "training"},
        "Medicine / Biology": {"clinical", "patient", "disease", "protein", "cell", "treatment", "medical"},
        "Business / Economics": {"market", "business", "customer", "economic", "finance", "revenue", "management"},
        "Physics / Engineering": {"energy", "system", "signal", "material", "simulation", "physics", "design"},
        "Social Sciences": {"social", "survey", "policy", "community", "education", "behavior", "society"},
    }
    scores = {label: len(terms & vocab) for label, vocab in categories.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else "General / Unclassified"
