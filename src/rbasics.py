# R Basics deck: six "Level 0" starter lessons for people who have never used R.
# Base R only. All lessons use one made-up dataset, rbasics/birds.csv (made by rbasics/make_birds.R).
# Everything here is general knowledge, not from the lecture slides.
# Fields per lesson: n title, w one line for the deck card, goal, steps (t title, say, code, out = what R prints,
#   mean = what the output means, fig = figure key, run = False when the code can't be checked automatically,
#   setup = hidden R code the checker runs first),
#   mistake (t, code, err, fix), quiz (q, opts, a = index of the right option, why), cards (model card ids), learn (Learn lesson ids).
# The printed output was copied from R 4.3.3 with options(width = 60); tests/check_rbasics.py re-runs it.
import os, csv, math
QMD = '---\ntitle: "Birds and trees"\nformat: html\n---\n\n## The data\n\n```{r}\nd <- read.csv("birds.csv")\nsummary(d)\n```\n\nMore trees, more birds:\n\n```{r}\nplot(birds ~ trees, data = d)\n```'

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = open(os.path.join(HERE, 'rbasics', 'birds.csv'), encoding='utf-8').read()
ROWS = list(csv.DictReader(CSV.splitlines()))
URL = 'https://vincentsaflunds.github.io/eco-model-cards/birds.csv'

def num(v):
    return None if v == 'NA' else float(v)

# ---------- figures (drawn from the CSV, same style as figs.py) ----------
def svg(body, w, h, label):
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}" class="fig">{body}</svg>'

def t(x, y, s, a='middle', size=12, extra=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" font-size="{size}" fill="currentColor" {extra}>{s}</text>'

def frame(x0, y0, w, h, xt, yt):
    return (f'<path d="M{x0} {y0}V{y0+h}H{x0+w}" fill="none" stroke="currentColor" stroke-opacity=".6"/>'
            + t(x0 + w / 2, y0 + h + 30, xt) + t(12, y0 + h / 2, yt, extra=f'transform="rotate(-90 12 {y0+h/2})"'))

def yaxis(x0, y0, h, lo, hi, ticks):
    s = ''
    for v in ticks:
        y = y0 + h - (v - lo) / (hi - lo) * h
        s += f'<path d="M{x0-4} {y:.1f}H{x0}" stroke="currentColor" stroke-opacity=".6"/>' + t(x0 - 6, y + 4, v, 'end', 11)
    return s

def xaxis(x0, y0, w, lo, hi, ticks):
    s = ''
    for v in ticks:
        x = x0 + (v - lo) / (hi - lo) * w
        s += f'<path d="M{x:.1f} {y0}V{y0+4}" stroke="currentColor" stroke-opacity=".6"/>' + t(x, y0 + 16, v, size=11)
    return s

def fig_hist():
    b = [num(r['birds']) for r in ROWS]
    br = list(range(0, 45, 5)); cnt = [sum(1 for v in b if lo < v <= lo + 5 or (lo == 0 and v == 0)) for lo in br[:-1]]
    x0, y0, w, h = 46, 12, 260, 130; s = frame(x0, y0, w, h, 'd$birds', 'Frequency')
    s += yaxis(x0, y0, h, 0, 10, [0, 2, 4, 6, 8, 10]) + xaxis(x0, y0 + h, w, 0, 40, [0, 10, 20, 30, 40])
    for i, c in enumerate(cnt):
        bh = c / 10 * h
        s += f'<rect x="{x0 + i*w/8:.1f}" y="{y0+h-bh:.1f}" width="{w/8:.1f}" height="{bh:.1f}" fill="var(--rb)" fill-opacity=".35" stroke="currentColor" stroke-opacity=".7"/>'
    return svg(s, 320, 190, 'Histogram of bird counts: most sites have under 10 birds, a few have 25 to 40')

def fivenum(v):
    v = sorted(v); n = len(v); n4 = math.floor((n + 3) / 2) / 2
    idx = [1, n4, (n + 1) / 2, n + 1 - n4, n]
    return [0.5 * (v[math.floor(i) - 1] + v[math.ceil(i) - 1]) for i in idx]

def fig_box():
    x0, y0, w, h = 46, 12, 260, 130; s = frame(x0, y0, w, h, 'habitat', 'birds')
    s += yaxis(x0, y0, h, 0, 40, [0, 10, 20, 30, 40])
    Y = lambda v: y0 + h - v / 40 * h
    for i, g in enumerate(['farmland', 'forest', 'town']):
        v = [num(r['birds']) for r in ROWS if r['habitat'] == g]
        mn, q1, md, q3, mx = fivenum(v); iqr = q3 - q1
        lo = min(x for x in v if x >= q1 - 1.5 * iqr); hi = max(x for x in v if x <= q3 + 1.5 * iqr)
        cx = x0 + w / 6 * (2 * i + 1); bw = 46
        s += f'<path d="M{cx} {Y(lo):.1f}V{Y(q1):.1f}M{cx} {Y(q3):.1f}V{Y(hi):.1f}M{cx-12} {Y(lo):.1f}h24M{cx-12} {Y(hi):.1f}h24" stroke="currentColor" stroke-dasharray="3 2"/>'
        s += f'<rect x="{cx-bw/2}" y="{Y(q3):.1f}" width="{bw}" height="{Y(q1)-Y(q3):.1f}" fill="var(--rb)" fill-opacity=".25" stroke="currentColor"/>'
        s += f'<path d="M{cx-bw/2} {Y(md):.1f}h{bw}" stroke="currentColor" stroke-width="3"/>'
        s += ''.join(f'<circle cx="{cx}" cy="{Y(x):.1f}" r="3" fill="none" stroke="currentColor"/>' for x in v if x < lo or x > hi)
        s += t(cx, y0 + h + 16, g, size=11)
    return svg(s, 320, 190, 'Box plot of birds by habitat: forest sites have far more birds than farmland and town sites')

def fig_scatter():
    x0, y0, w, h = 46, 12, 260, 130; s = frame(x0, y0, w, h, 'Tree cover (%)', 'Birds counted')
    s += yaxis(x0, y0, h, 0, 40, [0, 10, 20, 30, 40]) + xaxis(x0, y0 + h, w, 0, 100, [0, 20, 40, 60, 80, 100])
    for r in ROWS:
        if r['trees'] == 'NA': continue
        x = x0 + num(r['trees']) / 100 * w; y = y0 + h - num(r['birds']) / 40 * h
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="none" stroke="var(--rb)" stroke-width="1.6"/>'
    return svg(s, 320, 190, 'Scatter plot: sites with more tree cover have more birds')

def fig_rstudio():
    P = [(4, 4, 'Script', 'write and save code here', '#2165b0'), (4, 108, 'Console', 'R runs code and answers', '#138a5e'),
         (166, 4, 'Environment', 'your objects: d, fit, x', '#b26b00'), (166, 108, 'Files · Plots · Help', 'plots and ?help show here', '#7a3fb0')]
    s = ''
    for x, y, a, b, c in P:
        s += f'<rect x="{x}" y="{y}" width="150" height="84" rx="8" fill="{c}" fill-opacity=".12" stroke="{c}" stroke-width="2"/>'
        s += t(x + 10, y + 22, a, 'start', 14, 'font-weight="700"') + t(x + 10, y + 42, b, 'start', 11)
    s += t(14, 70, 'd &lt;- read.csv(...)', 'start', 11, 'font-family="ui-monospace,monospace" fill-opacity=".8"')
    s += t(14, 166, '&gt; mean(counts)', 'start', 11, 'font-family="ui-monospace,monospace" fill-opacity=".8"')
    s += t(14, 182, '[1] 16.33333', 'start', 11, 'font-family="ui-monospace,monospace" fill-opacity=".8"')
    s += '<path d="M120 74V120" fill="none" stroke="currentColor" stroke-width="1.6" marker-end="url(#rbarr)"/>'
    s += '<defs><marker id="rbarr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>'
    s += t(127, 102, 'Ctrl+Enter', 'start', 11, 'font-weight="700"')
    return svg(s, 320, 196, 'The four RStudio panes: Script top left, Console bottom left, Environment top right, Files, Plots and Help bottom right')

def fig_folder():
    rows = [(0, 'birds-project/', 'one folder for everything', True), (1, 'birds-project.Rproj', 'double-click to open the project', False),
            (1, 'birds.csv', 'the raw data: never edit by hand', False), (1, 'analysis.R', 'your script', False),
            (1, 'report.qmd', 'your report (Quarto)', False), (1, 'birds-clean.csv', 'saved by write.csv()', False),
            (1, 'birds-hist.png', 'saved by png() ... dev.off()', False), (1, 'report.html', 'made by Render', False)]
    s = ''
    for i, (lvl, name, note, folder) in enumerate(rows):
        y = 20 + i * 22; x = 10 + lvl * 22
        if lvl: s += f'<path d="M{x-12} {y-16}V{y-4}H{x-3}" fill="none" stroke="currentColor" stroke-opacity=".45"/>'
        s += (f'<rect x="{x}" y="{y-11}" width="12" height="9" rx="1.5" fill="var(--rb)" fill-opacity=".8"/>' if folder else
              f'<path d="M{x+1} {y-12}h7l3 3v9h-10z" fill="none" stroke="var(--rb)" stroke-width="1.4"/>')
        s += t(x + 18, y - 2, name, 'start', 12, 'font-family="ui-monospace,monospace" font-weight="700"' if folder else 'font-family="ui-monospace,monospace"')
        s += t(204, y - 2, note, 'start', 11, 'fill-opacity=".75"')
    return svg(s, 400, 192, 'A project folder holding the .Rproj file, the data, the script, the Quarto report and everything they save')

def fig_render():
    s = '<rect x="8" y="58" width="92" height="64" rx="8" fill="var(--rb)" fill-opacity=".12" stroke="var(--rb)" stroke-width="2"/>'
    s += t(54, 84, 'report.qmd', size=12, extra='font-weight="700"') + t(54, 102, 'text + R code', size=11)
    s += t(54, 142, 'press Render', size=12, extra='font-weight="700"')
    outs = [(20, 'report.html', 'format: html'), (80, 'report.docx', 'format: docx'), (140, 'report.pdf', 'format: pdf')]
    for y, a, b in outs:
        s += f'<path d="M102 90 C140 90 150 {y+20} 196 {y+20}" fill="none" stroke="currentColor" stroke-width="1.5" marker-end="url(#rbarr2)"/>'
        s += f'<rect x="200" y="{y}" width="112" height="40" rx="6" fill="none" stroke="currentColor" stroke-opacity=".6"/>'
        s += t(256, y + 17, a, size=12, extra='font-weight="700"') + t(256, y + 32, b, size=10, extra='font-family="ui-monospace,monospace" fill-opacity=".75"')
    s += '<defs><marker id="rbarr2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>'
    return svg(s, 320, 190, 'One Quarto file renders to a web page, a Word file or a PDF, depending on the format line')

def fig_shot():
    import base64
    b = base64.b64encode(open(os.path.join(HERE, 'rbasics', 'rstudio-labelled.webp'), 'rb').read()).decode()
    return (f'<figure class="rbfig"><img class="rbshot" src="data:image/webp;base64,{b}" width="1400" height="891" loading="lazy" '
            'alt="A real RStudio window with the four panes labelled: 1 Script top left, 2 Console bottom left, 3 Environment top right, 4 Files, Plots and Help bottom right">'
            '<figcaption>The real thing: RStudio on Windows. Here the Script pane shows a Quarto document; a plain R script sits in the same place. '
            'Your panes may be arranged differently (Tools › Global Options › Pane Layout).</figcaption></figure>')

RFIGS = {'rsshot': fig_shot(), 'rstudio': fig_rstudio(), 'hist': fig_hist(), 'box': fig_box(), 'scatter': fig_scatter(), 'folder': fig_folder(), 'render': fig_render()}

# ---------- lessons ----------
def S(**k):
    k.setdefault('code', ''); k.setdefault('out', ''); k.setdefault('setup', ''); k.setdefault('fig', ''); k.setdefault('fig2', ''); k.setdefault('run', True); k.setdefault('mean', '')
    return k

RB = {}
RB['tour'] = dict(n='RStudio tour', w='Console vs script, objects, <-, functions and ?help.',
 goal='Find your way around RStudio and run your first lines of R.',
 steps=[
  S(t='Four panes', say='R is the engine that does the sums. RStudio is the dashboard you look at. It has four panes (boxes):', fig='rsshot', fig2='rstudio',
    mean='Write code in the <b>Script</b> (File › New File › R Script) and save it. Put the cursor on a line and press <b>Ctrl+Enter</b> (Cmd+Enter on a Mac): RStudio sends that line to the <b>Console</b>, where R runs it and prints the answer. The <b>Environment</b> lists everything you have stored. Plots and help pages appear bottom right.'),
  S(t='Store a value', say='Type this in your script and run both lines.', code='x <- 5\nx * 2', out='[1] 10',
    mean='<code>&lt;-</code> stores the value 5 under the name x. Read it as "x gets 5". The first line prints nothing; x just appears in the Environment pane. The second line uses x. The <code>[1]</code> only means "first value of the answer". Shortcut for <code>&lt;-</code>: Alt and minus (Option and minus on a Mac).'),
  S(t='Vectors and functions', say='Store three bird counts and take their mean.', code='counts <- c(12, 7, 30)\nmean(counts)', out='[1] 16.33333',
    mean='<code>c()</code> combines values into a vector, a row of values with one name. <code>mean()</code> is a function: a name, then round brackets with the input inside. Try <code>sum(counts)</code>, <code>max(counts)</code> and <code>length(counts)</code> too.'),
  S(t='Ask for help', say='Every function has a help page.', code='?mean\n# anything after a hash sign is a note for humans; R skips it', run=False,
    mean='The help page opens bottom right. Read <b>Usage</b> (how to call it) and <b>Arguments</b> (what you can give it), then scroll to <b>Examples</b> at the bottom: you can copy and run them. Don\'t know the function\'s name? Try <code>??average</code> to search all help pages.'),
 ],
 mistake=dict(t='Capital letters matter', code='mean(Counts)', err="Error: object 'Counts' not found",
  fix='R is case sensitive: <code>Counts</code> and <code>counts</code> are different names. Check the spelling in the Environment pane. The same error appears if you never ran the line that made the object, for example after restarting RStudio. Run your script again from the top.'),
 quiz=[
  dict(q='Where should you type code you want to keep?', opts=['In a script, saved as a .R file', 'In the console', 'In the Environment pane'], a=0,
       why='The console forgets everything when you close RStudio. A saved script lets you, your supervisor or future you rerun the whole analysis.'),
  dict(q='What does <code>n &lt;- 12</code> do?', opts=['Stores 12 under the name n', 'Prints 12', 'Asks whether n is smaller than -12'], a=0,
       why='<code>&lt;-</code> stores a value and prints nothing. Careful with spaces: <code>n &lt; -12</code> (with a space) really does ask "is n smaller than -12?".'),
  dict(q='R says <code>object \'Birds\' not found</code>. What is the most likely cause?', opts=['A typo or wrong capitals, or the line that makes it was never run', 'R needs to be reinstalled', 'You need to install a package'], a=0,
       why='Almost always a spelling difference (Birds vs birds) or a skipped line. Check the Environment pane: is there an object with exactly that name?'),
 ], cards=[], learn=['vars'])

RB['load'] = dict(n='Loading data', w='read.csv(), the working directory and RStudio projects.',
 goal='Get the practice file birds.csv into R as a table you can work with.',
 steps=[
  S(t='Meet the file', say='Download birds.csv with the button below and save it in a folder for this course. A CSV (comma-separated values) file is a plain-text table: one row per line, commas between the columns. Open it in Notepad and you will see this:', dl=True,
    code='', out='site,habitat,trees,birds,woodpecker\nS01,town,17,3,0\nS02,forest,84,24,0\nS03,forest,71,14,1',
    mean='Each row is one survey site (30 sites). <b>habitat</b> is forest, farmland or town. <b>trees</b> is tree cover, in % of the site. <b>birds</b> is how many birds were counted. <b>woodpecker</b> is 1 if a woodpecker was seen and 0 if not. The data are made up for practice.'),
  S(t='Make a project', say='In RStudio: File › New Project › Existing Directory, and pick the folder with birds.csv. Then check where R is looking:', code='getwd()', out='[1] "C:/Users/you/Documents/eco-course"', run=False,
    mean='The <b>working directory</b> is the folder where R looks for files. A project sets it to the project folder every time you open the project (double-click the .Rproj file). Your path will look different. If birds.csv is in that folder, R finds it by its name alone. <code>list.files()</code> shows what R can see there.'),
  S(t='Read the file', say='Read the CSV and store it under the short name d.', code='d <- read.csv("birds.csv")\nnrow(d)\nncol(d)', out='[1] 30\n[1] 5',
    mean='Nothing printed after <code>read.csv()</code>: that is good news. The data are now a <b>data frame</b> called d (a table: rows are sites, columns are variables). The Environment pane shows "30 obs. of 5 variables". <code>nrow()</code> and <code>ncol()</code> count rows and columns.'),
  S(t='No file? Read it from the web', say='You can also read the file straight from this website, without downloading it:', code=f'd <- read.csv("{URL}")', run=False,
    mean='<code>read.csv()</code> accepts a web address as well as a file name. Handy for practice, but for your own data keep a copy in your project folder.'),
 ],
 mistake=dict(t='R can\'t find the file', code='d <- read.csv("birds.csv")', err="Error in file(file, \"rt\") : cannot open the connection\nIn addition: Warning message:\nIn file(file, \"rt\") :\n  cannot open file 'birds.csv': No such file or directory",
  fix='birds.csv is not in the working directory, or the name is spelled differently (birds.csv.txt, Birds.csv). Open your project, run <code>getwd()</code> and <code>list.files()</code>, and move the file there. On Windows, a path copied from File Explorer has backslashes (C:\\Users\\...) which R reads as special characters (error: <code>\'\\U\' used without hex digits</code>). Use forward slashes: <code>"C:/Users/you/birds.csv"</code>.'),
 quiz=[
  dict(q='What is the working directory?', opts=['The folder where R looks for files', 'The folder where R is installed', 'The list of objects in the Environment pane'], a=0,
       why='When you give read.csv() only a file name, R looks in the working directory. getwd() tells you which folder that is.'),
  dict(q='read.csv("birds.csv") says "No such file or directory". What do you check first?', opts=['getwd() and list.files(): is birds.csv in that folder?', 'Reinstall R', 'Rename the columns of the file'], a=0,
       why='The file is almost always in another folder or has a slightly different name. list.files() shows exactly what R can see.'),
  dict(q='Why use an RStudio project?', opts=['It sets the working directory to your project folder every time', 'It makes R run faster', 'read.csv() only works inside a project'], a=0,
       why='A project keeps your scripts, data and working directory together, so your script works on any computer without setwd().'),
 ], cards=[], learn=['tidy'])

RB['look'] = dict(n='Looking at data', w='head(), str(), summary(), factors vs numbers, and NAs.',
 goal='Check that R read your data the way you meant, before any plot or model.',
 steps=[
  S(t='The first rows', say='Run this after reading the data (lesson 2).', code='head(d)', out='  site habitat trees birds woodpecker\n1  S01    town    17     3          0\n2  S02  forest    84    24          0\n3  S03  forest    71    14          1\n4  S04  forest    88    39          1\n5  S05  forest    81    27          0\n6  S06    town    13    10          0',
    mean='<code>head()</code> shows the first 6 rows. The numbers on the left are row numbers. Does it look like your spreadsheet? Same column names, sensible values? <code>tail(d)</code> shows the last 6.'),
  S(t='What type is each column?', say='<code>str()</code> shows the structure: the type of every column.', code='str(d)', out="'data.frame':\t30 obs. of  5 variables:\n $ site      : chr  \"S01\" \"S02\" \"S03\" \"S04\" ...\n $ habitat   : chr  \"town\" \"forest\" \"forest\" \"forest\" ...\n $ trees     : int  17 84 71 88 81 13 17 NA 36 35 ...\n $ birds     : int  3 24 14 39 27 10 6 8 11 7 ...\n $ woodpecker: int  0 0 1 1 0 0 0 0 1 0 ...",
    mean='<b>chr</b> means text (character). <b>int</b> means whole numbers; <b>num</b> would mean numbers with decimals. habitat is text, so R does not treat it as groups yet. There is an <b>NA</b> in trees: a missing value. The <code>$</code> sign picks one column: <code>d$birds</code> is the birds column.'),
  S(t='Summary of every column', say='One line gives a quick summary of everything.', code='summary(d)', out="     site             habitat              trees      \n Length:30          Length:30          Min.   : 9.00  \n Class :character   Class :character   1st Qu.:17.00  \n Mode  :character   Mode  :character   Median :28.50  \n                                       Mean   :41.36  \n                                       3rd Qu.:71.50  \n                                       Max.   :92.00  \n                                       NA's   :2      \n     birds         woodpecker    \n Min.   : 3.00   Min.   :0.0000  \n 1st Qu.: 4.00   1st Qu.:0.0000  \n Median : 8.00   Median :0.0000  \n Mean   :12.17   Mean   :0.2667  \n 3rd Qu.:18.00   3rd Qu.:0.7500  \n Max.   :39.00   Max.   :1.0000  ",
    mean='(Your screen may show all five columns side by side.) For number columns: smallest (Min.), largest (Max.), the middle value (Median), the average (Mean) and the quartiles (a quarter of the sites lie below 1st Qu., three quarters below 3rd Qu.). <b>NA\'s: 2</b> means two sites have no tree cover value. Look for impossible values, like negative counts or 150% tree cover. For a 0/1 column the mean is the share of 1s: woodpeckers were seen at 27% of the sites.'),
  S(t='Text into groups: factors', say='Turn habitat into a <b>factor</b>: a column of group labels.', code='d$habitat <- factor(d$habitat)\nlevels(d$habitat)\nsummary(d$habitat)', out='[1] "farmland" "forest"   "town"    \nfarmland   forest     town \n      10       10       10 ',
    mean='Now R knows habitat has three groups (levels), with 10 sites each. Levels are sorted A to Z, so farmland comes first. In a model the first level becomes the <b>reference level</b>, the group the others are compared with.'),
  S(t='Missing values (NA)', say='Try to take the mean tree cover.', code='mean(d$trees)\nmean(d$trees, na.rm = TRUE)\nsum(is.na(d$trees))', out='[1] NA\n[1] 41.35714\n[1] 2',
    mean='NA means "not available". One unknown value makes the mean unknown, so R answers NA. <code>na.rm = TRUE</code> removes the NAs first. <code>is.na()</code> finds them, and <code>sum()</code> counts them: 2. Ask why they are missing. If the reason has nothing to do with birds (say, two blurry canopy photos), little harm is done. But if, for example, all the missing sites were in one habitat, your results could be biased.'),
 ],
 mistake=dict(t='A number column read as text', code='mean(d$trees)   # str(d) shows trees as chr, not int', err='[1] NA\nWarning message:\nIn mean.default(d$trees) : argument is not numeric or logical: returning NA',
  fix='One odd cell, such as "n/a", "?", a space or a decimal comma (12,5), turns the whole column into text, and mean() gives up. Fix the spreadsheet, or tell R which codes mean missing: <code>read.csv("birds.csv", na.strings = c("NA", "n/a"))</code>. Always run <code>str()</code> right after reading data.'),
 quiz=[
  dict(q='str(d) shows <code>habitat : chr</code>. What does that mean?', opts=['R sees habitat as text, not yet as groups', 'habitat has missing values', 'habitat is a number'], a=0,
       why='chr = character (text). factor(d$habitat) turns it into groups with levels.'),
  dict(q='mean(d$trees) returns NA. Why?', opts=['At least one tree cover value is missing', 'trees is a factor', 'The mean tree cover is zero'], a=0,
       why='A single NA makes the mean unknown. Use na.rm = TRUE, and find out why values are missing.'),
  dict(q='summary() gives woodpecker a mean of 0.2667. What does that tell you?', opts=['Woodpeckers were seen at about 27% of the sites', 'Each site had 0.27 woodpeckers', 'Nothing useful: it is a 0/1 column'], a=0,
       why='The mean of a 0/1 column is the share of 1s: 8 of 30 sites = 0.267.'),
 ], cards=[], learn=['eda', 'factors'])

RB['tables'] = dict(n='Tables and group means', w='table(), aggregate() and tapply(): count and summarise by group.',
 goal='Count sites per group and compare groups with a few numbers.',
 steps=[
  S(t='Count rows per group', say='How many sites are in each habitat?', code='table(d$habitat)', out='\nfarmland   forest     town \n      10       10       10 ',
    mean='<code>table()</code> counts rows. 10 sites per habitat: a balanced design. Very uneven or empty groups can cause trouble in a model later, so count before you model.'),
  S(t='Two-way table', say='Cross habitat with woodpecker (0 = not seen, 1 = seen).', code='table(d$habitat, d$woodpecker)', out='          \n           0 1\n  farmland 9 1\n  forest   5 5\n  town     8 2',
    mean='Rows are habitats, columns are 0 and 1. Woodpeckers were seen at 5 of 10 forest sites, but only 1 of 10 farmland sites. A two-way table also shows empty combinations (a 0 in a cell) that can break a model later.'),
  S(t='Mean per group', say='Average birds per habitat. Read <code>~</code> as "by": birds by habitat.', code='aggregate(birds ~ habitat, data = d, FUN = mean)', out='   habitat birds\n1 farmland   7.2\n2   forest  24.6\n3     town   4.7',
    mean='Forest sites had 24.6 birds on average, town sites 4.7. <code>FUN</code> is the function applied to each group: try <code>median</code>, <code>sum</code> or <code>max</code>. The answer is a data frame, so you can store it and keep working with it.'),
  S(t='The same with tapply()', say='<code>tapply()</code> gives the same numbers as a named vector. Add <code>na.rm = TRUE</code> for columns with NAs.', code='tapply(d$birds, d$habitat, mean)\ntapply(d$trees, d$habitat, mean, na.rm = TRUE)', out='farmland   forest     town \n     7.2     24.6      4.7 \nfarmland   forest     town \n22.33333 78.60000 19.00000 ',
    mean='Forest sites have far more tree cover (79%) than farmland (22%) and town (19%). So habitat and tree cover move together. Put both in one model and it will struggle to tell which one matters for birds. Tables like this warn you early.'),
 ],
 mistake=dict(t='table() counts sites, not birds', code='table(d$habitat)   # forest: 10', err='',
  fix='10 is the number of forest <i>sites</i> (rows), not the number of birds. To add up the birds, use <code>aggregate(birds ~ habitat, data = d, FUN = sum)</code>, which gives forest 246, farmland 72, town 47. And <code>table(d$birds)</code> counts how many sites had each exact count, which is rarely what you want.'),
 quiz=[
  dict(q='table(d$habitat) shows <code>forest 10</code>. What is 10?', opts=['The number of forest sites (rows)', 'The number of birds in forest', 'The mean number of birds in forest'], a=0,
       why='table() counts rows. Each row is a site.'),
  dict(q='Which line gives the total number of birds per habitat?', opts=['aggregate(birds ~ habitat, data = d, FUN = sum)', 'table(d$birds)', 'tapply(d$habitat, d$birds, sum)'], a=0,
       why='aggregate() applies FUN to birds within each habitat. In tapply() the values come first and the groups second, so the third option has them swapped.'),
  dict(q='In table(d$habitat, d$woodpecker), the farmland row reads <code>9 1</code>. What does it mean?', opts=['A woodpecker was seen at 1 of 10 farmland sites', '9 woodpeckers were seen in farmland', 'Farmland sites had 9 birds on average'], a=0,
       why='The columns are the values of woodpecker: 0 (not seen) at 9 sites, 1 (seen) at 1 site.'),
 ], cards=[], learn=['eda'])

RB['plots'] = dict(n='First plots', w='hist(), boxplot() and plot(): see your data before you model it.',
 goal='Make the three plots you will use most, and read what they show.',
 steps=[
  S(t='Histogram', say='How are the bird counts spread out?', code='hist(d$birds)', fig='hist', out='',
    mean='Each bar counts the sites in a bin: 10 sites had 0 to 5 birds, 8 had 5 to 10, and so on. Most sites have few birds and a few have many: a long tail to the right. That is typical for counts. It is only a hint, though: you choose the model mainly from how the data were collected (here, birds were counted), not from the histogram alone.'),
  S(t='Box plot by group', say='Compare habitats. The formula <code>birds ~ habitat</code> means birds (up the side) by habitat (along the bottom).', code='boxplot(birds ~ habitat, data = d)', fig='box',
    mean='The thick line is the <b>median</b>. The box holds the middle half of the sites. The dashed whiskers reach the furthest sites that are not unusually far out. The circles are sites far from the others in their group (here: one farmland site with 12 birds, two town sites with 9 and 10). Forest is much higher. Its box is also taller: where there are more birds, counts vary more. That is another sign of count data.'),
  S(t='Scatter plot', say='Does tree cover go with more birds? Add axis labels with <code>xlab</code> and <code>ylab</code>.', code='plot(birds ~ trees, data = d,\n     xlab = "Tree cover (%)", ylab = "Birds counted")', fig='scatter',
    mean='Each circle is one site (28 of them: R quietly skips the 2 sites with NA tree cover). More trees, more birds. Ask three questions: is it a straight line or a curve? Does the spread get wider to the right? Are there odd points? Here the cloud fans out a little: wider spread at high counts.'),
 ],
 mistake=dict(t='A histogram of groups', code='hist(d$habitat)', err="Error in hist.default(d$habitat) : 'x' must be numeric",
  fix='A histogram is for numbers. For groups, count them and draw a bar chart: <code>barplot(table(d$habitat))</code>. And <code>plot(d$birds)</code> on its own plots the counts against the row number, which means nothing here: give it an x as well, as in <code>plot(birds ~ trees, data = d)</code>.'),
 quiz=[
  dict(q='In a box plot, the thick line inside the box is the...', opts=['Median', 'Mean', 'Maximum'], a=0,
       why='Box plots show the median (the middle value), not the mean.'),
  dict(q='In <code>plot(birds ~ trees, data = d)</code>, what goes on the y axis (up the side)?', opts=['birds', 'trees', 'Both, one after the other'], a=0,
       why='Left of ~ goes up the side, right of ~ along the bottom. Same order as a model: response ~ predictor.'),
  dict(q='Your histogram of bird counts has a long tail to the right. What is a good first thought?', opts=['Normal for counts. Since birds are counts, a Poisson GLM is a natural model to try', 'Delete the biggest values', 'The data must be wrong'], a=0,
       why='Skewed counts are normal, and big values are real data. The model should fit the data, not the other way round. The histogram is a hint; the fact that birds are counts is the main reason to try a Poisson GLM. See the Poisson GLM card.'),
 ], cards=['pois'], learn=['hist', 'eda'])

RB['model'] = dict(n='Reading model output', w='lm() and summary(): estimate, standard error and p-value in plain words.',
 goal='Fit your first model and understand every line R prints back.',
 steps=[
  S(t='Fit a straight line', say='Model birds as a straight-line function of tree cover. Read it as "birds explained by trees".', code='fit <- lm(birds ~ trees, data = d)\nsummary(fit)', out="\nCall:\nlm(formula = birds ~ trees, data = d)\n\nResiduals:\n    Min      1Q  Median      3Q     Max \n-8.0986 -2.5409 -0.3697  2.1217 11.4581 \n\nCoefficients:\n            Estimate Std. Error t value Pr(>|t|)    \n(Intercept) -0.63515    1.39003  -0.457    0.652    \ntrees        0.32019    0.02749  11.649 8.08e-12 ***\n---\nSignif. codes:  \n0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1\n\nResidual standard error: 4.233 on 26 degrees of freedom\n  (2 observations deleted due to missingness)\nMultiple R-squared:  0.8392,\tAdjusted R-squared:  0.833 \nF-statistic: 135.7 on 1 and 26 DF,  p-value: 8.076e-12\n",
    mean='Don\'t panic: the next two steps go through it line by line. <code>lm()</code> means linear model. <code>fit</code> now holds the whole fitted model, and <code>summary()</code> prints the report.'),
  S(t='The Coefficients table', say='This is the part you will read most. One row per term in the model.', code='coef(fit)\nconfint(fit)', out='(Intercept)       trees \n -0.6351515   0.3201936 \n                 2.5 %    97.5 %\n(Intercept) -3.4923905 2.2220875\ntrees        0.2636918 0.3766955',
    mean='<b>Estimate</b> for trees, 0.32: each extra 1% of tree cover goes with about 0.32 more birds, so 10% more trees means about 3 more birds. <b>Intercept</b>, -0.64: the line\'s prediction at 0% tree cover. <b>Std. Error</b>, 0.027: how uncertain the estimate is. The 95% confidence interval from <code>confint()</code>, 0.26 to 0.38, is roughly the estimate ± 2 standard errors. <b>t value</b> is the estimate divided by its standard error. <b>Pr(&gt;|t|)</b> is the p-value: 8.08e-12 means 0.00000000000808. A slope this far from zero would be very surprising if tree cover had no link with birds. The stars just repeat the p-value.'),
  S(t='The lines at the bottom', say='Back to the bottom of the summary(fit) output.', code='',
    mean='<b>Residual standard error: 4.233</b>: sites typically sit about 4 birds above or below the line. <b>26 degrees of freedom</b>: 28 sites minus the 2 estimates. <b>(2 observations deleted due to missingness)</b>: the 2 sites with NA tree cover were left out without asking, so the model used 28 sites, not 30. Always check this line. <b>R-squared 0.84</b>: tree cover explains 84% of the variation in bird numbers. The <b>F-statistic</b> line tests the whole model against one with no predictors.'),
  S(t='Predict, and spot a problem', say='What does the line predict for 0%, 50% and 90% tree cover?', code='predict(fit, data.frame(trees = c(0, 50, 90)))', out='         1          2          3 \n-0.6351515 15.3745308 28.1822766 ',
    mean='Minus 0.6 birds at 0% tree cover: impossible! Part of the problem is that no site had less than 9% tree cover, so 0% is outside the data (extrapolation). But the deeper problem is that a straight line can go below zero, and counts cannot. Together with the skewed histogram and the wider spread at high counts (lesson 5), this says: birds are counts, so try a <b>Poisson GLM</b> next: <code>glm(birds ~ trees, family = poisson, data = d)</code>, and then check it for overdispersion, as the card explains. And woodpecker is 0/1, which is a job for a <b>logistic GLM</b>: <code>glm(woodpecker ~ trees, family = binomial, data = d)</code>. Open the cards below.'),
 ],
 mistake=dict(t='A tiny p-value means a big effect', code='trees  0.32019  0.02749  11.649  8.08e-12 ***', err='',
  fix='The p-value says how surprising the data would be if there were no effect at all. It does not say how big or important the effect is. For that, read the <b>Estimate</b> in real units (0.32 birds per 1% tree cover) and its confidence interval. With lots of data, even a tiny, unimportant effect gets a tiny p-value. Also: the intercept\'s p-value (0.652) is usually not interesting. It only tests whether the line crosses zero birds at 0% trees.'),
 quiz=[
  dict(q='The Estimate for trees is 0.32. What does it mean?', opts=['Each extra 1% of tree cover goes with about 0.32 more birds', '32% of the birds live in trees', 'The p-value is 0.32'], a=0,
       why='An estimate (slope) is the change in the response for one unit more of the predictor, in the response\'s own units: birds per 1% tree cover.'),
  dict(q='The output says "(2 observations deleted due to missingness)". What happened?', opts=['The 2 sites with NA tree cover were left out: the model used 28 sites', 'R deleted 2 rows from your file', '2 outliers were removed'], a=0,
       why='lm() drops rows with an NA in any variable of the model. Your file is untouched, but the model saw fewer data than you might think.'),
  dict(q='The line predicts -0.6 birds at 0% tree cover. What does that suggest?', opts=['A Poisson GLM, which keeps predictions above zero, may fit counts better', 'Birds can be negative', 'Show more decimals'], a=0,
       why='A Poisson GLM models the log of the expected count, so its predictions can never drop below zero. See the Poisson GLM card.'),
 ], cards=['lm', 'pois', 'logit'], learn=['summary', 'se', 'pval', 'effect', 'glmparts'])

RB['save'] = dict(n='Saving your work', w='One project folder, then save scripts, data, plots and a Quarto report (HTML, Word, PDF).',
 goal='Keep everything for one analysis in one folder, and save your code, data, plots and a finished report.',
 steps=[
  S(t='One folder for everything', say='Keep the script, the data and everything you save in <b>one folder</b>. Then R finds your files by their name alone, and the whole folder works on any computer. Step by step:', fig='folder',
    mean='<b>1.</b> In File Explorer (Finder on a Mac), make a folder, for example <code>birds-project</code>, and put birds.csv in it. <b>2.</b> In RStudio: File › New Project › Existing Directory › Browse, pick that folder, then Create Project. RStudio makes <code>birds-project.Rproj</code> and sets the working directory to the folder. <b>3.</b> Save every script and report into that folder; the Files pane shows it. <b>4.</b> Next time, open the project by double-clicking the .Rproj file (or File › Open Project). <b>5.</b> In your code, use only file names such as <code>"birds.csv"</code>, never full paths like <code>"C:/Users/you/Desktop/birds.csv"</code>. Those are called relative paths, and they keep working when you move the folder or send it to a classmate.'),
  S(t='No project? Set the folder by hand', say='Without a project, tell R which folder to use, then check it.', code='setwd("C:/Users/you/Documents/birds-project")   # forward slashes!\ngetwd()', out='[1] "C:/Users/you/Documents/birds-project"', run=False,
    mean='<code>setwd()</code> sets the working directory and <code>getwd()</code> shows it. Easier: with your script saved in the folder, use Session › Set Working Directory › To Source File Location. Either way you have to do it again every time you open RStudio, and a <code>setwd()</code> line with your own path breaks on anyone else\'s computer. That is why projects are better.'),
  S(t='Save the script', say='Press <b>Ctrl+S</b> (Cmd+S on a Mac) and give it a name, for example <code>analysis.R</code>, in the project folder.',
    mean='The script is your recipe: anyone can rerun it and get the same results. Save often. A tab name in red with a * means unsaved changes. Tip: in Tools › Global Options › General, untick "Restore .RData into workspace at startup" and set "Save workspace to .RData on exit" to Never. Then every session starts empty and your script, not leftover objects, is the true record of your work.'),
  S(t='Save data', say='Save a cleaned-up copy of your data as a new CSV file. Keep the raw birds.csv untouched.', code='d$habitat <- factor(d$habitat)\nwrite.csv(d, "birds-clean.csv", row.names = FALSE)',
    mean='Nothing is printed, but birds-clean.csv now appears in the Files pane. <code>row.names = FALSE</code> stops R from adding an extra column of row numbers. Note that a CSV only keeps text and numbers: when you read it back, habitat is text again, so run <code>factor()</code> again in your script.'),
  S(t='Save a plot', say='Draw the plot into a file instead of the Plots pane.', code='png("birds-hist.png", width = 800, height = 600)\nhist(d$birds)\ndev.off()', out='null device \n          1 ', setup='graphics.off()',
    mean='<code>png()</code> opens an image file, the plot goes into it, and <code>dev.off()</code> closes the file so it is saved. Then R prints the name of the plot window it goes back to: "null device 1" if no other plot is open, or "RStudioGD 2" if your Plots pane already shows a plot. Either way, it just means the file is saved. Use <code>pdf("birds-hist.pdf")</code> for a PDF. Without code: in the Plots pane, click Export › Save as Image… or Save as PDF….'),
  S(t='Make a report with Quarto', say='A Quarto document (.qmd) mixes your text with R code. In RStudio: File › New File › Quarto Document…, save it as <code>report.qmd</code> in the project folder, and write something like this:', code=QMD, run=False, fig='render',
    mean='The part between the <code>---</code> lines sets the title and the output format. Grey blocks starting with <code>```{r}</code> are code chunks: R runs them and puts the output and plots into the report. Press <b>Render</b> (Ctrl+Shift+K) and RStudio makes <code>report.html</code> next to the .qmd. For Word, change the line to <code>format: docx</code>; for PDF, <code>format: pdf</code>. PDF needs LaTeX once: in RStudio\'s Terminal tab, run <code>quarto install tinytex</code>. Quarto comes with recent versions of RStudio. R Markdown (.Rmd) is the older version of the same idea and works the same way.'),
 ],
 mistake=dict(t='The report can\'t find your data', code='```{r}\nsummary(d)   # but d was only made in the console\n```', err="Quitting from lines 8-9 [unnamed-chunk-1] (report.qmd)\nError in eval(expr, envir, enclos) : object 'd' not found",
  fix='Render starts R from scratch: it does not see the objects in your Environment pane, only what the .qmd itself does. Put <code>d &lt;- read.csv("birds.csv")</code> in the first chunk, and keep birds.csv in the same folder as the .qmd, because a .qmd always looks for files in its own folder. A report that renders is the best proof that your analysis can be repeated.'),
 quiz=[
  dict(q='Where should birds.csv, analysis.R and report.qmd go?', opts=['All in one project folder', 'Data on the Desktop, scripts in Documents', 'Anywhere: R searches the whole computer'], a=0,
       why='R only looks in the working directory. One project folder keeps the working directory right, and the folder works on any computer.'),
  dict(q='Which file path is best in a shared script?', opts=['read.csv("birds.csv")', 'read.csv("C:/Users/you/Desktop/birds.csv")', 'read.csv("C:\\Users\\you\\birds.csv")'], a=0,
       why='A relative path (just the file name) works for anyone who has the project folder. A full path only works on your own computer.'),
  dict(q='You ran <code>png("hist.png")</code> and <code>hist(d$birds)</code>, but hist.png is empty. What is missing?', opts=['dev.off()', 'save()', 'print()'], a=0,
       why='dev.off() closes the image file. Until then, the plot is not written to it.'),
  dict(q='Your Quarto report renders to HTML. How do you get a Word file?', opts=['Change format: html to format: docx and render again', 'Copy and paste from the web page', 'Rename report.qmd to report.docx'], a=0,
       why='The format line decides the output. One .qmd can make HTML, Word or PDF.'),
 ], cards=[], learn=['tidy', 'reality'])

_order = ['tour', 'load', 'look', 'tables', 'plots', 'model', 'save']
assert sorted(_order) == sorted(RB)
RB = {k: RB[k] for k in _order}
for k, l in RB.items():
    for s in l['steps']:
        s.setdefault('dl', False)

# Cards whose "In R" box links to an R Basics lesson. Every other card links to lesson 1.
RB_FOR = {'lm': 'model', 'slr': 'model', 'pois': 'model', 'logit': 'model', 'ancova': 'model', 'ttest1': 'model'}
