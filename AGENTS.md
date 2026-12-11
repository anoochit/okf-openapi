# AGENTS.md

Instructions for AI agents working in the **Book & Sales OKF-OpenAPI** repository.

## Project Overview

This repository contains an **Open Knowledge Format (OKF v0.2)** knowledge bundle and snapshot generator connected to the **Book and Sales Data API** (`v0.1.0`, OpenAPI `3.1.0`), along with Diátaxis documentation and a Slidev presentation.

## Repository Structure

- `bundle/` — OKF v0.2 knowledge bundle (`index.md`, `apis/`, `datasets/`, `metrics/`, `reports/`). See `bundle/AGENTS.md` for detailed bundle-specific agent rules.
- `scripts/generate_okf_report.py` — Python CLI to export monthly/annual OKF `type: report` Markdown snapshots into `bundle/reports/`.
- `docs/` — Diátaxis technical documentation (`tutorials/`, `how-to/`, `reference/`, `explanation/`).
- `slide/` — Slidev presentation (`slides.md`, `package.json`).

## Common Commands

### Report Generator (`scripts/`)

Requires Python 3 and `httpx` (`pip install httpx`).

- Generate a single monthly report:

  ```bash
  python scripts/generate_okf_report.py --base-url http://localhost:8000 --year 2026 --month 12
  ```

- Generate reports for all available periods:

  ```bash
  python scripts/generate_okf_report.py --base-url http://localhost:8000 --all
  ```

### Presentation (`slide/`)

Run from the `slide/` directory:

- Start dev server: `pnpm dev` (or `npm run dev`)
- Build static slides: `pnpm build` (or `npm run build`)
- Export slides: `pnpm export` (or `npm run export`)

## Conventions

- **OKF Bundle:** Follow the routing and API usage rules in `bundle/AGENTS.md`. Use `Actual_Revenue_THB` as the primary revenue metric, handle nullable fields safely, and preserve YAML frontmatter in `bundle/reports/`.
- **Documentation:** Keep `docs/` aligned with the Diátaxis framework (`tutorials/`, `how-to/`, `reference/`, `explanation/`).
