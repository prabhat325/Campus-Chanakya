"""Pure-Python A4 PDF generator for 5-question coursework assignments."""

from __future__ import annotations

import textwrap


def _pdf_escape(text: str) -> str:
    """Escape special characters for PDF literal strings using Latin-1/ASCII safe text."""
    normalized = (
        text.replace("\u2014", "-")
        .replace("\u2013", "-")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2022", "*")
    )
    ascii_text = normalized.encode("latin-1", errors="replace").decode("latin-1")
    return ascii_text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build_default_questions(title: str, subject_code: str, description: str) -> list[str]:
    """Generate 5 structured fallback questions when custom questions are not stored."""
    topic = title.split("—")[0].strip() if "—" in title else title
    return [
        f"Explain the fundamental concepts and theoretical principles behind {topic} ({subject_code}).",
        f"Formulate a structured analytical model or algorithm addressing: {description}",
        f"Derive or demonstrate a step-by-step worked example applying {topic} to a practical engineering problem.",
        f"Compare two alternative approaches or design trade-offs relevant to {topic}, highlighting time, cost, or accuracy.",
        f"Discuss real-world constraints, edge cases, and verification methods for {topic} in modern systems.",
    ]


def generate_assignment_pdf(
    *,
    title: str,
    subject_code: str,
    branch: str,
    semester: int,
    due_date: str,
    description: str,
    teacher_name: str | None,
    questions: list[str],
) -> bytes:
    """Render an A4 PDF containing assignment metadata and 5 numbered questions."""
    effective_questions = [q.strip() for q in questions if q and q.strip()][:5]
    if len(effective_questions) < 5:
        defaults = build_default_questions(title, subject_code, description)
        effective_questions.extend(defaults[len(effective_questions) : 5])

    # Build drawing operations using (font, size, text, y_step) tuples
    lines: list[tuple[str, int, str, int]] = []
    lines.append(("F2", 16, "CAMPUS CHANAKYA - COURSEWORK ASSIGNMENT", 24))
    lines.append(("F1", 10, f"Subject: {subject_code}   |   Department: {branch} (Semester {semester})", 15))
    lines.append(("F1", 10, f"Due Date: {due_date}   |   Faculty: {teacher_name or 'Department Faculty'}", 18))

    for wrapped in textwrap.wrap(f"Title: {title}", width=82):
        lines.append(("F2", 12, wrapped, 16))
    lines.append(("F1", 10, "", 6))

    for wrapped in textwrap.wrap(f"Overview: {description}", width=88):
        lines.append(("F1", 10, wrapped, 14))
    lines.append(("F2", 10, "Instructions: Answer all 5 questions clearly. Upload your solution PDF before the deadline.", 20))

    for idx, q_text in enumerate(effective_questions, start=1):
        wrapped_q = textwrap.wrap(f"Q{idx}. {q_text}", width=84)
        for line_idx, part in enumerate(wrapped_q):
            font = "F2" if line_idx == 0 else "F1"
            lines.append((font, 11, part, 15))
        lines.append(("F1", 10, "", 10))

    # Paginate into A4 pages (595 x 842 pt)
    pages_ops: list[list[str]] = []
    current_ops: list[str] = []
    y = 785
    margin_left = 50

    for font, size, text, step in lines:
        if y < 65:
            pages_ops.append(current_ops)
            current_ops = []
            y = 785
        if text:
            escaped = _pdf_escape(text)
            current_ops.append(f"BT /{font} {size} Tf {margin_left} {y} Td ({escaped}) Tj ET")
        y -= step

    if current_ops or not pages_ops:
        pages_ops.append(current_ops)

    # Assemble PDF 1.4 objects
    objects: list[bytes] = []

    def add_obj(body: bytes) -> int:
        objects.append(body)
        return len(objects)

    catalog_id = add_obj(b"")  # placeholder 1
    pages_id = add_obj(b"")    # placeholder 2
    font_regular_id = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    font_bold_id = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")

    page_ids: list[int] = []
    total_pages = len(pages_ops)
    for page_num, ops in enumerate(pages_ops, start=1):
        footer = f"BT /F1 9 Tf 50 32 Td (Campus Chanakya Academic Portal - Page {page_num} of {total_pages}) Tj ET"
        stream_data = "\n".join(ops + [footer]).encode("latin-1", errors="replace")
        content_id = add_obj(
            f"<< /Length {len(stream_data)} >>\nstream\n".encode("ascii")
            + stream_data
            + b"\nendstream"
        )
        page_id = add_obj(
            (
                f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 595 842] "
                f"/Resources << /Font << /F1 {font_regular_id} 0 R /F2 {font_bold_id} 0 R >> >> "
                f"/Contents {content_id} 0 R >>"
            ).encode("ascii")
        )
        page_ids.append(page_id)

    kids_str = " ".join(f"{pid} 0 R" for pid in page_ids)
    objects[pages_id - 1] = f"<< /Type /Pages /Kids [{kids_str}] /Count {len(page_ids)} >>".encode("ascii")
    objects[catalog_id - 1] = f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("ascii")

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets: list[int] = [0]
    for idx, obj_body in enumerate(objects, start=1):
        offsets.append(len(out))
        out.extend(f"{idx} 0 obj\n".encode("ascii"))
        out.extend(obj_body)
        out.extend(b"\nendobj\n")

    xref_pos = len(out)
    out.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    out.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode("ascii"))

    out.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF\n"
        ).encode("ascii")
    )
    return bytes(out)
