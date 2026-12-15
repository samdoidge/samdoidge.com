# samdoidge.com

`Updated July 2026.`

Personal site built with [Jekyll](https://jekyllrb.com/). Deployed automatically by GitHub Pages from the `master` branch — push to `master` and it's live a minute later.

## Running locally

Prerequisites: [Docker](https://www.docker.com/).

1. Clone the repository.
2. Ensure Docker is running.
3. Navigate to the folder and run `docker-compose up`.
4. View the website at http://localhost:4000/.

Gems are cached in a Docker volume, so the first run is slow and later runs are fast.

Without Docker, a one-off build takes a private gem folder and no Bundler:

```sh
GEM_HOME=~/.gems-jekyll gem install jekyll --no-document
GEM_HOME=~/.gems-jekyll JEKYLL_NO_BUNDLER_REQUIRE=true ~/.gems-jekyll/bin/jekyll build
```

GitHub Pages serves `/name` from `name.html`; a plain file server does not, so serve `_site` with one that does.

## Styles and the mark

All styles live in `_includes/site.css` and are inlined into every page, so a page is one request, and one more for the heading font outside Safari. The S in the header is `_includes/mark.html`: the logo's own outline, revealed through a mask whose stroke is the letter's centreline (`tools/centreline.py` fits it from a render of `assets/img/logo.svg`).

## Parts a post can use

- **The answer first:** `{: .short}` on the line under the opening paragraph puts it on a panel.
- **Sections beside the text** on a wide screen: `* Contents`, then `{:toc .contents}` on the next line. For long posts.
- **Two or three key numbers:** `<dl class="stats">` with a `<div><dt>label</dt><dd>number</dd></div>` each.
- **A dot for every run:** `tools/dots.py` draws the chart in `_includes/charts/` from the CSV in `assets/data/`. Run it again when the CSV changes.

## Updating dependencies

To update the `Gemfile.lock` (e.g. for Dependabot alerts), run bundler inside a Ruby container:

```sh
docker run --rm -v "$PWD":/site -w /site ruby:3.3 bundle update
```

Or target specific gems: `... bundle update --conservative <gem> <gem>`.

## Design rules

- **Red** belongs to the mark, to the underline of a link in text or on the contact lines, to list bullets and quote rules, and to the one series a chart is about. All text is dark, links included.
- **Links** are the colour of the text around them and always underlined, thinly. The underline is red in text and on the contact lines, and grey on links that move around the site (a post's title in a list, newer and older, every post). Any link turns red under the pointer. The mark and the name beside it are the way home and are not underlined.
- **Navigation:** the mark and the name lead home from every page. A short list of posts ends with the way to all of them: under home's list, and beside a post's newer and older. A list shows each year once, under a hairline. The contact lines close every page, from the default layout.
- **A link standing on its own line** is at least 44px tall to tap.
- **Contrast:** text is at least 4.5:1 on whatever it sits on, in light and dark. An underline, a chart's marks and the focus ring are at least 3:1. Hairlines and frames are decoration and may be fainter.
- **Every image says what it shows** in its alt text, every video has a title, and a post's headings start at `##`.
- **Type:** headings in a rounded face (the system's own in Safari, Nunito ExtraBold from `assets/fonts/` elsewhere), text in the system's sans, code in its mono. One text column, 680px at most, at 17px (19px on home on a wide screen). A page's title is 40px, 30px on a phone; home's line is 46px, 32px on a phone.
- **Sections:** a post's h2 sits on a hairline, so its parts show while scrolling.
- **Sheets:** tables, code, figures and key numbers sit on a framed sheet (`--surface`, a `--line` border, 12px corners) as wide as the text. A table's headings are on a `--panel` band and its rows are striped. The layouts put the frame round every table, so a post only writes Markdown. A table too wide for a phone scrolls inside its frame.
- **Motion:** only the mark moves, and not at all when the reader asks for reduced motion. No script.
- **Spacing** nests on 12 / 24 / 48: the mark and the name are one unit (14px apart on a phone, 32px on a wide screen, 44px on home), the header sits 24 to 28px above a title, and a post's date 10 to 12px under it. Home keeps more air: 76px above and 44px below its header.
- **Images** stay inside the text column at every width, so nothing reaches the mark in the margin.

## Logo

`assets/logo/` holds the logo for use anywhere, as SVG and PNG:

- `samdoidge-mark`: the red disc and S. `-ink` is one colour, `-reversed` is for dark or red grounds, `samdoidge-s` is the S alone.
- `samdoidge-avatar`: a full red square, for profile pictures. A round crop gives the disc with no white ring.
- `samdoidge-mark-small`: the S a fifth larger in the disc, for tab icons (`assets/img/favicon.*` are made from it).
- `samdoidge-lockup`: the mark and the name. The name is Fredoka SemiBold (SIL Open Font License) written as outlines.
- `samdoidge-share-1200x630.png`: the picture a link to the site shows when shared, unless a post sets its own `image`.

The S is drawn by `tools/redraw.py` from a render of the older traced logo (see git history of `assets/img/logo.svg`); `tools/kit.py` writes the SVGs. PNGs are the SVGs drawn in a browser at each size.
