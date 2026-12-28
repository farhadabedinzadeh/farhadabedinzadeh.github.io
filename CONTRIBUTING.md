# Updating the academic website

The site is a GitHub Pages-compatible Jekyll project with no JavaScript or CSS
dependencies. All pages use `_layouts/site.html`.

| To change | Edit |
| --- | --- |
| Home, research, publications, software, CV | `_pages/` |
| Publications, topics, selected papers | `_data/publications.yml`, `_data/research_areas.yml` |
| Education, awards, experience, teaching, skills, interests | `_data/cv.yml` (feeds the home, research and CV pages) |
| Peer review (only journals with a `since` date are shown) | `_data/peer_review.yml` |
| Software text, repository, notebook, documentation and demo links | `_data/software.yml` |
| Names and descriptions of the retinal layers | `_data/retinal_layers.yml` |
| Navigation | `_data/navigation.yml` |
| Contact details | `_config.yml` and the footer in `_layouts/site.html` |
| Styling (tokens are at the top) | `assets/css/site.css` |
| Layer figure, filters, citation count | `assets/js/site.js` |

The OCT scan comes from the public eyepydata sample volume (MIT), through the example figures
of Spectralis-vol-analyzer; `scripts/draw_scan.py` rebuilds it. The small drawings on the
research page are schematics from `scripts/draw_retina.py`. Neither contains private data. Never commit scans, study data or model weights here.
Fonts are self-hosted in `assets/fonts/site/` under the SIL Open Font License.
Files from the earlier theme (`_sass/`, `assets/css/academic.css`, `_layouts/academic.html`
and similar) are kept but no longer used by any page.

## Check locally

```sh
bundle install
bundle exec jekyll build --safe
bundle exec jekyll serve
```

Without Ruby, `python scripts/build_local.py` renders the same pages for review.
Run the Jekyll build before publishing, because GitHub Pages uses Jekyll.

`python scripts/generate_preview.py` then packs the built site into
`preview/site-preview.html`, one file that opens in any browser. The `preview` and
`scripts` folders are excluded from the published site.

Keep publication titles, author order and links grounded in bibliographic sources.
Do not infer publication status or the end dates of appointments.

The download at `files/cv/Farhad_Abedinzadeh_CV.pdf` is a web copy of the LaTeX CV without the
phone number and the referees' contact details. Replace it when the CV changes, and remove those
details first. `scripts/generate_cv.py` can instead build a PDF from the online CV; it writes the
older `files/cv/Farhad-Abedinzadeh-CV.pdf`, which no page links to now.

A merge to the Pages source branch publishes the changes.

## Citation refresh

The counter initially shows **274 Google Scholar citations**, fetched directly
from the public profile on 4 October 2026. Its date remains visible. The supplied
17-paper list independently agrees with that total.

The frontend requests `gs_data.json` on the existing `google-scholar-stats` branch.
It accepts only a newer, validated record for `rAgss7MAAAAJ`; the old 2024 data is
ignored. On errors, the dated snapshot stays visible.

`.github/workflows/google_scholar_crawler.yaml` runs the public-profile parser on
relevant pushes and manually, and daily after the workflow is on the default
branch. It uses the existing statistics branch with a normal fast-forward push,
without a Scholar secret, proxy, CAPTCHA solver or external scraping service.
Google Scholar may block automated requests: a blocked response fails the job
without replacing the last successful statistics. GitHub may disable schedules
in inactive public repositories; check Actions if refreshes stop.

For local/offline parser checks:

```sh
python scripts/update_scholar_stats.py --html-file profile.html --output results
```

The script also generates a Shields-compatible `gs_data_shieldsio.json`, but the
site renders the count with native text to match its design.
