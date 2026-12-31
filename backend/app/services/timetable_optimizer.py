"""F7: Timetable constraint checker and Genetic Algorithm optimiser."""

import random
from typing import Any

DEFAULT_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
DEFAULT_TIMES = [
    ("09:00", "10:00"),
    ("10:00", "11:00"),
    ("11:00", "12:00"),
    ("14:00", "15:00"),
    ("15:00", "16:00"),
]


def count_clashes(
    schedule: list[dict[str, Any]],
    unavailable_slots: set[tuple[int, str, str]] | None = None,
) -> int:
    """Count hard-constraint violations: faculty, room, batch clashes, and availability."""
    clashes = 0
    seen_faculty: set[tuple[int, str, str]] = set()
    seen_room: set[tuple[str, str, str]] = set()
    seen_batch: set[tuple[str, int, str, str, str]] = set()
    unavail = unavailable_slots or set()

    for slot in schedule:
        day = slot["day_of_week"]
        start = slot["start_time"]
        room = slot["room"]
        teacher_id = slot.get("teacher_id")

        if teacher_id is not None:
            f_key = (int(teacher_id), day, start)
            if f_key in seen_faculty or f_key in unavail:
                clashes += 1
            seen_faculty.add(f_key)

        r_key = (room, day, start)
        if r_key in seen_room:
            clashes += 1
        seen_room.add(r_key)

        b_key = (slot["branch"], int(slot["semester"]), slot["batch"], day, start)
        if b_key in seen_batch:
            clashes += 1
        seen_batch.add(b_key)

        # Lab sessions must be placed in lab rooms when room_type metadata is provided
        if slot.get("slot_type") == "lab" and slot.get("room_type") == "lecture":
            clashes += 1

    return clashes


def optimize_timetable(
    courses: list[dict[str, Any]],
    rooms: list[dict[str, Any]],
    unavailable_slots: set[tuple[int, str, str]] | None = None,
    generations: int = 80,
    population_size: int = 30,
    seed: int | None = None,
) -> dict[str, Any]:
    """Generate a clash-free draft timetable using a Genetic Algorithm."""
    if not courses or not rooms:
        return {"draft": [], "clashes": 0, "generations_run": 0}

    rng = random.Random(seed) if seed is not None else random.Random()
    lecture_rooms = [r for r in rooms if r.get("room_type", "lecture") == "lecture"] or rooms
    lab_rooms = [r for r in rooms if r.get("room_type") == "lab"] or rooms

    def random_individual() -> list[dict[str, Any]]:
        ind: list[dict[str, Any]] = []
        for course in courses:
            day = rng.choice(DEFAULT_DAYS)
            start, end = rng.choice(DEFAULT_TIMES)
            pool = lab_rooms if course.get("slot_type") == "lab" else lecture_rooms
            room_obj = rng.choice(pool)
            ind.append(
                {
                    **course,
                    "day_of_week": day,
                    "start_time": start,
                    "end_time": end,
                    "room": room_obj["room_code"],
                    "room_type": room_obj.get("room_type", "lecture"),
                }
            )
        return ind

    population = [random_individual() for _ in range(population_size)]
    best_ind = population[0]
    best_clashes = count_clashes(best_ind, unavailable_slots)

    gens_run = 0
    for gen in range(1, generations + 1):
        gens_run = gen
        scored = sorted(
            ((count_clashes(ind, unavailable_slots), ind) for ind in population),
            key=lambda pair: pair[0],
        )
        if scored[0][0] < best_clashes:
            best_clashes, best_ind = scored[0]
        if best_clashes == 0:
            break

        elites = [ind for _, ind in scored[: max(2, population_size // 4)]]
        next_pop = list(elites)

        while len(next_pop) < population_size:
            p1 = rng.choice(elites)
            p2 = rng.choice(elites)
            cut = rng.randint(0, len(courses) - 1) if len(courses) > 1 else 0
            child = [dict(s) for s in (p1[: cut + 1] + p2[cut + 1 :])]

            # Mutate one random gene
            if child and rng.random() < 0.45:
                idx = rng.randrange(len(child))
                child[idx]["day_of_week"] = rng.choice(DEFAULT_DAYS)
                start, end = rng.choice(DEFAULT_TIMES)
                child[idx]["start_time"] = start
                child[idx]["end_time"] = end
                pool = lab_rooms if child[idx].get("slot_type") == "lab" else lecture_rooms
                room_obj = rng.choice(pool)
                child[idx]["room"] = room_obj["room_code"]
                child[idx]["room_type"] = room_obj.get("room_type", "lecture")

            next_pop.append(child)
        population = next_pop

    clean_draft = [
        {k: v for k, v in slot.items() if k != "room_type"}
        for slot in best_ind
    ]
    return {
        "draft": clean_draft,
        "clashes": best_clashes,
        "generations_run": gens_run,
    }
