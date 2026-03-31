# Where Is Your MP

**Where Is Your MP** is a public, single-page web app for finding Indian MPs and contacting them in one tap (call, email, WhatsApp), with a lightweight ticket trail stored on your device.

## What’s in this repo

- `index.html`: single-file app (HTML + CSS + JS)
- `loksabha.csv`: MP directory (Lok Sabha)
- `rajyasabha.csv`: MP directory (Rajya Sabha)

## Data columns expected

The app reads these CSV columns:

- `Name`, `Party`, `Constituency`, `State`
- `Email`, `Phone Local`
- `Education`, `Age`
- `Latitude`, `Longitude`
- `Sansad URL`

Missing values are handled gracefully.

## Credits

- Leaflet (map)
- PapaParse (CSV parsing)
- Lucide (icons)

