"""Labelled 7-category campus notice dataset generator (explicitly synthetic)."""

import random

NOTICE_CATEGORIES = [
    "Examination",
    "Placement",
    "Internship",
    "Scholarship",
    "Events",
    "Academic Deadlines",
    "Administration",
]

_TEMPLATES: dict[str, list[str]] = {
    "Examination": [
        "Mid-semester examination schedule for {dept} semester {sem} released. Admit cards mandatory at exam hall {room}.",
        "End-semester theory and practical examination seating plan published. Report 15 minutes before exam start.",
        "Supplementary and back-paper examination form submission open until {date}.",
        "Re-evaluation and answer script inspection window for semester {sem} exams closes on {date}.",
        "Revised date sheet for {dept} mid-term exams due to holiday rescheduling.",
    ],
    "Placement": [
        "Pre-placement talk by {company} for final-year {dept} students on {date} in Auditorium A.",
        "Campus recruitment drive for Software Engineer FTE role; minimum CGPA 7.5 required. Register before {date}.",
        "Shortlisted candidates for {company} technical interview round 2 announced by Training & Placement Cell.",
        "Mock interview and resume review clinic for graduating batch by Placement Office.",
        "Final placement offer letters and joining instructions for selected {dept} graduates.",
    ],
    "Internship": [
        "Summer internship applications open at {company} for pre-final year {dept} students; stipend included.",
        "Six-month industrial internship portal registration deadline is {date}. Submit NOC request early.",
        "Research internship opportunity in AI and Systems Lab for 3rd-year undergraduates.",
        "Internship evaluation viva and project report submission schedule for summer trainees.",
        "Call for applications: Paid winter internship in Data Engineering; apply by {date}.",
    ],
    "Scholarship": [
        "Merit-cum-means scholarship renewal forms for academic year 2026-27 due by {date}.",
        "National Scholarship Portal (NSP) verification window open at Student Welfare Section.",
        "Tuition fee waiver and financial aid applications invited for eligible undergraduate students.",
        "State government post-matric scholarship biometric verification schedule.",
        "Alumni Endowment Excellence Scholarship nominations open for top {dept} rankers.",
    ],
    "Events": [
        "Annual technical fest Avishkar & Code Crafters Hackathon registrations open until {date}.",
        "Cultural evening and theatre showcase by Natraj Collective this Friday at SAC Hall.",
        "Guest lecture on Quantum Computing and Cryptography in Seminar Hall {room}.",
        "Inter-hostel chess and athletics championship fixtures announced by Sports Council.",
        "Workshop on Robotics and ROS2 hosted by Chanakya Robotics Society.",
    ],
    "Academic Deadlines": [
        "Last date for course registration and add/drop of open electives is {date}.",
        "Final-year B.Tech project synopsis and guide allocation form submission deadline: {date}.",
        "Thesis draft upload and plagiarism check clearance required before {date}.",
        "Semester fee payment and late-fine waiver deadline extended to {date}.",
        "Mandatory laboratory record submission and attendance lock date: {date}.",
    ],
    "Administration": [
        "Updated central library timings and biometric entry rules issued by Dean Academics.",
        "Hostel allotment and room-change circular from Chief Warden Office.",
        "Campus Wi-Fi maintenance scheduled this Sunday from 2:00 AM to 5:00 AM.",
        "Issue of duplicate ID cards and bonafide certificate guidelines from Registrar Office.",
        "Republic Day flag hoisting ceremony and campus holiday notification.",
    ],
}

_DEPTS = ["CSE", "ECE", "EE", "ME", "CE", "CHE"]
_COMPANIES = ["Google Cloud", "Microsoft", "Atlassian", "Qualcomm", "NVIDIA", "Oracle"]
_DATES = ["2027-01-15", "2027-01-22", "2027-02-05", "2027-02-18", "2027-03-01"]
_ROOMS = ["LH-101", "LH-204", "AB-3", "CS-102"]


def generate_notice_dataset(samples_per_category: int = 45, seed: int = 42) -> list[dict[str, str]]:
    """Generate a balanced synthetic notice dataset across all 7 categories."""
    rng = random.Random(seed)
    rows: list[dict[str, str]] = []

    for category, templates in _TEMPLATES.items():
        for i in range(samples_per_category):
            tpl = templates[i % len(templates)]
            text = tpl.format(
                dept=rng.choice(_DEPTS),
                sem=rng.randint(2, 8),
                company=rng.choice(_COMPANIES),
                date=rng.choice(_DATES),
                room=rng.choice(_ROOMS),
            )
            rows.append({"text": text, "category": category})

    rng.shuffle(rows)
    return rows
