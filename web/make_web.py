"""Turn the artifact build (../index.html) into a standalone website (site/index.html).

The feedback sheet changes: claude.ai comments do not exist on a plain website,
so the sheet offers a prefilled GitHub issue plus the copy-message fallback.
The footer and the feedback sheet also link to CONTRIBUTING.md on GitHub.
Usage (from this folder): python3 make_web.py ../index.html site/index.html
"""
import sys, pathlib

REPO = "vincentsaflunds/eco-model-cards"
src, out = sys.argv[1], sys.argv[2]
h = pathlib.Path(src).read_text(encoding="utf-8")

def sub(old, new, count=1):
    global h
    n = h.count(old)
    if n != count:
        sys.exit(f"expected {count} match(es), found {n}: {old[:70]!r}")
    h = h.replace(old, new)

# 1. No claude.ai runtime: comments are never available.
sub("cmP=(window.claude&&typeof window.claude.use==='function')?Promise.race([window.claude.use('comments').catch(()=>null),new Promise(r=>setTimeout(()=>r(null),10000))]):Promise.resolve(null)",
    "cmP=Promise.resolve(null)")

# 2. Fallback text + GitHub issue button.
sub("<p>Comments are not available in this view (for example on a public link, or when you are not signed in). Write your feedback here, copy it, and send it to whoever shared this page with you.</p>",
    "<p>Write your feedback below. Then either open it as a GitHub issue (needs a free GitHub account), or copy it and send it to whoever shared this page with you.</p>")
sub('<button type="button" class="fbsend" id="fbcopy">Copy message</button>',
    '<button type="button" class="fbsend" id="fbissue">Open as a GitHub issue</button> <button type="button" class="fbsend" id="fbcopy">Copy message</button>')
sub("if(e.target.id==='fbcopy'){",
    "if(e.target.id==='fbissue'){const card=$('fbcard').value;const msg=($('fbmsg').value||'').trim();"
    "const t=(card?'['+M[card].n+'] ':'[Whole page] ')+(msg?msg.split('\\n')[0].slice(0,70):'Feedback');"
    "const b='**Card:** '+(card?M[card].n+' ('+card+')':'Whole page')+'\\n\\n'+(msg||'_Describe the mistake or suggestion here. A class or slide number helps._')+'\\n\\n---\\nSent from the model cards website.';"
    f"window.open('https://github.com/{REPO}/issues/new?title='+encodeURIComponent(t)+'&body='+encodeURIComponent(b),'_blank','noopener');"
    "$('fbstatus').textContent='GitHub opened in a new tab. Check the text and press Create.';}\n if(e.target.id==='fbcopy'){")

# 3. "How to contribute" links (footer and feedback sheet) to the contributor guide.
CONTRIB = f"https://github.com/{REPO}/blob/main/CONTRIBUTING.md"
sub('Flag an error or suggest a card</button></p></div></footer>',
    f'Flag an error or suggest a card</button> · <a class="linkbtn" href="{CONTRIB}" target="_blank" rel="noopener">How to contribute</a></p></div></footer>')
sub("or copy it and send it to whoever shared this page with you.</p>",
    f'or copy it and send it to whoever shared this page with you. Want to fix it yourself? Read <a class="linkbtn" href="{CONTRIB}" target="_blank" rel="noopener">how to contribute</a>.</p>')

# 4. Basic page metadata for sharing and search.
sub('<meta name="viewport" content="width=device-width, initial-scale=1">',
    '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
    '<meta name="description" content="Ecological model cards: an unofficial study aid for picking a statistical model for ecological data, from ANOVA and GLMs to occupancy, N-mixture, GAM, spatial, point-process and time-series models.">\n'
    '<meta property="og:title" content="Ecological model cards">\n'
    '<meta property="og:description" content="Tick what your data looks like and see which statistical models fit. Unofficial study aid.">')

# 5. R Basics: no claude.ai downloads capability on the website; the page falls back to a normal browser download.
sub("const rbDLP=(window.claude&&typeof window.claude.use==='function')?window.claude.use('downloads').catch(()=>null):Promise.resolve(null);",
    "const rbDLP=Promise.resolve(null);")

assert "window.claude" not in h
pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
pathlib.Path(out).write_text(h, encoding="utf-8")
print("wrote", out, len(h), "chars")
