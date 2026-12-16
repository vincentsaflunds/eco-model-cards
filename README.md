# Ecological model cards

**Live site: https://vincentsaflunds.github.io/eco-model-cards/**

An interactive deck of "trading cards" that helps students and ecologists pick a statistical model for their data. Tick what your data looks like (counts, binary, proportions, events in space or time; repeated visits, grouping, spatial or temporal dependence, excess zeros, imperfect detection, overdispersion) and the cards that don't fit fade out.

It covers models from ANOVA and linear models through GLMs, GLMMs, zero-inflated and hurdle models, N-mixture (single- and multi-season) and occupancy models, GAMs, spatial models (including CAR models for areas), point-process models, time series and state-space models. Each card has when to use it, key assumptions, common pitfalls, an R example, related models and a "gotcha". There are also lessons, worked examples on simulated data and a quiz.

New to R? The **R Basics** deck has seven short starter cards (base R only) that go from opening RStudio to reading `summary(lm())` and saving your work as a script, CSV, plot or Quarto report. They all use one made-up practice dataset, [`birds.csv`](birds.csv), which you can also read straight from the web:

```r
d <- read.csv("https://vincentsaflunds.github.io/eco-model-cards/birds.csv")
```

## Not an official course resource

Made by Vincent Saflund, Ecological Modelling 2026. This is an unofficial study aid. The lecturers have not reviewed it. If a card disagrees with your slides or your lecturer, trust the course. See "Sources & credits" on the site.

## Feedback

Spotted a mistake or missing a model? Use the **Flag an error or suggest a card** button on the site, or [open an issue](../../issues/new).

## Contributing

Future students and teachers are welcome to fix and add cards. Read [CONTRIBUTING.md](CONTRIBUTING.md) first: it explains how to report a problem, how to edit a card and open a pull request, the source and plain-English rules, who reviews what, and the licence in plain words. A Word version for class is in [docs/contributor-guidelines.docx](docs/contributor-guidelines.docx).

## How it works

The site is one self-contained `index.html` (no tracking), served by GitHub Pages from the `main` branch. It is built from the Python and JavaScript sources in `src/`.

| Path | What it holds |
|---|---|
| `src/data.py` | Model cards, classic tests, toolbox cards, decision cards, traps, filter tags |
| `src/learn.py`, `src/quiz.py`, `src/guide.py` | Learn deck lessons, quiz questions, the "Not sure? Start here" guide |
| `src/rbasics.py`, `src/rbasics/` | R Basics starter cards and the practice data (`birds.csv`, made by `make_birds.R`) |
| `src/examples.py`, `src/exdata.json`, `src/examples/*.R` | Worked examples (simulated data, made by the R scripts) |
| `src/figs.py`, `src/exfig.py` | Small figures and example plots |
| `src/app.js`, `src/template.html` | The page's script and layout |
| `src/tests/run_card_code.R` | Runs the R code from every card on simulated data |
| `web/make_web.py` | Turns the build into the website version (feedback goes to GitHub issues) |

## Editing and building

Edit the files in `src/`, then from the repository root run:

```sh
sh build.sh
```

This checks the card ids and links, builds `build/artifact.html`, and writes the website to `index.html`. Commit `index.html` together with your source changes.

To check that the R code on the cards still runs:

```sh
Rscript src/tests/run_card_code.R
```

Every card prints `RESULT <card>: OK` or the error it hit.

To check that the R Basics cards still show what R really prints:

```sh
cd src && python3 tests/check_rbasics.py
```

## Licence

The card and lesson text is [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/): reuse and adapt it for non-commercial purposes, with credit. The code is MIT. Course material quoted on the cards belongs to its authors. See [LICENSE](LICENSE).

