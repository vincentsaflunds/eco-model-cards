"""Write run_card_code.R: every card's R code, run on simulated data from card_code_setup.S.
Usage (from src/tests): python3 make_card_test.py   then   Rscript run_card_code.R
"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
spec = importlib.util.spec_from_file_location('data', os.path.join(HERE, '..', 'data.py')); d = importlib.util.module_from_spec(spec); spec.loader.exec_module(d)
import card_code_setup as cs
out = ['options(warn = 1); set.seed(1)',
       '# Each card prints "RESULT <card>: OK" or the error it hit. Missing packages show as errors.']
for k, m in d.M.items():
    code = m['code']
    if k in cs.PART: code = '\n'.join(code.split('\n')[:cs.PART[k]])
    setup = cs.S.get(k, 'stop("no test data written for this card yet")')
    out.append(f'cat("\\n=== {k}\\n"); local({{ set.seed(2); res <- tryCatch({{ {setup}\n{code}\n; "OK" }}, error = function(e) paste("ERROR:", conditionMessage(e))); cat("RESULT {k}:", res, "\\n") }})')
open(os.path.join(HERE, 'run_card_code.R'), 'w').write('\n'.join(out) + '\n')
print(len(d.M), 'cards written,', sum(k not in cs.S for k in d.M), 'without test data')
