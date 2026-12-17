#!/usr/bin/env python3
"""Deterministic APA 7th Edition linter for Markdown and plain-text drafts.

Checks abstract word count, heading hierarchy, DOI/URL formatting, statistical
leading-zero conventions, reference list alphabetization, in-text/reference
cross-matching, and common bias-free language issues.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Finding:
    """Represents a single APA 7th compliance issue or advisory."""

    severity: str  # "error" | "warning"
    category: str
    line: int
    message: str


BIAS_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"\b(his or her|his/her|s/he)\b", re.IGNORECASE),
        "Prefer singular 'they'/'their' over gendered 'his or her' / 's/he'.",
    ),
    (
        re.compile(r"\bthe elderly\b", re.IGNORECASE),
        "Prefer 'older adults' or specific age ranges over 'the elderly'.",
    ),
    (
        re.compile(r"\bthe disabled\b", re.IGNORECASE),
        "Prefer person-first phrasing ('individuals with disabilities') over 'the disabled'.",
    ),
    (
        re.compile(r"\bhomosexuals\b", re.IGNORECASE),
        "Prefer specific affirming terms ('gay men', 'lesbians', 'LGBTQ+ individuals') over 'homosexuals'.",
    ),
    (
        re.compile(r"\b(mankind|chairman|fireman|policeman|stewardess)\b", re.IGNORECASE),
        "Prefer gender-neutral terminology (e.g., 'humanity', 'chairperson', 'firefighter').",
    ),
    (
        re.compile(r"\b(afflicted with|suffers from|wheelchair-bound|confined to a wheelchair)\b", re.IGNORECASE),
        "Avoid victimizing disability phrasing; use neutral descriptors (e.g., 'person who uses a wheelchair').",
    ),
]

YEAR_TOKEN = r"(?:1[5-9]\d{2}|20\d{2}|n\.d\.|in press)[a-z]?"
SURNAME_TOKEN = r"[A-Z][A-Za-zÀ-ÖØ-öø-ÿ'’\-]+(?:\s+[A-Z][A-Za-zÀ-ÖØ-öø-ÿ'’\-]+)?"

PARENTHETICAL_CITE_RE = re.compile(r"\(([^()\n]{3,200})\)")
NARRATIVE_CITE_RE = re.compile(
    rf"\b({SURNAME_TOKEN})(?:\s+(?:and|&)\s+({SURNAME_TOKEN})|\s+et\s+al\.)?\s*\(({YEAR_TOKEN})\)"
)
REF_ENTRY_RE = re.compile(
    rf"^([A-ZÀ-ÖØ-öø-ÿa-z][^(\n]{{1,180}}?)\s*\(({YEAR_TOKEN})\)\."
)


def strip_html_comments(text: str) -> str:
    """Remove HTML comments while preserving line count."""
    return re.sub(
        r"<!--.*?-->",
        lambda m: "\n" * m.group(0).count("\n"),
        text,
        flags=re.DOTALL,
    )


def find_sections(lines: list[str]) -> dict[str, tuple[int, int]]:
    """Map lowercase Markdown heading titles to (start_line_idx, end_line_idx)."""
    headings: list[tuple[int, int, str]] = []
    in_code = False
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = re.match(r"^(#{1,6})\s+(.+?)\s*$", stripped)
        if m:
            headings.append((idx, len(m.group(1)), m.group(2).strip().lower()))

    sections: dict[str, tuple[int, int]] = {}
    for pos, (start_idx, level, title) in enumerate(headings):
        end_idx = len(lines)
        for next_idx, next_level, _ in headings[pos + 1 :]:
            if next_level <= level:
                end_idx = next_idx
                break
        sections.setdefault(title, (start_idx, end_idx))
    return sections


def check_headings(lines: list[str]) -> list[Finding]:
    """Validate APA 7th 5-level Markdown heading hierarchy."""
    findings: list[Finding] = []
    prev_level = 0
    in_code = False
    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = re.match(r"^(#{1,7})\s+(.+?)\s*$", stripped)
        if not m:
            continue
        level = len(m.group(1))
        title = m.group(2).strip()
        if level > 5:
            findings.append(
                Finding(
                    "error",
                    "headings",
                    idx,
                    f"Heading level {level} exceeds APA 7th maximum of 5 heading levels.",
                )
            )
        if prev_level and level > prev_level + 1:
            findings.append(
                Finding(
                    "warning",
                    "headings",
                    idx,
                    f"Skipped heading level (jumped from Level {prev_level} to Level {level}: '{title}').",
                )
            )
        if title.lower() == "introduction":
            findings.append(
                Finding(
                    "warning",
                    "headings",
                    idx,
                    "APA 7th does not use an 'Introduction' heading; repeat the paper title as Level 1 instead.",
                )
            )
        prev_level = min(level, 5)
    return findings


def check_abstract(lines: list[str], sections: dict[str, tuple[int, int]]) -> list[Finding]:
    """Check abstract word count, paragraph count, and Keywords line."""
    findings: list[Finding] = []
    if "abstract" not in sections:
        return findings
    start_idx, end_idx = sections["abstract"]
    body_lines = [ln.rstrip() for ln in lines[start_idx + 1 : end_idx]]
    # Stop before horizontal rule if present
    filtered: list[str] = []
    for ln in body_lines:
        if ln.strip() == "---":
            break
        filtered.append(ln)

    keyword_lines = [i for i, ln in enumerate(filtered) if re.match(r"^\*?Keywords:\*?", ln.strip(), re.I)]
    if not keyword_lines:
        findings.append(
            Finding(
                "warning",
                "abstract",
                start_idx + 1,
                "Abstract section is missing a '*Keywords:*' line.",
            )
        )
        abstract_lines = filtered
    else:
        kw_idx = keyword_lines[0]
        abstract_lines = filtered[:kw_idx]
        kw_text = re.sub(r"^\*?Keywords:\*?\s*", "", filtered[kw_idx].strip(), flags=re.I)
        terms = [t.strip() for t in kw_text.split(",") if t.strip()]
        if not (3 <= len(terms) <= 7):
            findings.append(
                Finding(
                    "warning",
                    "abstract",
                    start_idx + 1 + kw_idx,
                    f"Found {len(terms)} keywords; APA 7th typically recommends 3–5 keywords.",
                )
            )

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", "\n".join(abstract_lines)) if p.strip()]
    if len(paragraphs) > 1:
        findings.append(
            Finding(
                "warning",
                "abstract",
                start_idx + 1,
                f"Abstract has {len(paragraphs)} paragraphs; APA 7th abstracts should be a single unindented paragraph.",
            )
        )
    word_count = len(re.findall(r"\b\w+(?:[-'’]\w+)*\b", " ".join(paragraphs)))
    if word_count and (word_count < 150 or word_count > 250):
        findings.append(
            Finding(
                "warning",
                "abstract",
                start_idx + 1,
                f"Abstract word count is {word_count}; APA 7th recommends 150–250 words (verify journal limits).",
            )
        )
    return findings


def check_inline_patterns(lines: list[str]) -> list[Finding]:
    """Check DOI/URL format, statistical leading zeros, and bias-free language."""
    findings: list[Finding] = []
    in_code = False
    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue

        if re.search(r"\bdoi:\s*10\.", line, re.I) or "dx.doi.org" in line:
            findings.append(
                Finding(
                    "error",
                    "doi-url",
                    idx,
                    "Format DOIs as 'https://doi.org/10....' rather than 'doi:' or 'dx.doi.org'.",
                )
            )
        if re.search(r"\bRetrieved from\s+https?://", line, re.I):
            findings.append(
                Finding(
                    "warning",
                    "doi-url",
                    idx,
                    "APA 7th omits 'Retrieved from' unless providing a retrieval date for a continuously updating source.",
                )
            )
        if re.search(r"https?://\S+\.\s*$", stripped):
            findings.append(
                Finding(
                    "warning",
                    "doi-url",
                    idx,
                    "Do not place a trailing period at the end of a DOI or URL.",
                )
            )

        if re.search(r"(?<![A-Za-z])\*?[pr]\*?\s*[=<>]\s*0\.\d+", line):
            findings.append(
                Finding(
                    "warning",
                    "statistics",
                    idx,
                    "Omit the leading zero for statistics bounded by 1 (e.g., 'p = .034', 'r = .42').",
                )
            )

        for pattern, message in BIAS_PATTERNS:
            if pattern.search(line):
                findings.append(Finding("warning", "bias-free", idx, message))
    return findings


def _normalize_key(surname: str, year: str) -> tuple[str, str]:
    cleaned = re.sub(r"[^a-zà-öø-ÿ\- ]", "", surname.lower()).strip()
    return (cleaned, year.lower().strip())


def _extract_reference_entries(
    lines: list[str], sections: dict[str, tuple[int, int]]
) -> tuple[list[tuple[int, str, str, str]], list[Finding]]:
    """Return (entries as (line_no, full_author_block, first_surname, year), findings)."""
    findings: list[Finding] = []
    ref_section = sections.get("references")
    if not ref_section:
        return [], findings

    start_idx, end_idx = ref_section
    block_lines = lines[start_idx + 1 : end_idx]

    # Group multi-line reference entries separated by blank lines
    entries: list[tuple[int, str]] = []
    buf: list[str] = []
    buf_start = start_idx + 2
    for offset, ln in enumerate(block_lines):
        if not ln.strip():
            if buf:
                entries.append((buf_start, " ".join(s.strip() for s in buf)))
                buf = []
        else:
            if not buf:
                buf_start = start_idx + 2 + offset
            buf.append(ln)
    if buf:
        entries.append((buf_start, " ".join(s.strip() for s in buf)))

    parsed: list[tuple[int, str, str, str]] = []
    prev_sort_key: tuple[str, str] | None = None
    for line_no, entry in entries:
        m = REF_ENTRY_RE.match(entry)
        if not m:
            findings.append(
                Finding(
                    "warning",
                    "references",
                    line_no,
                    f"Reference entry may not match 'Author. (Year).' format: '{entry[:60]}...'",
                )
            )
            continue
        author_part, year = m.group(1).strip(), m.group(2).strip()
        if " and " in author_part and "&" not in author_part and "," in author_part:
            findings.append(
                Finding(
                    "error",
                    "references",
                    line_no,
                    "Use '&' rather than 'and' before the final author in Reference list entries.",
                )
            )
        first_surname = author_part.split(",")[0].strip()
        sort_key = (re.sub(r"[^a-z0-9]", "", first_surname.lower()), year.lower())
        if prev_sort_key and sort_key[0] < prev_sort_key[0]:
            findings.append(
                Finding(
                    "error",
                    "references",
                    line_no,
                    f"Reference list appears out of alphabetical order at '{first_surname}'.",
                )
            )
        prev_sort_key = sort_key
        parsed.append((line_no, author_part, first_surname, year))
    return parsed, findings


def _extract_in_text_citations(lines: list[str], ref_range: tuple[int, int] | None) -> list[tuple[int, str, str]]:
    """Extract (line_no, first_author_surname, year) from body text."""
    citations: list[tuple[int, str, str]] = []
    ref_start, ref_end = ref_range if ref_range else (-1, -1)
    in_code = False

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code or (ref_start != -1 and ref_start <= idx - 1 < ref_end):
            continue

        for m in PARENTHETICAL_CITE_RE.finditer(line):
            content = m.group(1)
            if "personal communication" in content.lower():
                continue
            for segment in content.split(";"):
                seg = segment.strip()
                if "as cited in" in seg.lower():
                    seg = seg.split("as cited in", 1)[1].strip()
                ym = re.search(rf"({YEAR_TOKEN})\s*(?:,\s*(?:pp?|para|sec)\b.*)?$", seg)
                if not ym:
                    continue
                year = ym.group(1)
                authors_str = seg[: ym.start()].rstrip(" ,")
                if not authors_str or not re.match(r"^[A-ZÀ-ÖØ-öø-ÿ\"*]", authors_str):
                    continue
                first_author = re.split(r"\s+(?:&|and|et\s+al\.)", authors_str)[0].split(",")[0].strip(' "*')
                if first_author:
                    citations.append((idx, first_author, year))

        for m in NARRATIVE_CITE_RE.finditer(line):
            first_author = m.group(1).strip()
            year = m.group(3).strip()
            if first_author.lower() in {"table", "figure", "study", "chapter", "section", "appendix"}:
                continue
            citations.append((idx, first_author, year))
    return citations


def check_citation_crosswalk(
    lines: list[str], sections: dict[str, tuple[int, int]]
) -> list[Finding]:
    """Cross-check in-text citations against the References section."""
    parsed_refs, findings = _extract_reference_entries(lines, sections)
    if not parsed_refs:
        return findings

    ref_keys = {_normalize_key(surname, year): line_no for line_no, _, surname, year in parsed_refs}
    in_text = _extract_in_text_citations(lines, sections.get("references"))
    cited_keys: set[tuple[str, str]] = set()

    for line_no, author, year in in_text:
        key = _normalize_key(author, year)
        cited_keys.add(key)
        if key not in ref_keys:
            findings.append(
                Finding(
                    "warning",
                    "cross-check",
                    line_no,
                    f"In-text citation '({author}, {year})' has no matching entry in References.",
                )
            )

    for line_no, _, surname, year in parsed_refs:
        key = _normalize_key(surname, year)
        if key not in cited_keys:
            findings.append(
                Finding(
                    "warning",
                    "cross-check",
                    line_no,
                    f"Reference '{surname} ({year})' is not cited in the body text.",
                )
            )
    return findings


def validate_document(text: str) -> list[Finding]:
    """Run all APA 7th checks on a document string."""
    cleaned = strip_html_comments(text)
    lines = cleaned.splitlines()
    sections = find_sections(lines)

    findings: list[Finding] = []
    findings.extend(check_headings(lines))
    findings.extend(check_abstract(lines, sections))
    findings.extend(check_inline_patterns(lines))
    findings.extend(check_citation_crosswalk(lines, sections))
    findings.sort(key=lambda f: (f.line, f.severity, f.category))
    return findings


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a Markdown/text file for APA 7th style.")
    parser.add_argument("path", type=Path, help="Path to the Markdown or text manuscript.")
    parser.add_argument("--json", action="store_true", help="Output findings as JSON.")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 if any finding is reported.")
    args = parser.parse_args(list(argv) if argv is not None else None)

    if not args.path.is_file():
        print(f"Error: file not found: {args.path}", file=sys.stderr)
        return 2

    findings = validate_document(args.path.read_text(encoding="utf-8"))
    if args.json:
        print(json.dumps([asdict(f) for f in findings], indent=2))
    else:
        if not findings:
            print(f"OK: No APA 7th issues detected in {args.path}")
        else:
            for item in findings:
                print(f"[{item.severity.upper()}] {args.path}:{item.line} ({item.category}) {item.message}")

    has_errors = any(f.severity == "error" for f in findings)
    if args.strict and findings:
        return 1
    return 1 if has_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
