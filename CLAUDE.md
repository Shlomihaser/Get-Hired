# Get Hired — Job Application Toolkit

This project is Shlomi Haser's personal job application system. It contains skills, core documents, and output folders for tailoring resumes, writing cover letters, researching companies, and preparing for interviews.

---

## Folder Structure

```
Get Hired/
├── .claude/
│   └── skills/                        # Registered Claude Code skills (slash-command invokable)
│       ├── tailor-resume/
│       │   ├── SKILL.md               # Skill instructions
│       │   ├── fill_resume.py         # Renders data.json into a styled .docx
│       │   └── data.json              # Schema reference for tailored resume JSON
│       ├── company-research/
│       │   └── SKILL.md
│       ├── cover-letter/
│       │   └── SKILL.md
│       └── interview-prep/
│           └── SKILL.md
├── applications/                      # One subfolder per job application
│   └── <CompanyName_Role>/            # e.g. StealthStartup_TechnicalCoFounder
│       ├── data.json                  # Tailored resume data (saved for re-generation)
│       ├── Shlomi_Haser_Resume_<Company>_v1.docx
│       ├── Cover_Letter_<Company>.docx
│       ├── Company_Brief_<Company>.md
│       └── Interview_Prep_<Company>.md
├── master-resume.md                   # Source of truth — all experience, never edit during tailoring
├── shlomi-resume.docx                 # Word template — style reference, never modify
└── CLAUDE.md                          # This file
```

---

## Core Files

| File | Purpose |
|---|---|
| `master-resume.md` | Single source of truth for all experience, projects, skills. Every claim in every output must trace here. |
| `shlomi-resume.docx` | Word style template used by `fill_resume.py`. Never modify. |
| `.claude/skills/tailor-resume/data.json` | Schema reference for the tailored resume JSON. |
| `.claude/skills/tailor-resume/fill_resume.py` | Script that renders `data.json` into a styled `.docx`. |

---

## How Skills Work Here

Skills are registered in `.claude/skills/` — the standard Claude Code location. Invoke with a slash command or natural language.

| Slash command | Natural language |
|---|---|
| `/tailor-resume` | "Tailor my resume" |
| `/company-research` | "Research this company" |
| `/cover-letter` | "Write a cover letter" |
| `/interview-prep` | "Prep me for the interview" |

---

## Output Convention

Every job application lives in `applications/<CompanyName_Role>/`.

- Folder name format: `CompanyName_RoleTitle` (PascalCase, no spaces)
- All outputs for that application (resume, cover letter, brief, interview prep) go in the same folder
- `data.json` is always saved alongside the `.docx` so the resume can be re-generated or edited later
