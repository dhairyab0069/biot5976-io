# Are Autism and ADHD Two Conditions, or Two Views of One? — Project Page

Source for the project page of the BIOT 5976 directed study (Dhairya Bhatia, Northeastern University).
Code and data pipeline: [dhairyab0069/biot5976](https://github.com/dhairyab0069/biot5976).

## Layout

| Path | What it is |
| --- | --- |
| `sections/*.html` | the page, one partial per section, joined in filename order into `index.html` |
| `css/*.css` | the styles, joined in filename order into `style.css` |
| `js/theme.js` | Light / Dark / System switch |
| `js/chaos.js` | hero dots, count-up numbers and reveal on scroll (off under reduced motion) |
| `js/chart-tooltip.js` | hover tooltip for chart marks |
| `make_charts.py` | draws the charts as inline SVG into the partials' chart markers |
| `build_io_page.py` | builds `index.html` and `style.css` |
| `data/` | the one result table the direction scatter needs |
| `assets/` | the paper and supplementary material as PDF |

## Build

```bash
python3 make_charts.py      # inject charts into sections/*.html
python3 build_io_page.py    # write index.html and style.css
```

Edit the partials, never `index.html` or `style.css`; `python3 build_io_page.py --check` fails if they drift.
