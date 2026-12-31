"""Synthetic 5-label community moderation dataset generator (F5)."""

import random

MODERATION_LABELS = ["toxic", "harassment", "hate", "offensive", "threatening"]

_SAFE_POSTS = [
    "Does anyone have notes from today's Machine Learning lecture on gradient boosting?",
    "Central library will stay open until 11 PM during mid-semester exams.",
    "Looking for teammates for the upcoming Code Crafters hackathon this weekend.",
    "Can seniors share tips for preparing for summer internship interviews?",
    "Great cultural evening at SAC Hall! Loved the theatre performance.",
    "Reminder: Course add/drop deadline is this Friday at 5 PM.",
    "Where is the robotics workshop being held tomorrow?",
    "Happy to share my OS lab setup guide if anyone needs help.",
]

_TAGGED_POSTS: list[tuple[str, dict[str, int]]] = [
    (
        "I will find you outside the hostel and beat you up if you post again.",
        {"toxic": 1, "harassment": 1, "hate": 0, "offensive": 1, "threatening": 1},
    ),
    (
        "Watch your back tonight, I am going to hurt you badly.",
        {"toxic": 1, "harassment": 1, "hate": 0, "offensive": 0, "threatening": 1},
    ),
    (
        "Someone should smash his laptop and threaten him until he drops out.",
        {"toxic": 1, "harassment": 1, "hate": 0, "offensive": 1, "threatening": 1},
    ),
    (
        "I am going to attack the organizers if they cancel the event.",
        {"toxic": 1, "harassment": 0, "hate": 0, "offensive": 0, "threatening": 1},
    ),
    (
        "Stop messaging everyone you pathetic loser, nobody wants you in this college.",
        {"toxic": 1, "harassment": 1, "hate": 0, "offensive": 1, "threatening": 0},
    ),
    (
        "Everyone should bully and humiliate that freshman until they leave.",
        {"toxic": 1, "harassment": 1, "hate": 0, "offensive": 1, "threatening": 0},
    ),
    (
        "People from that background are inferior and should not be allowed on campus.",
        {"toxic": 1, "harassment": 0, "hate": 1, "offensive": 1, "threatening": 0},
    ),
    (
        "Hate speech against minority students is disgusting and unacceptable.",
        {"toxic": 0, "harassment": 0, "hate": 0, "offensive": 0, "threatening": 0},
    ),
    (
        "Those specific regional groups are lazy trash and ruin our department.",
        {"toxic": 1, "harassment": 0, "hate": 1, "offensive": 1, "threatening": 0},
    ),
    (
        "This whole administration is full of idiots and morons.",
        {"toxic": 1, "harassment": 0, "hate": 0, "offensive": 1, "threatening": 0},
    ),
    (
        "What a stupid, garbage assignment from a clueless idiot.",
        {"toxic": 1, "harassment": 0, "hate": 0, "offensive": 1, "threatening": 0},
    ),
]


def generate_moderation_dataset(copies: int = 20, seed: int = 42) -> list[dict]:
    """Generate a balanced multi-label dataset for F5 community moderation."""
    rng = random.Random(seed)
    rows: list[dict] = []

    for i in range(copies):
        for text in _SAFE_POSTS:
            rows.append(
                {
                    "text": f"{text} #{i}",
                    **{lbl: 0 for lbl in MODERATION_LABELS},
                }
            )
        for text, labels in _TAGGED_POSTS:
            rows.append(
                {
                    "text": f"{text} ({i})",
                    **labels,
                }
            )

    rng.shuffle(rows)
    return rows
