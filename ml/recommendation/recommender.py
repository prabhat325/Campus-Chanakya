"""F6: Personalized student recommender (content-based + interaction hybrid with fallback)."""

from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

CATALOG_ITEMS: list[dict[str, Any]] = [
    {
        "item_id": 1,
        "item_type": "club",
        "title": "Code Crafters Guild",
        "category": "Technical",
        "tags": ["AI/ML", "Coding Club", "Hackathons", "Python"],
        "popularity": 95,
    },
    {
        "item_id": 2,
        "item_type": "club",
        "title": "Chanakya Robotics Society",
        "category": "Technical",
        "tags": ["Robotics", "IoT", "Embedded", "Hardware"],
        "popularity": 88,
    },
    {
        "item_id": 3,
        "item_type": "club",
        "title": "Rhetoric & Debate Society",
        "category": "Literary",
        "tags": ["Debate", "MUN", "Public Speaking"],
        "popularity": 80,
    },
    {
        "item_id": 4,
        "item_type": "club",
        "title": "Natraj Cultural Collective",
        "category": "Cultural",
        "tags": ["Music", "Drama", "Fest"],
        "popularity": 84,
    },
    {
        "item_id": 101,
        "item_type": "event",
        "title": "Avishkar AI & Systems Hackathon",
        "category": "Technical",
        "tags": ["AI/ML", "Hackathons", "Coding Club"],
        "popularity": 92,
    },
    {
        "item_id": 102,
        "item_type": "course",
        "title": "Applied Deep Learning & NLP",
        "category": "Technical",
        "tags": ["AI/ML", "Python", "NLP", "Deep Learning"],
        "popularity": 90,
    },
    {
        "item_id": 103,
        "item_type": "internship",
        "title": "Summer ML Engineering Internship",
        "category": "Career",
        "tags": ["AI/ML", "Python", "Internship"],
        "popularity": 94,
    },
    {
        "item_id": 104,
        "item_type": "event",
        "title": "National Parliamentary Debate Open",
        "category": "Literary",
        "tags": ["Debate", "Public Speaking", "MUN"],
        "popularity": 76,
    },
]

_ACTION_WEIGHTS = {"view": 0.2, "click": 0.4, "bookmark": 0.7, "join": 1.0}


def recommend_items(
    interests: list[str],
    interactions: list[dict[str, Any]],
    catalog: list[dict[str, Any]] | None = None,
    top_k: int = 5,
) -> dict[str, Any]:
    """Rank clubs, events, courses, and internships using interests + interaction history."""
    items = catalog if catalog is not None else CATALOG_ITEMS

    # Build user profile text from explicit interests + previously interacted items
    interacted_tags: list[str] = []
    interaction_boost: dict[tuple[str, int], float] = {}
    for inter in interactions:
        key = (inter["item_type"], int(inter["item_id"]))
        weight = _ACTION_WEIGHTS.get(inter.get("action", "view"), 0.2)
        interaction_boost[key] = interaction_boost.get(key, 0.0) + weight
        for cat_item in items:
            if cat_item["item_type"] == key[0] and int(cat_item["item_id"]) == key[1]:
                interacted_tags.extend(cat_item.get("tags", []))

    profile_tokens = [t.strip() for t in interests if t.strip()] + interacted_tags

    if not profile_tokens:
        # Popular-items fallback when no interests or interactions exist
        ranked = sorted(items, key=lambda x: x.get("popularity", 0), reverse=True)[:top_k]
        return {
            "strategy": "popular_fallback",
            "items": [
                {
                    **item,
                    "score": round(item.get("popularity", 50) / 100.0, 3),
                    "reason": f"Popular in {item['category']}",
                }
                for item in ranked
            ],
        }

    item_docs = [" ".join(it.get("tags", []) + [it["category"], it["title"]]) for it in items]
    profile_doc = " ".join(profile_tokens)

    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform([profile_doc] + item_docs)
    sims = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()

    scored: list[dict[str, Any]] = []
    interest_lower = {i.lower() for i in interests}
    for item, sim in zip(items, sims):
        boost = min(0.5, interaction_boost.get((item["item_type"], int(item["item_id"])), 0.0) * 0.2)
        pop_prior = (item.get("popularity", 50) / 100.0) * 0.1
        total_score = round(float(sim) + boost + pop_prior, 4)

        matched_tags = [t for t in item.get("tags", []) if t.lower() in interest_lower]
        if matched_tags:
            reason = f"Matches your interest in {', '.join(matched_tags[:2])}"
        elif boost > 0:
            reason = "Based on your recent campus activity"
        else:
            reason = f"Recommended in {item['category']}"

        scored.append({**item, "score": total_score, "reason": reason})

    scored.sort(key=lambda x: x["score"], reverse=True)
    return {"strategy": "hybrid", "items": scored[:top_k]}
