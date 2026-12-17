# APA Writing Style (APA 7th Edition Agent Skill)

An [Agent Skills](https://agentskills.io) and [Claude Code Plugin Marketplace](https://docs.anthropic.com/en/docs/claude-code/plugins) package implementing **APA 7th Edition** academic writing, formatting, citation, bias-free language, and research ethics guidelines.

## What This Skill Covers

- **Manuscript Structure & Formatting:** Student vs. professional title pages, running heads, abstracts (150–250 words) & keywords, 5-level heading hierarchy, IMRaD sections, theses/dissertations, and digital presentations.
- **Citations & References:** Parenthetical and narrative in-text citations, 3+ author `et al.` rules, short vs. ≥ 40-word block quotes, personal communications & Indigenous Oral Traditions, alphabetized reference lists (up to 20 authors; 19 + `. . .` + last for 21+), `https://doi.org/` formatting, and source-type templates.
- **Writing Style & Grammar:** Active vs. passive voice, first-person vs. third-person usage, section-consistent verb tenses, parallelism, numbers, abbreviations, italics, and capitalization.
- **Bias-Free & Inclusive Language:** Singular `they`, racial/ethnic/Indigenous capitalization, person-first and community-preferred disability phrasing, age-neutral descriptions, and LGBTQ+ affirming language.
- **Tables, Figures & Data Reporting:** Borderless-vertical APA tables, table/figure notes (`Note.`, superscript `a`, `*p < .05`), figure production specs, statistical symbols, effect sizes + 95% CIs, and leading-zero rules.
- **Ethics & Publication Practices:** Plagiarism/self-plagiarism rules, copyright & Fair Use, IRB/informed consent, CRediT contributor roles, masked review, predatory journal checks, and Response to Reviewers workflows.
- **Automated Linter (`validate_apa.py`):** Zero-dependency Python checker for Markdown/text drafts.

## Installation

### Claude Code (Marketplace & Plugin)

```text
/plugin marketplace add danielfreire-dev/APA-Writing-Style
/plugin install apa-writing-style@apa-writing-style
```

### Skills CLI (`skills.sh` — Claude Code, Cursor, Codex, Antigravity, Gemini CLI, etc.)

```bash
npx skills add danielfreire-dev/APA-Writing-Style
```

### Manual Installation

Copy `skills/apa-writing-style/` into your agent's skills directory:

- **Project-scoped (Agent Skills / Antigravity / Codex):** `.agents/skills/apa-writing-style/`
- **Project-scoped (Claude Code):** `.claude/skills/apa-writing-style/`
- **Global (Claude Code):** `~/.claude/skills/apa-writing-style/`
- **Global (Agent Skills):** `~/.agents/skills/apa-writing-style/`

## Repository Structure

```text
.
├── .claude-plugin/
│   ├── marketplace.json                         # Claude Marketplace catalog
│   └── plugin.json                              # Claude Code plugin manifest
├── skills/
│   └── apa-writing-style/
│       ├── SKILL.md                             # Main skill instructions & workflows
│       ├── assets/
│       │   └── manuscript-template.md           # Starter APA 7th Markdown template
│       ├── references/
│       │   ├── bias-free-language.md
│       │   ├── citations-and-references.md
│       │   ├── ethics-publication-and-genres.md
│       │   ├── manuscript-and-formatting.md
│       │   ├── tables-figures-and-data.md
│       │   └── writing-style-and-grammar.md
│       └── scripts/
│           └── validate_apa.py                  # Deterministic APA 7th Markdown linter
├── LICENSE                                      # Apache-2.0
└── README.md
```

## Validating a Draft Locally

```bash
python3 skills/apa-writing-style/scripts/validate_apa.py path/to/manuscript.md
# JSON output or strict non-zero exit on warnings:
python3 skills/apa-writing-style/scripts/validate_apa.py path/to/manuscript.md --json --strict
```

## License

Licensed under the [Apache License 2.0](./LICENSE).
