# Purple's Pressure Washing

Static marketing site for [Purple's Pressure Washing](https://purplesservices.com) in Huntsville, Alabama.

This repository holds the rebuilt site only. It does not deploy itself, and it does not change any existing Render service, Purple's CRM, or Bryant TileBook.

The homepage is the short customer path: price, quote, photos, and reviews. Longer service, neighborhood, and guide pages stay available from the footer under More info.

## Local preview

```bash
python3 -m http.server 4173
```

Then open `http://127.0.0.1:4173/`.

## Rebuild pages

```bash
python3 scripts/build_site.py
```

Image optimization, if originals are available in `/tmp/originals`:

```bash
python3 scripts/optimize_images.py
```

## Hosting notes

- `render.yaml` describes a Render Static Site with cache headers and trailing-slash redirects. Auto-deploy is off.
- `_headers` and `_redirects` cover the same caching rules plus www → apex and HTTP → HTTPS redirects for hosts that read those files.
- Quote forms stay on Purple's CRM:
  - Wash: `https://purples-crm.onrender.com/request/wash?source=website`
  - Lights: `https://purples-crm.onrender.com/request/lights?source=website`

## Business details used on the site

- Phone: (659) 215-9295
- Small driveways start at $175
- Christmas light installations start at $750
- No street address or aggregate rating is published, matching the live site
