"""Re-run the R Basics lesson code in R and compare with the output printed on the lessons.
Usage (from src/): python3 -I tests/check_rbasics.py   (needs Rscript; base R only)"""
import importlib.util, json, os, shutil, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); src = os.path.dirname(here)
sp = importlib.util.spec_from_file_location('rbasics', os.path.join(src, 'rbasics.py')); rb = importlib.util.module_from_spec(sp); sp.loader.exec_module(rb)
blocks = [(k, i, s['code'], s.get('setup', '')) for k, l in rb.RB.items() for i, s in enumerate(l['steps']) if s['code'] and s['run']]
r = ['options(width = 60)', 'pdf(NULL)  # plots go nowhere, no Rplots.pdf', 'outs <- list()']
for k, i, code, setup in blocks:
    if setup: r.append(setup)
    r.append(f'outs[[{json.dumps(k + str(i))}]] <- paste(capture.output(source(textConnection({json.dumps(code)}), print.eval = TRUE, echo = FALSE)), collapse = "\\n")')
r.append('writeLines(jsonlite_free <- vapply(names(outs), function(n) paste0("@@", n, "\\n", outs[[n]]), ""))')
with tempfile.NamedTemporaryFile('w', suffix='.R', delete=False) as f:
    f.write('\n'.join(r)); path = f.name
work = tempfile.mkdtemp()  # run in a scratch folder: lessons save files (plots, CSVs)
shutil.copy(os.path.join(src, 'rbasics', 'birds.csv'), work)
res = subprocess.run(['Rscript', path], cwd=work, capture_output=True, text=True)
if res.returncode: print(res.stderr); sys.exit(1)
got = {}
for chunk in res.stdout.split('@@')[1:]:
    name, _, body = chunk.partition('\n'); got[name] = body.rstrip('\n')
bad = 0
for k, i, code, setup in blocks:
    want = rb.RB[k]['steps'][i]['out'].rstrip(); have = got.get(k + str(i), '').rstrip()
    want, have = want.lstrip('\n'), have.lstrip('\n')
    if [l.rstrip() for l in want.split('\n')] != [l.rstrip() for l in have.split('\n')]:
        bad += 1; print(f'--- {k} step {i+1} differs ---\nlesson:\n{want}\nR:\n{have}\n')
print(f'{len(blocks) - bad} of {len(blocks)} code blocks print what the lesson shows')
sys.exit(1 if bad else 0)
