<p align="center">
  <a href="https://cv.dawidolko.pl/"><img src="docs/readme/banner.webp" alt="CV: personal site. The page is the source, the PDF is the export" width="100%"></a>
</p>

# CV

> **The page is the source, the PDF is the export** — a two-language CV as two static files, printed from the same stylesheet

**CV** is my curriculum vitae as a website, in Polish and English. The page is the original; the PDFs in this repository are printed from it. One layout means the two versions cannot drift apart, and the print stylesheet is tuned so the browser's own *Save as PDF* produces exactly the single A4 sheet that is checked in.

There is no build step — two HTML files and one stylesheet, served by GitHub Pages, plus a small static API under `api/` that other sites read the CV from. The only scripts are the reader panel and `assets/embed.js`, which lets another site show the page in a frame (it hides the page chrome and reports the height); the CV reads the same without them.

![HTML5](https://img.shields.io/badge/HTML5-two%20pages-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-screen%20%2B%20print-1572B6?logo=css3&logoColor=white)
![No JavaScript](https://img.shields.io/badge/JavaScript-none-lightgrey)
![WCAG](https://img.shields.io/badge/WCAG%202.2-AA-16A34A?logo=accessibleicon&logoColor=white)
![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-deployed-222222?logo=githubpages&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

| Version | URL                                                |
| :------ | :------------------------------------------------- |
| Polish  | [cv.dawidolko.pl](https://cv.dawidolko.pl/)         |
| English | [cv.dawidolko.pl/en](https://cv.dawidolko.pl/en/)   |

**[Live site](https://cv.dawidolko.pl/)** · [Screenshots](#screenshots) · [Features](#features)

## Features

- **One layout, two languages**: both pages share `assets/cv.css`, so a change to the design lands on both at once and neither can quietly fall behind.
- **The print output is the deliverable**: the print stylesheet is written for A4 with 11 mm / 12 mm margins, so what the browser saves matches the PDFs in this repository.
- **Light palette forced when printing**: regardless of the viewer's system theme. A dark CV wastes toner and reads badly on paper.
- **Works without JavaScript**: the two small scripts (reader panel, embed mode) are extras: the page reads and prints identically with scripting disabled.
- **Accessible by construction**: one `<h1>` per page, a skip link, landmark elements, `:focus-visible` rings and contrast that clears WCAG 2.2 AA in both themes.
- **Correct multilingual SEO**: each language has its own canonical URL, an `hreflang` pair and a `Person` JSON-LD block, so search engines index the right version for the right reader.

## Plain version for recruitment systems

`Dawid_Olko_CV_<PL|EN>_ATS.docx` and `.pdf` carry the CV as one column of plain text for application forms. Their text lives in `data/cv-ats.json`; after a change run:

```bash
python3.12 -m pip install python-docx
CHROME="/path/to/chrome" python3.12 tools/ats.py
```

## Regenerating the PDFs

Serve the directory and print both pages to A4 with backgrounds enabled:

```bash
python3 -m http.server 8080
# then in the browser: Print → Save as PDF → A4, margins 11 mm / 12 mm
```

Then refresh the API, so every site that shows the CV picks up the new version:

```bash
node tools/api.mjs          # previews and api/cv.json (needs poppler and cwebp: brew install poppler webp)
node tools/api.mjs --check  # the same check CI runs
```

## API

Other sites read the CV from here instead of keeping their own copy; olkodawid.dawidolko.pl shows it on its resume page.
Every file is static and served with `Access-Control-Allow-Origin: *`.

| Address | What it is |
| --- | --- |
| `https://cv.dawidolko.pl/api/cv.json` | name, title, export date, preview size, and per language (`pl`, `en`) the PDF, the page, the previews and the PDF's SHA-256 |
| `https://cv.dawidolko.pl/api/preview/<pl\|en>-<714\|1012\|2024>.webp` | the first page of the PDF as a picture, three widths |
| `https://cv.dawidolko.pl/Dawid_Olko_CV_<PL\|EN>.pdf` | the PDFs |

The addresses are stable: a new CV replaces the files under the same names.

## Accessibility

An accessibility panel in the corner of every page changes text size, contrast, font and motion, and remembers the choice on the device. It sits on top of the markup and does not replace accessible markup.

## Project Structure

```
cv.dawidolko.pl/
├── index.html              # Polish version
├── en/index.html           # English version
├── assets/
│   ├── cv.css              # one stylesheet: screen and print, both languages
│   ├── dawid-olko.jpg
│   └── favicon.svg
├── Dawid_Olko_CV_PL.pdf    # printed from index.html
├── Dawid_Olko_CV_EN.pdf    # printed from en/index.html
├── api/                    # cv.json and the previews, written by tools/api.mjs
├── data/cv-ats.json        # text of the plain version
├── tools/ats.py            # writes the plain version as DOCX and PDF
├── tools/api.mjs           # writes api/ from the PDFs
└── CNAME                   # the custom domain
```

## Deployment

GitHub Pages, served from `main`. `CNAME` holds the custom domain; on the DNS side, `cv` is a `CNAME` record pointing at `dawidolko.github.io`.

## Screenshots

<p align="center">
  <img src="docs/readme/desktop.webp" alt="CV on a desktop screen" width="74%">
  <img src="docs/readme/mobile.webp" alt="CV on a phone" width="22%">
</p>

## Support

If CV was useful to you, you can support further work through [GitHub Sponsors](https://github.com/sponsors/dawidolko) or [Buy Coffee](https://buycoffee.to/dawidolko).

## License

[MIT](LICENSE) © [Dawid Olko](https://dawidolko.pl).

## Author

**Dawid Olko**, Fullstack / AI Developer

[Website](https://dawidolko.pl) · [Portfolio](https://olkodawid.dawidolko.pl) · [CV](https://cv.dawidolko.pl) · [LinkedIn](https://www.linkedin.com/in/dawidolko/) · [GitHub](https://github.com/dawidolko)
