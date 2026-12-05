# Denish Azamuke — academic website

A responsive academic website built with HTML, CSS, vanilla JavaScript, and a small Python renderer. No Node.js, package installation, database, or account is required.

## Preview

From this folder, run:

```sh
python3 scripts/serve.py
```

Open [the local preview](http://127.0.0.1:4173/). Stop it with Ctrl+C. Choose another port with `python3 scripts/serve.py --port 8080`.

## Edit

- `data/site.json`: publications, courses, supervision topics, projects, videos, profile links, and the MakSIL affiliation and resources.
- `scripts/build.py`: page structure, biography, and introductory copy.
- `assets/style.css`: typography, colors, and responsive layouts.
- `assets/site.js`: publication filters, citation copying, mobile navigation, and theme switching.
- `assets/images/`: the existing portrait, project screenshots, and locally stored video thumbnails.
- `assets/illustrations/`: original conceptual research illustrations; these are not charts of measured results.

After editing, rebuild and refresh the browser:

```sh
python3 scripts/build.py
```

The build renders the root `index.html`, each page directory, citation downloads, a sitemap, and `dist/`. It uses the Python standard library. Serve through HTTP; opening HTML through `file://` will not resolve the site's root-relative asset paths.

## Included pages and behavior

Home, About (`/bio/`), Publications, Teaching, Supervision, Research Projects (`/artifacts/`), and Talks & Media. Existing page names are preserved for migration.

Publications support keyword, topic, and year filters, shareable filter URLs, plain-text citation copying, and a BibTeX download. The site also supports mobile navigation, light/dark themes, reduced motion, keyboard focus indicators, print styles, and metadata for search and social sharing. All main content is rendered into HTML and remains readable without JavaScript.

Videos on the Media page, homepage, publications, and projects play in a shared, responsive on-page dialog. YouTube's embedded player loads only when a visitor selects a video. Closing the player with its button, Escape, or the backdrop stops playback and returns keyboard focus to the selected video. The embed includes playback controls, inline mobile playback, and fullscreen support.

## Content and assets

Content and professional profile links were migrated from [azamuke.com](https://www.azamuke.com/) on December 5, 2026. Original source URLs are listed in `data/site.json`. The portrait and project screenshots came from that site. Video thumbnails correspond to its existing YouTube videos. The new research illustrations are original SVG assets. DM Sans and Instrument Serif are stored locally with their SIL Open Font License files.

Two publication dates follow the publisher's publication year while retaining the conference year in the venue:

- *Financial Fraud Detection Using Rich Mobile Money Transaction Datasets*: [published in 2025, AFRICOMM 2023](https://link.springer.com/chapter/10.1007/978-3-031-81573-7_16).
- *Refining Detection Mechanism of Mobile Money Fraud Using MoMTSim Platform*: [published in 2024, PanAfriConAI 2023](https://link.springer.com/chapter/10.1007/978-3-031-57639-3_3).

The catalog contains the seven papers listed on the original site plus the 2026 banknote dataset paper listed by MakSIL; it does not automatically synchronize with Google Scholar. The DeepFakesUG author list remains abbreviated as in the source. Student registration numbers are not included. No missing CV or full thesis PDF has been invented.

## MakSIL integration

Information from [Makerere Safe Intelligence Lab](https://maksil.net/) was integrated on December 5, 2026:

- The homepage, About page, navigation, footer, and structured metadata reflect Denish’s role as **Principal Investigator**, as listed on the [People page](https://maksil.net/people/).
- The homepage lab section presents the six research areas from [MakSIL Research](https://maksil.net/research/), with links to the lab and its team. These describe the lab’s shared direction; the personal research section remains focused on Denish’s work.
- MoMTSim and DeepFakesUG link to the relevant lab project pages.
- The Projects page includes the two Mendeley datasets and the MoMTSim and MoMTSimDP repositories linked from [MakSIL Resources](https://maksil.net/resources/).
- The publication list includes [A labelled image dataset of genuine and counterfeit Ugandan banknotes](https://maksil.net/publication/ugandan-banknote-image-dataset/), using the authors, year, venue, and DOI listed by the lab. Dataset links accompany the two dataset papers. Publication counts and year ranges are generated from the catalog.

The lab’s content is incorporated into the local site at build time. There is no automatic synchronization or change to the lab website.

## Deployment

The complete static website is in `dist/`. It can be hosted at the root of a domain on a standard static host. Preserve directory URLs and configure the supplied `404.html` as the error page where supported. If hosting below a subpath, update root-relative links and asset URLs first. Canonical URLs, structured data, and sitemap entries currently target `https://www.azamuke.com`.

This draft does not change the existing live website or its domain settings.
