# Shiwanshu Kumar — Engineering portfolio

A personal software engineering portfolio focused on production outcomes, product ownership, and technical leadership.

## Framework and technology

**The framework has not changed.** The original portfolio used plain HTML, CSS, and JavaScript; this version keeps that static, framework-free architecture. It does not use React, Next.js, Vue, or a frontend bundler.

| Layer         | What this project uses                                                                                    |
| ------------- | --------------------------------------------------------------------------------------------------------- |
| Pages         | Semantic HTML5: the homepage and three dedicated case studies                                             |
| Styling       | CSS with shared design tokens, mobile-first layouts, reduced-motion support, and print styles             |
| Interactions  | Vanilla JavaScript for email copying, manual leadership scrolling, architecture comparisons, and the year |
| Fonts         | Locally hosted Manrope and Source Sans 3 variable fonts                                                   |
| Packaging     | GitHub Actions uses Python 3 to copy public files into `_site/` for deployment                            |
| Local preview | Python's built-in HTTP server serves the source files directly; no build step                             |
| Hosting       | Existing GitHub Pages deployment through GitHub Actions                                                   |

There is nothing to compile: the browser reads the HTML, CSS, and JavaScript directly. Python provides the local preview server and a deployment packaging utility. No npm installation or third-party runtime request is needed. The site content and navigation work without JavaScript.

## Start locally on port 5555

From the `lab` directory:

```sh
python3 -m http.server 5555 --bind 127.0.0.1
```

Open [http://localhost:5555](http://localhost:5555). Press **Ctrl+C** to stop the server.

Edit `index.html`, files in `case-studies/`, or files in `assets/`, then refresh the browser. No build or copy step is needed. The server does not automatically refresh the browser.

If an existing server was started with `--directory _site`, stop it with **Ctrl+C** in its terminal and restart it with the command above so it serves your source edits directly.

## Content and files

- `index.html`: personal introduction, outcome metrics, selected projects, leadership, experience, a categorized technical stack, and direct contact.
- `case-studies/`: reliability, NADIS, and AI-assisted software-delivery case studies. Technical diagrams live here rather than in the recruiting overview.
- `assets/styles.css`: shared styles and responsive layouts.
- `assets/site.js`: progressive enhancements with an explicit clipboard fallback. Leadership cards support swipe/trackpad scrolling, previous/next buttons, and arrow/Home/End keys when the track has focus. There is no autoplay; reduced-motion preferences are respected.
- `assets/fonts/`: local fonts and their open-source licenses.
- `scripts/social-preview.html`: editable source for the social-sharing image; it is not deployed.
- `scripts/build.py`: packages public files for deployment; local preview does not use it.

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

On pushes to `main`, GitHub Actions automatically runs `python3 scripts/build.py` and deploys `_site/`. This only copies the approved public files; it does not compile or transform them. Keeping this step in deployment excludes résumés, alternate drafts, editor files, and repository tooling from the published site.

`_site/` is a generated deployment artifact, ignored by Git. It is not needed for local preview, and you should edit the source files rather than its copies. To inspect the exact deployment artifact locally, you can optionally run `python3 scripts/build.py`.

Commit the HTML, assets, case studies, packaging script, and workflow changes together.

Relative navigation and asset paths support the GitHub Pages project subpath. Canonical and social-sharing URLs use `https://krshiwanshu.github.io/lab/`; update them if the hosting domain changes.
