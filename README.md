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
