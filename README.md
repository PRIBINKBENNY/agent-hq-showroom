# Everwake Showroom & Landing Page Builder

A lightweight static-site builder for the Everwake brand and UK letting agent enquiry assistant landing page.

## Why it exists
To generate production-ready HTML landing pages and SEO assets (`index.html`, `src/page.html`, `sitemap.xml`, and JSON-LD structured data) from clean JSON configuration and an HTML template, without heavy front-end build tooling.

## Quick Start

### Prerequisites
- Python 3.11+

### Build the Site
Run the build script from the project directory:

```bash
python3 build.py
```

Expected output:
```
built src/page.html, index.html and dist/ (12 assets); title 53 chars, description 147 chars, desk on...
```

## How It Works
- **`content.json`**: Main text, copy, artifacts, and SEO metadata.
- **`seo.json`**: Site URLs, social links, year, and schema configurations.
- **`template.html`**: Master HTML layout containing placeholders (e.g., `<!--@TITLE-->`).
- **`build.py`**: Python script that reads the JSON sources, populates the template, generates SEO tags, schema markup, and sitemaps, and writes the output files (`index.html`, `src/page.html`, and `dist/`).

## Limitations
- Static HTML generation only; dynamic data or interactive widgets require external services or client-side JavaScript.
- Single-page application structure governed by the template file.

## Licence
MIT
