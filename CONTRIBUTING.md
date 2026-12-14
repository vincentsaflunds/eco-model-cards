# Contributing to the Ecological model cards

For future students and teachers of the Ecological Modelling course who want to fix, improve or add to the model cards.

A Word version of this guide, for printing or sharing in class, is in [docs/contributor-guidelines.docx](docs/contributor-guidelines.docx).

| | |
|---|---|
| Live site | https://vincentsaflunds.github.io/eco-model-cards/ |
| Report a problem | The **Flag an error or suggest a card** button on the site, or [open an issue](../../issues/new) |

## In one minute

- **Spotted a mistake?** Press **Flag an error or suggest a card** on the site. No GitHub skills needed.
- **Want to write or fix a card yourself?** Edit `src/data.py`, run `sh build.sh`, check the R code still runs, and open a pull request.
- **Every claim needs a source.** Name the class, paper or package help page. If it is not from the lectures, mark it as general knowledge.
- **Write for a first-year student.** Short sentences, British spelling, explain jargon the first time.
- **Your text is shared as CC BY-NC 4.0 and your code as MIT,** the same as everything else in the project.

## 1. The rules

1. **Cite a source.** Each claim should come from a class, a published paper or a package's help page. Put course sources in `src`. The site already uses codes such as `T16` (Classes 16-17, GLMs and GAMs), `T18` (Class 18, mixed models), `T19` (Class 19, special types of data) and `SN` (the course study notes). If your class is not in `SRC` yet, add it with its number, date and topic.
2. **Mark general knowledge.** Anything that is not from the course goes in `gk`, so the card shows "General knowledge, not from your lectures". This is how readers know what their lecturer actually taught.
3. **Prefer the course.** Use the course's terms, examples and recommendations. If a textbook or website disagrees with the lectures, follow the lectures on the card and mention the other view in your pull request.
4. **Keep the card format.** Fill every field described in section 6. Do not invent new fields; suggest them in an issue first.
5. **The R code has to run.** Every card's example passes `src/tests/run_card_code.R` on simulated data.
6. **Write in plain English for students.** Short sentences. Explain any jargon the first time it appears, e.g. "overdispersion (the data vary more than the model allows)". Use British spelling (modelling, behaviour, colour).
7. **One topic per pull request.** One new card, or one fix across related cards. Small pull requests are reviewed faster.
8. **Modelling advice needs a teacher's review.** See the table below.
9. **Your own words only.** Do not paste slides, lecture text, textbook passages or exam and assignment answers. Short quotes with a citation are fine. Figures from slides are not.
10. **Be kind.** See the code of conduct in section 8.

### Who reviews what

| Kind of change | Reviewed by |
|---|---|
| Typos, spelling, clearer wording that keeps the meaning, broken links | Any maintainer |
| R code that fails or uses an outdated function, with the same model | Any maintainer, after the R test passes |
| Layout, colours, how the site behaves | Any maintainer |
| **Which model to use, assumptions, pitfalls, checks, difficulty levels, new cards, quiz answers** | **A teacher** from the course, plus a maintainer |

If you are not sure which row your change fits, treat it as modelling advice.

## 2. What this project is

The model cards are a deck of "trading cards" that help you pick a statistical model for ecological data. You tick what your data look like (counts, yes/no, proportions, points on a map, repeat visits, lots of zeros, grouped data and so on) and the cards that don't fit fade out. Each card explains when to use the model, what it assumes, where it breaks, how to fit it in R, and one fun fact or "gotcha".

The site started as a study aid for the Ecological Modelling course (2026, lecturer Tiago A. Marques). It is built on the course lectures and the student-made course study notes. It is **unofficial**: the lecturers have not reviewed it, and if a card disagrees with your slides or your lecturer, trust the course.

The deck only stays useful if each new year of students keeps it accurate and fills the gaps. That is where you come in.

## 3. Three ways to help

| Route | Who it suits | What you do |
|---|---|---|
| **A. Flag it** | Everyone. No coding, no GitHub account needed for the copy option. | Press **Flag an error or suggest a card** on the site (in the header, on every card and in every lesson). It opens a pre-filled GitHub issue, or lets you copy a message. |
| **B. Open an issue** | Anyone with a free GitHub account. | Go to [the Issues page](../../issues/new) and describe the problem or the card you would like. Say which card, what is wrong, and your source. |
| **C. Edit and send a pull request** | Students comfortable with a text editor, Python and R. | Change the card files yourself and open a pull request (a proposed change). A maintainer reviews it, and once it is merged the site updates by itself within a few minutes. |

Most good contributions are small: a pitfall that tripped you up in an assignment, a clearer sentence, a broken R call, a missing related model. You do not need to write a whole card to help.

### Who looks after the project

- **Maintainers** can merge changes. The project was started by Vincent Saflund (Ecological Modelling 2026). The plan is to add at least one teacher from the course as a co-maintainer, so the site does not depend on one student after graduation.
- **Teacher reviewers** check any change to modelling advice (see section 1).
- **Contributors** are everyone else who flags, suggests or edits. Your name stays in the project's history on GitHub with every change you make.

## 4. Routes A and B: reporting a problem

A good report lets a maintainer fix the problem without having to ask you again. Include:

1. **Which card, lesson or quiz question** (its name, or the link to it).
2. **What is wrong or missing,** in one or two sentences.
3. **What you think it should say instead,** if you know.
4. **Your source:** the class and slide topic, a paper, or a package help page.

An example of the shape a good report takes (made up, not a real error):

> **Card: Zero-inflated model**
> The "How to check it" section only mentions AIC. In Class 19 we also compared the number of zeros the model predicts with the number we observed. Could the card mention that check? Source: Class 19, models for special types of data.

Please do not post personal data, exam questions or marks in an issue. Issues are public.

## 5. Route C: editing the cards yourself

### What you need

- A free **GitHub account**.
- **Git** (on Windows, Git for Windows also gives you Git Bash to run the commands below).
- **Python 3** to build the site. No extra Python packages are needed.
- **R** with the packages the cards use, to check the example code runs. You only need the packages for the cards you touch.

### Where things live

| File | What it holds |
|---|---|
| `src/data.py` | Model cards (`M`), toolbox cards (`T`), classic tests (`K`), decision cards (`DEC`), trap cards (`TRAPS`), the filter ticks (`RESP`, `TAGS`) and the list of sources (`SRC`). **Most edits happen here.** |
| `src/learn.py` | Learn deck lessons. |
| `src/quiz.py` | Quiz questions. |
| `src/guide.py` | The "Not sure? Start here" guided questions. |
| `src/examples.py`, `src/examples/*.R`, `src/exdata.json` | Worked examples on simulated data. The R scripts make the data. |
| `src/tests/card_code_setup.py` | Simulated test data for each card's R code. |
| `src/tests/run_card_code.R` | Runs the R code from every card and prints a result for each. |
| `src/app.js`, `src/template.html` | How the page looks and behaves. Change these only if you know HTML and JavaScript. |
| `build.sh` | Checks the cards and builds the site into `index.html`. |
| `LICENSE`, `README.md` | Licence and overview. Read both before your first pull request. |

### Step by step

1. **Fork** the repository on GitHub (the Fork button, top right) and clone your fork to your computer.
2. **Make a branch** named after your change, for example `fix-zi-pitfall` or `add-card-sem`.
3. **Edit** the file in `src/`. Copy an existing card as a template rather than starting from nothing.
4. **Build** the site from the repository root. The build stops with an error list if a field is missing, a related card does not exist, or a source code is unknown:

   ```sh
   sh build.sh
   ```

5. **Check the R code.** If you added a card or changed its code, add simulated test data for it to `src/tests/card_code_setup.py` (look at `S['lm']` for the pattern), then regenerate and run the test:

   ```sh
   cd src/tests
   python3 make_card_test.py
   Rscript run_card_code.R
   ```

   Every card prints `RESULT <card>: OK` or the error it hit. Your card must say OK. Two cards (`lp` and `cjs`) need the separate Program MARK software, so they may fail on your computer; that is expected.
6. **Look at it.** Open `index.html` in your browser, find your card, and check it on a narrow window too (the site has to work on phones).
7. **Commit** your `src/` changes **together with** the rebuilt `index.html`, push to your fork, and open a pull request against `main`.
8. **Describe the change** in the pull request: what changed, why, and your source. Then wait for review and answer any questions.

## 6. Anatomy of a card

Every card in `src/data.py` has the same fields, so the deck feels consistent and the filters work. The build refuses a card that is missing any of the required ones. Field names are short to keep the file compact:

| Field | Shown on the card as | What to write |
|---|---|---|
| `n` | Card name | The model's usual name, as the course calls it. Example: "Linear model / ANOVA". |
| `a` | Also known as | Other names and abbreviations people search for. |
| `r` | Response type | One or more keys from `RESP`, e.g. `['count']`. This decides which tick lights the card. |
| `h` | Complications handled | Keys from `TAGS`, e.g. `['zero', 'od']` for lots of zeros and overdispersion. |
| `d` | Difficulty (Level 1 to 5) | 1 = first weeks of the course (linear model, t-test). 3 = typical mid-course model (GAM, zero-inflated). 5 = advanced (spatial capture-recapture, LGCP). Compare with similar cards. |
| `w` | One-line summary | One sentence a beginner can understand. |
| `use` | When to use it | The data situation, ideally with the course example that used it. |
| `as_` | Key assumptions | A list of short assumptions, each in plain words. |
| `br` | Breaks when | The most common way the model goes wrong, and what to use instead. |
| `chk` | How to check it | Concrete checks: plots, functions, what "good" looks like. |
| `pkg` | R package | Package names, comma-separated. |
| `code` | R example | A short call (3 to 6 lines) with realistic variable names and a comment on how to read the output. |
| `rel` | Related models | Ids of simpler and more complex cards, e.g. `['lm', 'gam', 'lmm']`. They must exist. |
| `fun` | Fun fact / gotcha | One memorable fact, ideally from the course. Accurate first, playful second. |
| `src` | Source | Course source codes from `SRC`, e.g. `['T16', 'T18']`. Leave empty only if the whole card is general knowledge. |
| `gk` | General knowledge note | Names the parts that are **not** from the lectures, e.g. `['R code', 'Fun fact']`. |
| `dec` | Decision helpers (optional) | Ids of decision cards that help choose between this and similar models. |

Write the card id (the key, as in `M['lm']`) in short lowercase letters. Ids appear in share links, so do not rename existing ones.

## 7. The licence in plain words

Everything on the site is shared under two licences. When you contribute, your additions are shared under the same ones. That keeps the whole project under one set of rules, so nobody has to track down every past contributor to ask permission later.

| Part | Licence | What it means for others |
|---|---|---|
| **Text**: cards, lessons, quiz, traps, worked-example text | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) (Creative Commons Attribution-NonCommercial) | Anyone may copy, share and adapt the text, **as long as they credit the project and do not use it to make money.** |
| **Code**: Python, JavaScript, HTML, R scripts | [MIT](https://opensource.org/license/mit) | Anyone may reuse the code for anything, including commercial use, **as long as they keep the copyright notice.** |
| **Course material** quoted on the cards | Not covered by either | It belongs to the lecturers, guest lecturers and the authors of the cited papers. |

By opening a pull request you confirm that:

- you wrote the contribution yourself, or have the right to share it;
- you agree that your text is shared under CC BY-NC 4.0 and your code under MIT;
- you have not copied slides, exam answers or other people's work into it.

You keep the copyright on what you wrote. The licences only say what other people may do with it. The full wording is in the [LICENSE](LICENSE) file.

## 8. Code of conduct

The cards are for students who are often learning statistics for the first time. Please:

- be patient and friendly, in issues, reviews and pull requests;
- criticise the card, not the person who wrote it;
- assume good intentions, and ask before assuming a mistake;
- never mock a question for being "basic": the basic questions are what the deck is for;
- no harassment, insults or personal attacks.

Maintainers may edit or remove comments, and block people who break these rules. To report a problem privately, use the contact link in the site footer.

## 9. Checklist before you open a pull request

- [ ] My change is about one topic.
- [ ] Every new claim has a source in `src`, or is listed in `gk` as general knowledge.
- [ ] All card fields are filled, and related card ids exist.
- [ ] `sh build.sh` finishes without errors.
- [ ] The R test prints `RESULT <card>: OK` for every card I touched.
- [ ] I opened `index.html` and checked my card, also on a narrow (phone-sized) window.
- [ ] The text is in plain English with British spelling, and jargon is explained on first use.
- [ ] Nothing is copied from slides, textbooks or exam answers.
- [ ] I committed the rebuilt `index.html` together with my `src/` changes.
- [ ] My pull request says what changed, why, and where it comes from.

## 10. Getting help

Not sure whether something belongs on a card? [Open an issue](../../issues/new) and ask before you write it. Questions are welcome contributions too. The [README](README.md) explains how the site is built, and the "Sources & credits" sheet in the site footer lists every class and paper the cards use.

Thank you for helping the next class pick the right model.
