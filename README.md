# Iconic 21868 website

A hand-coded static site for FIRST Tech Challenge team Iconic 21868 (Los Osos High School, Rancho Cucamonga, CA).

## Pages
- `index.html` home
- `team.html` roster, mentors, goals
- `robot.html` BIOBUZZ (2026-27) and the DECODE (2025-26) archive, subsystems, code, photo gallery
- `outreach.html` events and reach numbers
- `season.html` live stats, match chart, awards and every event since 2022
- `sponsor.html` sponsor levels, fund allocation, contact

Shared files live in `assets/` (`site.css`, `site.js`, logos, photos in `assets/img/`).

## Preview locally
Open `index.html` in any browser.

## Publish for free
- **GitHub Pages**: create a repo, upload everything in this folder, then Settings > Pages > Deploy from branch (main, root).
- **Netlify**: drag this folder onto app.netlify.com/drop.
Either one can use a custom domain like iconic21868.org.

## Updating competition results
Results, awards, the live stats strip, the next-event countdown and the match chart are generated from `data/ftc.json`. To refresh it from FTCScout and rebuild every page, run:

```
python tools/ftc_sync.py
python tools/build.py
```

Then commit and push. GitHub Pages republishes within a minute or two.

## Editing content
All page text lives in `tools/build.py`. Edit it, then run `python tools/build.py` to regenerate every `.html` file, the search index and the sitemap.

- Headings are converted to title case automatically.
- The roster, subteams and interns are near the top of the Team section in `tools/build.py`.
- Add photos as JPGs in `assets/img/`, make `-800.webp` and `-1600.webp` versions, and add their sizes to `tools/dims.json`.
- Sponsor levels on the Sponsor page are a proposal. Adjust the amounts and benefits before sharing widely.
