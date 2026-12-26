"""V10-01: BM25 search over the listed documents; every passage keeps its reference."""

from collections import Counter
import hashlib
import json
import math
import re
import unicodedata

from aquamind.config import PROJECT_ROOT

CORPUS = PROJECT_ROOT / "configs" / "corpus.json"
STOPWORDS = frozenset(
    "a an and are as at be by for from how in is it of on or that the this to what which why with "
    "au aux avec ce ces comment dans de des du elle en est et il je la le les leur ne nous ou par "
    "pas pour pourquoi que quel quelle qui se son sont sur un une vous".split())


def tokens(text):
    folded = unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()
    return [w for w in re.findall(r"[a-z0-9]+", folded) if len(w) > 1 and w not in STOPWORDS]


def passages(root=PROJECT_ROOT, corpus=CORPUS):
    """One passage per markdown section, with source, title, date, heading and file hash."""
    result = []
    for document in json.loads(corpus.read_text(encoding="utf-8"))["documents"]:
        path = root / document["path"]
        if document.get("optional") and not path.is_file():
            continue  # external documents are not in Git
        content = path.read_bytes()
        digest = hashlib.sha256(content.replace(b"\r\n", b"\n")).hexdigest()
        if path.suffix == ".json":  # one text per PDF page
            blocks = [(f"page {n}", page) for n, page in enumerate(json.loads(content), 1)]
        else:
            parts = re.split(r"(?m)^(?=#{1,3} )", content.decode("utf-8"))
            blocks = [(b.strip().split("\n")[0].lstrip("# ").strip(), b) for b in parts]
        for heading, block in blocks:
            text = block.strip()
            # cover and title pages of a PDF carry no content
            minimum = 40 if path.suffix == ".json" else 1
            if len(tokens(text)) >= minimum:
                result.append({"source": document.get("url", document["path"]),
                               "title": document["title"], "date": document["date"],
                               "section": heading, "sha256": digest, "text": text})
    return result


def search(query, items, k=3, k1=1.5, b=0.75):
    """Best passages, or nothing when the question barely matches the documents."""
    terms = set(tokens(query))
    if not terms or not items:
        return []
    counts = [Counter(tokens(p["text"])) for p in items]
    average = sum(sum(c.values()) for c in counts) / len(counts)
    frequency = {t: sum(t in c for c in counts) for t in terms}
    needed = min(2, len(terms))
    scored = []
    for passage, count in zip(items, counts):
        matched = [t for t in terms if t in count]
        if len(matched) < needed:
            continue
        length = sum(count.values())
        score = sum(
            math.log(1 + (len(items) - frequency[t] + 0.5) / (frequency[t] + 0.5))
            * count[t] * (k1 + 1) / (count[t] + k1 * (1 - b + b * length / average))
            for t in matched)
        scored.append({**passage, "score": round(score, 3)})
    return sorted(scored, key=lambda p: -p["score"])[:k]
