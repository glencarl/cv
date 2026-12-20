# cv
curriculum vitae, resume, activities of Glen D. Carl

- Github Profile: <https://github.com/glencarl>
- Stackoverflow Profile: <https://stackoverflow.com/users/1480918/zerocog>
- LinkedIn: <https://www.linkedin.com/in/glencarl>
- Contract Me at: <https://www.zerocog.us>

## Purpose of Repository

- Find opportunities from sharing past and present activities
- Share skill sets for those seeking similar skills
- Develop community of shared interests
- Explore the use of current technologies to help discover opportunities

## Discovery

- Use of github to showcase skills
- Use of artificial intelligence tools to refactor skill summaries
- Develop various resumes to discover market effectiveness
- Develop portofolios to discover market effectiveness

## Training

- Provide how to guides
- Share lessons learned
- Share tips for effectiveness on skill marketing

## Resumes

| File | What it is |
| --- | --- |
| [GlenCarl-Resume-2027.pdf](GlenCarl-Resume-2027.pdf) | Skills-first resume, 2 pages: New Skills, then Experience |
| [GlenCarl-Resume-2027-1page.pdf](GlenCarl-Resume-2027-1page.pdf) | One-page summary |
| [GlenCarl-Resume-2027-Chronological.pdf](GlenCarl-Resume-2027-Chronological.pdf) | Full reverse-chronological resume for government contract proposals |
| [archive/](archive/) | The 2025 resumes these were built from |

Public download links, served from buonvia.com (also linked from the
[VIA Glen page](https://www.buonvia.com/viaglen/)):

- <https://www.buonvia.com/viaglen/resume/GlenCarl-Resume-2027.pdf>
- <https://www.buonvia.com/viaglen/resume/GlenCarl-Resume-2027-1page.pdf>
- <https://www.buonvia.com/viaglen/resume/GlenCarl-Resume-2027-Chronological.pdf>

All three come from one source, `resume/resume.html` with `resume/resume.css`
(fonts: Inter, SIL Open Font License, in `resume/fonts/`). Elements with a
`v-full`, `v-1page` or `v-chrono` class appear only in those versions.
Placeholders for facts still to confirm are HTML comments marked `TODO(Glen)`
and never reach a PDF.

Build them with headless Google Chrome or Chromium (set `CHROME` if it is not
found). After rendering, `scripts/fix_pdf_text.py` maps Inter's alternate
glyphs (single-storey a, open and tabular digits) to real characters in the
PDF text layer, so every PDF reader and ATS parser extracts the right text:

```
pip install pymupdf fonttools brotli   # once, for the text fix, checks and previews
scripts/build_resume.sh            # write the three PDFs
scripts/build_resume.sh --check    # page counts, heading order, fonts, links
scripts/build_resume.sh --preview  # also PNG previews in resume/preview/
```

### Updating the resumes

After rebuilding with `scripts/build_resume.sh` and merging here, refresh the
buonvia.com copies with `scripts/sync_resumes.sh` in
[glencarl/myportal](https://github.com/glencarl/myportal) (PR into `develop`).

## Build the docs

Needs Python 3.13 or newer (the pinned Sphinx requires it).

```
pip install -r docs/requirements.txt
sphinx-build -W -b html docs/source docs/build/html
```

## Conventions

- Issues use the shared `glencarl` [label scheme](https://github.com/glencarl/theology/blob/main/LABELS.md) (this repo takes the core labels only).
- Changes land through pull requests into `main`. There is no `develop` branch; the code here is minimal.
- Releases are tagged `X.Y.Z` with a GitHub Release, and `version` / `release` in `docs/source/conf.py` match the tag.
- `resources/` holds local reference material and is never committed: this repository is public.
