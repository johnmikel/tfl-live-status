# TfL Live Status

Live London transport line status, rendered from the official TfL Unified API directly in the browser — no backend, no API key, with an embedded snapshot as a graceful offline fallback.

**▶ Live demo: https://www.johnmikelregida.com/labs/tfl**

Runs entirely client-side. No build server, no API key, no proxy — the page makes a single CORS GET against `api.tfl.gov.uk` and renders the result. If that call fails, you still see a meaningful page.

## What it is

A single self-contained HTML page that answers one question — *is London moving right now?* — across the Underground, Overground, Elizabeth line, DLR and trams. It collapses TfL's per-line status feed into a glanceable summary (lines tracked, % good service, count with disruption, modes) plus a sorted line list and a disruptions panel. Useful as a reference for anyone consuming a public real-time transport feed from the browser, and as a worked example of "live data with a static fallback" done without server infrastructure.

## How it works

The page renders twice. On load it renders an **embedded snapshot** inlined at build time, so the first paint always has real content even offline or when the live API is rate-limited. It then fires one `fetch` at the live endpoint and, on success, re-renders in place with fresh data and flips the status badge from `Snapshot` to `Live · TfL API`.

```
build (python)         runtime (browser)
data/tfl-snapshot.json   1. render(SNAP, live=false)   ← inlined snapshot, instant
   │ inlined as __DATA__ 2. fetch TfL Unified API      ← single CORS GET, no key
   ▼                     3. render(d, live=true)        ← swap in fresh data
index.html ─────────────  (fetch fails → keep snapshot, no error state)
```

- **Live endpoint:** `GET https://api.tfl.gov.uk/Line/Mode/tube,dlr,overground,elizabeth-line,tram/Status`. The TfL Unified API is CORS-enabled for browser GETs and the `/Status` route needs no key, so there is nothing to proxy or hide.
- **Normalisation:** each line's first `lineStatuses[0]` entry is mapped to `{ id, name, mode, sev (statusSeverity), status (statusSeverityDescription), reason }`. The snapshot uses the same shape so one `render()` function serves both paths.
- **Severity → colour:** status is bucketed by regex, not by trusting a fixed enum — `good service` → green, `minor|reduced` → amber, anything else → red. Lines are sorted disrupted-first so the things that matter sit at the top.
- **Official line colours:** a hard-coded `COLORS` map carries TfL's brand hex for every line, including the renamed Overground lines (Liberty, Lioness, Mildmay, Suffragette, Weaver, Windrush) and modes (DLR `#00A4A7`, Elizabeth `#6950A1`, tram `#84B817`).
- **No framework, no dependencies.** Plain ES5-style DOM construction and inline CSS. The only network dependency beyond TfL is Google Fonts (Fraunces, IBM Plex Mono, Inter).

The build step is deliberately tiny — `build.py` reads `data/tfl-snapshot.json`, substitutes it for the `__DATA__` token in `index.template.html`, and writes `index.html`. That keeps the snapshot versioned and reviewable as JSON rather than buried in markup.

## Why it matters

The interesting part is the failure model. Most "live dashboard" demos render an error or a spinner when their data source is down; this one degrades to a known-good, build-time snapshot and tells you honestly which one you're looking at. That's the same data-contract discipline you want on a real platform: a stable normalised shape shared by the live and fallback paths, severity derived defensively rather than assumed, and provenance surfaced in the UI. It's also a clean illustration that a public real-time feed can be consumed straight from the client when the API is CORS-friendly and keyless — no server, no secrets, no attack surface to operate.

## Run it locally

The page fetches Google Fonts over the network and calls the TfL API, so serve it over http rather than opening `file://`.

```bash
# from the project root
python3 build.py          # inline data/tfl-snapshot.json into index.html
python3 -m http.server 8000
# open http://localhost:8000/index.html
```

To refresh the fallback snapshot with current data, re-pull the feed and rebuild:

```bash
curl 'https://api.tfl.gov.uk/Line/Mode/tube,dlr,overground,elizabeth-line,tram/Status' \
  -o data/tfl-snapshot.json   # then re-shape to {asOf, source, lines:[...]} and run build.py
```

`build.py` prints the snapshot line count on success. Note the committed snapshot is a point-in-time demo capture (`asOf` is set in the JSON) — it exists to make the offline path look real, not to be accurate when the live fetch is unavailable.

## Tech

- Vanilla HTML/CSS/JS, no framework, no runtime dependencies
- TfL Unified API (`api.tfl.gov.uk`) `/Line/Mode/.../Status` — CORS GET, keyless
- `python3` build step (`build.py`) for snapshot inlining; data versioned as JSON
- Google Fonts: Fraunces, IBM Plex Mono, Inter

---

Built by **John Mikel Regida** — Lead Data Architect (Thoughtworks; UK Dept for Transport / NaPTAN; ex-CTO; 5× Google Cloud Professional). GitHub: github.com/johnmikel. Site: https://www.johnmikelregida.com

Part of the JMR Labs suite — https://www.johnmikelregida.com/labs
