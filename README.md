# Get Hired — AI-Powered Job Application Toolkit

A personal job application system built on top of [Claude Code](https://claude.ai/code). It tailors resumes, writes cover letters, researches companies, and generates interview prep — all grounded in a single master resume so nothing is invented.

---

## Features

| Slash command | What it does |
|---|---|
| `/tailor-resume` | Analyzes a JD, maps it to your master resume, and generates a styled one-page `.docx` |
| `/company-research` | Researches a company and saves a focused brief (industry, tech stack, culture, news) |
| `/cover-letter` | Writes a tight 3-paragraph cover letter grounded in your actual experience |
| `/interview-prep` | Generates 5 likely questions with honest answers + 3 questions to ask the interviewer |

---

## How It Works

1. You maintain a single `master-resume.md` — the source of truth for every claim you've ever made on a resume.
2. When you apply to a job, paste the job description and run `/tailor-resume`.
3. Claude analyzes the JD, maps requirements to your master resume (marking true matches, partial matches, and honest gaps), then generates a tailored `data.json` and runs `fill_resume.py` to render a styled Word document.
4. Every application output lives in `applications/<CompanyName_Role>/` so everything stays organized.

The system is strict about honesty: it will never invent a skill, stretch a title, or add a tool you haven't used. If a gap exists, it flags it rather than papers over it.

---

## Folder Structure

```
Get Hired/
├── .claude/
│   └── skills/
│       ├── tailor-resume/
│       │   ├── SKILL.md          # Skill instructions for Claude
│       │   ├── fill_resume.py    # Renders data.json into a styled .docx
│       │   └── data.json         # Schema reference / example for tailored resume JSON
│       ├── company-research/
│       │   └── SKILL.md
│       ├── cover-letter/
│       │   └── SKILL.md
│       └── interview-prep/
│           └── SKILL.md
├── applications/                 # One subfolder per job application (gitignored)
│   └── <CompanyName_Role>/
│       ├── data.json
│       ├── Resume_<Company>_v1.docx
│       ├── Cover_Letter_<Company>.docx
│       ├── Company_Brief_<Company>.md
│       └── Interview_Prep_<Company>.md
├── master-resume.md              # Your source of truth (gitignored — see setup)
├── master-resume.example.md      # Example master resume for John Doe
├── resume-template.docx          # Word style template (gitignored — bring your own)
├── CLAUDE.md                     # Project instructions for Claude Code
└── README.md
```

---

## Setup

### 1. Install dependencies

```bash
pip install docxtpl python-docx
```

### 2. Create your master resume

Copy the example and fill in your own information:

```bash
cp master-resume.example.md master-resume.md
```

Edit `master-resume.md` with your real experience. This file is gitignored so it stays private.

### 3. Provide a Word template

Place your styled `.docx` template at the project root and name it `resume-template.docx` (or update the filename referenced in `fill_resume.py` line 25). The script strips all content from the template and rebuilds the resume using its page margins, fonts, and styles.

### 4. Update paths in the skill files

The skill files under `.claude/skills/` contain hardcoded paths. Update them to match your local path:

- `.claude/skills/tailor-resume/SKILL.md` — update `master-resume.md` path and template path
- `.claude/skills/cover-letter/SKILL.md` — update `master-resume.md` path and output path
- `.claude/skills/interview-prep/SKILL.md` — update `master-resume.md` path and output path
- `.claude/skills/company-research/SKILL.md` — update output path

### 5. Open in Claude Code

```bash
cd "Get Hired"
claude
```

---

## Usage

### Tailor a resume

```
/tailor-resume

[paste job description here]
```

Claude will:
1. Extract requirements from the JD
2. Map each requirement to your master resume (true / partial / missing)
3. Give you an early verdict ("Should you apply?")
4. Build a tailored `data.json` and generate the `.docx`
5. Run an ATS keyword check and honesty report

### Research a company

```
/company-research Stripe
```

Saves a `Company_Brief_Stripe.md` with industry, product, tech stack, recent news, and culture signals.

### Write a cover letter

```
/cover-letter

[paste job description here]
```

Saves a `Cover_Letter_<Company>.docx` — 3 paragraphs, max 250 words, no invented claims.

### Prep for an interview

```
/interview-prep

[paste job description here]
```

Saves an `Interview_Prep_<Company>.md` with 5 likely questions (with answers sourced from your master resume) and 3 questions to ask the interviewer.

---

## Resume Generation Script

`fill_resume.py` renders a `data.json` file into a styled Word document:

```bash
python .claude/skills/tailor-resume/fill_resume.py data.json output.docx
```

The script builds the resume programmatically from XML primitives (no templates engine), so the output is pixel-perfect and always fits on one page.

---

## Design Principles

- **Single source of truth** — everything traces to `master-resume.md`
- **No invention** — gaps are flagged, not hidden
- **One page, always** — hard content budget enforced before font sizes are touched
- **Organized outputs** — one folder per application, everything in one place
- **Reusable** — `data.json` is saved alongside each `.docx` for easy regeneration

---

## Requirements

- [Claude Code](https://claude.ai/code)
- Python 3.8+
- `pip install docxtpl python-docx`
- A Word `.docx` file to use as a style template
