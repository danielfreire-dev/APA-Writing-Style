---
name: apa-writing-style
description: >-
  Drafts, formats, edits, and audits academic papers, manuscripts, literature
  reviews, citations, reference lists, tables, and figures according to APA 7th
  Edition guidelines. Use when the user asks to write or convert text to APA
  style, format in-text citations or references, set up a student or
  professional title page and abstract, apply bias-free language, report
  statistics/tables/figures in APA format, or review a manuscript for APA 7th
  compliance.
license: Apache-2.0
metadata:
  author: Daniel Freire
  version: "1.0.0"
---

# APA 7th Edition Writing Style

Apply Publication Manual of the American Psychological Association (7th ed.) standards across manuscript structure, prose style, bias-free language, author–date citations, reference lists, data reporting, and scholarly ethics.

## When to Load Reference Guides

Read only the specific reference file(s) relevant to the user's task:

- **Paper layout, title pages, abstract, 5-level headings, IMRaD, slides:** [manuscript-and-formatting.md](./references/manuscript-and-formatting.md)
- **In-text citations, quoting/paraphrasing, DOIs/URLs, reference templates:** [citations-and-references.md](./references/citations-and-references.md)
- **Grammar, voice, tense, numbers, abbreviations, italics, capitalization:** [writing-style-and-grammar.md](./references/writing-style-and-grammar.md)
- **Inclusive terminology, person-first/identity-first language, bias audit:** [bias-free-language.md](./references/bias-free-language.md)
- **Tables, figures, statistical symbols, leading zeros, qualitative reporting:** [tables-figures-and-data.md](./references/tables-figures-and-data.md)
- **Plagiarism, copyright/fair use, IRB/CRediT, peer review, CVs/grants:** [ethics-publication-and-genres.md](./references/ethics-publication-and-genres.md)
- **Starter Markdown skeleton:** [manuscript-template.md](./assets/manuscript-template.md)

## Workflows

### 1. Drafting or Formatting a New APA 7th Document
1. **Clarify paper type** (student vs. professional/journal manuscript, empirical study, literature review, lab report, thesis/dissertation, or presentation) if not obvious from the prompt. Use student conventions by default for coursework.
2. **Apply structure & title page** using [manuscript-template.md](./assets/manuscript-template.md) and [manuscript-and-formatting.md](./references/manuscript-and-formatting.md) (no running head for student papers; ALL-CAPS running head ≤ 50 chars without `"Running head:"` label for professional papers).
3. **Write with APA prose & bias-free standards** per [writing-style-and-grammar.md](./references/writing-style-and-grammar.md) and [bias-free-language.md](./references/bias-free-language.md) (active voice, first-person `"I"`/`"we"` for author actions, consistent section verb tenses, singular `"they"`, person-first/community-preferred descriptors).
4. **Format citations, references, tables, and figures** using [citations-and-references.md](./references/citations-and-references.md) and [tables-figures-and-data.md](./references/tables-figures-and-data.md). Never fabricate DOIs, page numbers, or references—mark missing metadata explicitly as `[MISSING: ...]` for the user to supply.
5. **Run the automated check** on Markdown/text drafts when a shell is available:
   ```bash
   python3 scripts/validate_apa.py <path-to-draft.md>
   ```

### 2. Auditing or Converting an Existing Draft
1. **Run `scripts/validate_apa.py`** (if working on a file) to catch mechanical issues: missing reference/in-text cross-matches, APA 6th leftovers (`Retrieved from`, `doi:` prefixes, missing `https://doi.org/`), abstract word count outside 150–250 words, invalid heading skips, generic gendered pronouns, or non-inclusive labels.
2. **Perform a manual compliance review** across:
   - **Title Page & Abstract:** Correct elements for student vs. professional, unindented single-paragraph abstract, italicized *`Keywords:`* with 3–5 lowercase comma-separated terms.
   - **Headings:** Valid 5-level hierarchy (no skipped levels; full paper title repeated bold/centered as the Introduction's Level 1 heading rather than `"Introduction"`).
   - **Citations & References:** 3+ authors use `et al.` from first citation; `&` inside parentheses vs. `"and"` in narrative text; block quotes ≥ 40 words indented without quote marks and period before parenthetical; alphabetized references with 0.5-in. hanging indent, sentence-case article/book titles, up to 20 authors listed (`19 + . . . + last` for 21+).
   - **Tables, Figures & Stats:** Bold `Table N` / `Figure N` + italic Title Case title; horizontal table rules only; `Note.` below; italicized stats (*M*, *SD*, *t*, *F*, *p*, *d*); no leading zero when metric ≤ 1 (*p* < .001, *r* = .42).
   - **Bias-Free Language & Ethics:** Specific, respectful phrasing; primary-source citations over secondary (`as cited in`) wherever possible; personal communications cited in text only.
3. **Output concrete revisions** or apply edits directly, then re-run `scripts/validate_apa.py` to verify zero remaining automated warnings.

## Essential APA 7th Quick Rules (High-Error Areas)

- **3+ Authors In-Text:** Use `et al.` from the **very first** citation: `(Lee et al., 2019)` / `Lee et al. (2019)`. (Do not list all authors on first mention—that was APA 6th.)
- **Reference Authors (20 vs. 21+):** List up to **20 authors** (`&` before the 20th). For **21+ authors**, list the first 19, then `. . .`, then the final author (no `&`).
- **DOIs & URLs:** Always format DOIs as `https://doi.org/10.xxxx/...`. Never write `doi:10...` or `"Retrieved from"` (unless a retrieval date is required for an unarchived, continuously changing source). No trailing period after a DOI or URL.
- **Title Casing:** **Title Case** in paper titles, headings (Levels 1–5), journal titles, and table/figure titles. **Sentence case** for article, chapter, book, report, and webpage titles in the References list.
- **Quotations:** `< 40 words` in `"double quotes"` (`"..." (Author, 2020, p. 12).`); `≥ 40 words` as an indented block quote with no quotation marks and the period *before* `(Author, 2020, p. 12)`.
- **Leading Zeros in Statistics:** Omit before decimals for statistics bounded by ±1 (*p* = .034, *r* = .51, α = .84); include when values can exceed 1 (*M* = 0.72, *d* = 0.45).
- **Personal Communications:** Cite in text only—`(J. Smith, personal communication, August 8, 2019)`—never in the Reference list.
