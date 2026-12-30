# Shiwanshu Kumar — Engineering portfolio

A personal software engineering portfolio focused on production outcomes, product ownership, and technical leadership.

## Framework and technology

**The frontend is still plain HTML, CSS, and JavaScript.** There is no React, Next.js, Vue, or frontend bundler. Techblogs adds Markdown authoring and shared Jinja templates; Python renders those to ordinary HTML during deployment.

| Layer          | What this project uses                                                                             |
| -------------- | -------------------------------------------------------------------------------------------------- |
| Pages          | Semantic HTML5: the homepage, three case studies, and the engineering journal                      |
| Styling        | CSS with shared design tokens, mobile-first layouts, reduced-motion support, and print styles      |
| Interactions   | Vanilla JavaScript for email copying, manual scrolling, architecture comparisons, and blog search  |
| Fonts          | Locally hosted Manrope and Source Sans 3 variable fonts                                            |
| Blog authoring | Markdown files with YAML metadata; the first `# Heading` supplies the article title                |
| Publishing     | Python 3.13, Python-Markdown, Jinja2, and PyYAML render notes and package public files in `_site/` |
| Local preview  | `scripts/serve.py` serves source files and renders Markdown when requested; edit and refresh       |
| Hosting        | Existing GitHub Pages deployment through GitHub Actions                                            |

The deployed site is entirely static and stays on GitHub Pages. Python runs locally and in GitHub Actions, not on the published website. No npm installation, database, CMS account, or additional hosting is required. Content, navigation, and expandable sections work without JavaScript; search and scroll controls are progressive enhancements.

## Start locally on port 5555

One-time setup from the `lab` directory (Python 3.13):

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Start the portfolio and blog preview:

```sh
.venv/bin/python scripts/serve.py --port 5555 --drafts
```

Open [http://localhost:5555](http://localhost:5555). Press **Ctrl+C** to stop the server.

Edit the HTML, CSS, JavaScript, Markdown, or templates and refresh the browser. **No manual build or copy step is needed.** The preview disables browser caching and reads Markdown on each request. It does not automatically refresh the browser.

`--drafts` includes clearly labeled local drafts; omit it to preview published notes only. If an older `python3 -m http.server` is using port 5555, stop it with **Ctrl+C** first. Use the new command for Markdown routes as well as the portfolio.

## Write a techblog

```sh
.venv/bin/python scripts/new_post.py spoton "How I investigated a race condition"
```

This creates a draft in `content/techblog/spoton/` with prompts for the problem, constraints, options, decision, trade-offs, verification, and lessons. Edit its `# Title`, summary, tags, and body. Change `status: draft` to `status: published` when ready. Commit and push to `main` to use the existing GitHub Pages workflow.

Use `nadis` or `projects` for the other collections. Add `--template learning` for a question / experiment / observations format. New files appear automatically; there is no article manifest or HTML page to maintain.

See [the writing guide](docs/WRITING.md) for metadata, links, images, stable URLs, and templates.

| Local route                             | Content                                      |
| --------------------------------------- | -------------------------------------------- |
| `/techblog/`                            | All published notes, with title/topic search |
| `/techblog/spoton/`                     | SpotOn decisions and lessons                 |
| `/techblog/nadis/`                      | NADIS architecture and product ownership     |
| `/techblog/projects/`                   | Independent projects and experiments         |
| `/techblog/spoton/bounded-concurrency/` | An individual article                        |

On the current GitHub project site, these routes sit under `/lab/`, for example `https://krshiwanshu.github.io/lab/techblog/`. The requested `/techblog/Spoton/` and `/techblog/SpotOn/` entry points redirect to lowercase `/techblog/spoton/`. A custom domain can use the routes directly at its root.

## Content and files

- `index.html`: personal introduction, outcome metrics, selected projects, leadership, experience, a categorized technical stack, and direct contact.
- `case-studies/`: reliability, NADIS, and AI-assisted software-delivery case studies. Technical diagrams live here rather than in the recruiting overview.
- `assets/styles.css`: shared styles and responsive layouts.
- `assets/site.js`: progressive enhancements with an explicit clipboard fallback. Leadership cards support swipe/trackpad scrolling, previous/next buttons, and arrow/Home/End keys when the track has focus. There is no autoplay; reduced-motion preferences are respected.
- `content/techblog/{spoton,nadis,projects}/*.md`: article sources. The filename sets the URL; the first Markdown heading sets the displayed title.
- `content/_templates/`: reusable decision and learning-note prompts.
- `templates/techblog/`: shared listing, article, navigation, metadata, and footer templates.
- `blog.yml`: journal title, author, production URL, and collection definitions.
- `assets/blog.css` and `assets/blog.js`: reading layouts and browser-only title/topic search.
- `scripts/serve.py`: local preview, including Markdown routes and optional drafts.
- `scripts/new_post.py`: creates a draft without overwriting an existing note.
- `assets/fonts/`: local fonts and their open-source licenses.
- `scripts/social-preview.html`: editable source for the social-sharing image; it is not deployed.
- `scripts/build.py`: renders published articles, collection pages, and an Atom feed; packages public files for deployment. Local preview does not use `_site/`.
- `tests/test_blog.py`: checks authoring, draft exclusion, link resolution, and project-subpath routing.

SpotOn experience shows the first seven complete bullet points. Adding an eighth `<li>` automatically enables a keyboard-focusable scroll region and a visible reading hint. NADIS uses a native click-to-expand architecture section. Education has a related plum treatment. AWS Activate recognition appears in both the NADIS metric and experience; the footer includes Microsoft Student Partner · 2015.

The supplied résumé documents remain local reference material. There are no résumé links or downloads, and deployment packaging excludes `.docx` files from the public site.

## Evidence and positioning

- Public title: **Software Engineer**. SpotOn experience retains **Acting Tech Lead**. “Senior” is not presented as a current title.
- Latency: the supplied **40–70 ms → ~10 ms** before/after pair is shown for the merchant request path. The earlier p95/p99 pairs were inconsistent, so this pair is not assigned a percentile label without confirmation. It is not converted into an invented benchmark or speedup multiplier.
- Operations: **70% less manual work**, attributed to the internal developer and operations tools.
- NADIS: **24 facilities** and **121 daily active users** describe current adoption. **27,000+ registered patient records** is supporting context, not the primary adoption claim.
- Handover: June 2025; occasional engineering guidance continues. The receiving team's name and the number of facilities at handover should only be added after confirmation.
- Leadership: identity design across three product areas, the cross-team Express PIN rollout, observability across seven services, sole-engineer product ownership, and training five staff members at Interra. The training count comes from both résumés; it is not presented as a reporting-line headcount.
- SpotOn additions: Product Email Service (PES) stores merchant reviews and propagates changes; its MongoDB migration used a 100% before/after review-parity gate. Identity/authentication observability covers seven services. Revenue modeling spans software, services, cloud, and more granular business verticals. These descriptions use the supplied project notes without inventing additional outcome metrics.
- Nuriss Life Care appears after Nationwide with the requested Software Engineer / Founding Engineer title and the July 2017–July 2018 dates from the résumés.
- Nationwide Insurance & Finance: leads with an estimated **72 hours of deployment delays saved per year**, rather than the former 10% processing claim.
- The stack consolidates both résumés and the supplied architecture notes into eight groups: languages/applications, distributed systems/data, AI/agents, ML/research, cloud/infrastructure, delivery/tools, identity/security, and observability. Tools and practices are grouped by use, without proficiency percentages.
- GitHub: [github.com/krshiwanshu](https://github.com/krshiwanshu). Company source code is private; [NADIS](https://nadishealth.com) is a live product link.

## Deployment

On pushes to `main`, GitHub Actions installs the pinned Python dependencies, runs the publishing tests, renders the Markdown, and deploys `_site/`. The homepage and case-study HTML are copied unchanged; blog HTML is generated from Markdown and templates. Only public assets and published pages enter the deployment artifact. Draft notes, raw Markdown, templates, résumés, and tooling are excluded.

`_site/` is generated and ignored by Git. **Edit source files, never `_site/`.** Its copy of `index.html` is the exact homepage sent to GitHub Pages. Local preview reads the source directly, so you do not rebuild to see edits.

Optional checks before pushing:

```sh
.venv/bin/python -m unittest discover -s tests
.venv/bin/python scripts/build.py
```

Commit the source, templates, assets, requirements, scripts, tests, and workflow together. Generated output and `.venv/` remain untracked.

Portfolio navigation uses relative paths; blog links use the project subpath configured in `blog.yml`. Canonical and social-sharing URLs use `https://krshiwanshu.github.io/lab/`. If the hosting domain changes, update `blog.yml` and the canonical/social metadata in the homepage and case studies.
