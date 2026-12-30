# Writing in Techblogs

This is a personal engineering notebook: explain a decision well enough that a colleague can assess it and your future self can revisit it. A note can be a detailed case study, an investigation, or an experiment.

## Start a note

From the repository root, after the one-time setup in the [README](../README.md):

```sh
.venv/bin/python scripts/new_post.py spoton "Tracing an entitlement race"
.venv/bin/python scripts/new_post.py nadis "Designing credit concurrency"
.venv/bin/python scripts/new_post.py projects "Learning about retrieval quality" --template learning
```

Each command creates one draft. Choose the appropriate command; these are examples of possible topics, not published claims. Existing files are never overwritten.

- **Decision template:** problem → constraints and ownership → alternatives → decision → trade-offs → verification → lessons.
- **Learning template:** question → current understanding → experiment → observations → limitations → what to carry forward.

The prompts are HTML comments, visible while editing but omitted from the rendered article. Replace them with your explanation and remove sections that do not apply. Edit `content/_templates/decision.md` or `learning.md` to change the starting format for future notes.

## File format

An article lives at `content/techblog/<collection>/<slug>.md`. The first `# Heading` after the metadata supplies the title everywhere: listing, article, browser tab, sharing metadata, and feed. Start body sections with `##` and subsections with `###`.

```markdown
---
date: 2026-12-06
summary: "Why I chose this design, the constraint it addressed, and the trade-off."
tags: [Concurrency, Reliability]
kind: Engineering decision
status: draft
---

# A title that describes the actual decision

## The problem

Describe the trigger and the behavior you observed.
```

| Field     | Use                                                                               |
| --------- | --------------------------------------------------------------------------------- |
| `date`    | Publication date, `YYYY-MM-DD`; use the note date, not the employment start date  |
| `summary` | A short description; required for published notes. Quote text containing a colon  |
| `tags`    | A YAML list of topics, used in search                                             |
| `kind`    | A short label such as `Engineering decision`, `Investigation`, or `Learning note` |
| `status`  | `draft` or `published`; omitted status defaults to draft                          |
| `updated` | Optional revision date, no earlier than `date`                                    |

The filename becomes the URL. Changing a title leaves links intact; renaming the file changes its URL. Use lowercase filenames with hyphens. The generator rejects missing publication metadata, invalid dates, duplicate page headings, and Markdown links to missing or unpublished notes.

## Preview, then publish

```sh
.venv/bin/python scripts/serve.py --port 5555 --drafts
```

Open [the local journal](http://localhost:5555/techblog/). Edit and refresh. Drafts have a visible label and are excluded from the production build and Atom feed. Without `--drafts`, the preview shows only published notes.

When the note is ready:

1. Fill in the summary, date, and article body; set `status: published`.
2. Check the preview, including code examples, tables, and links.
3. Run `.venv/bin/python -m unittest discover -s tests` and `.venv/bin/python scripts/build.py` if you want to check the deployment output locally.
4. Commit and push to `main`. GitHub Actions runs the checks, generates the pages, and deploys through the existing Pages workflow.

No separate HTML file, navigation entry, or index edit is required. Notes are listed by publication date, newest first. A same-date tie uses the filename. Projects appears as an empty collection until its first note is published.

## Links, code, tables, and images

Link to another article using its Markdown filename:

```markdown
[Identity lifecycles](identity-lifecycles.md)
[The NADIS decision](../nadis/modular-monolith.md#the-trade-off)
[Portfolio contact](/#contact)
```

The generator converts `.md` links to article URLs and adds the GitHub project prefix when needed. A published article cannot link to a draft. Use full URLs for external references. Prefer Markdown links and images over raw HTML so path handling remains automatic.

Use fenced blocks with a language label for code, normal Markdown tables for comparisons, and `>` for a short callout. Code and wide tables scroll independently on small screens. The table of contents is built from `##` and `###` headings.

Store article images under `assets/blog/<article-slug>/` and reference them from the root:

```markdown
![How requests pass through the batching boundary](/assets/blog/bounded-concurrency/request-flow.svg)
```

Supply the actual image file and meaningful alt text. Large images should be compressed before committing. An image is optional; prose, code, and tables are often enough.

## Keep evidence useful

Separate the architecture you implemented from an alternative you considered or an experiment you want to try. For metrics, record the baseline, outcome, time window, and measurement conditions where available. Describe what you owned and what others owned. Preserve unanswered questions instead of filling them with assumptions.

The four starting notes use the project facts already supplied for this portfolio. They are a foundation to expand with your implementation details and diagrams. The latency note uses **40–70 ms → ~10 ms** without assigning a percentile because the supplied p95/p99 labels need confirmation.

## Collections and page templates

```text
blog.yml                         # Collection names, colors, site URL
content/
  _templates/                    # Starting prompts for new drafts
    decision.md
    learning.md
  techblog/
    spoton/*.md
    nadis/*.md
    projects/*.md
templates/techblog/
  base.html                      # Shared navigation, metadata, footer
  index.html                     # All notes and collection listings
  post.html                      # Article, contents, related notes
  redirect.html                  # Mixed-case SpotOn URL aliases
assets/blog.css                  # Reading and browsing styles
assets/blog.js                   # Search without a server/API
```

To add a collection, add a lowercase key with `title`, `description`, and `color` to `blog.yml`, then create its folder under `content/techblog/`. Supported colors are `slate`, `teal`, `ochre`, and `plum`. Collection tabs, counts, and listing pages are generated automatically. Use `scripts/new_post.py` with the new key.

The navigation is inspired by the topical browsing in [Stripe Engineering](https://stripe.dev/blog/topic/engineering); the writing format emphasizes the explicit decisions and trade-offs seen in [Netflix's API architecture discussion](https://medium.com/netflix-techblog/engineering-trade-offs-and-the-netflix-api-re-architecture-64f122b277dd). The journal keeps the portfolio's existing typography and calm colors.
