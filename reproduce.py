"""Reproduce the public TEX-KNOW calculations from the repository root."""
from pathlib import Path
import argparse, sys, os, subprocess
P=Path(__file__).resolve().parent
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('--workbook',type=Path,help='Raw Mendeley .xlsx workbook, version 1 (not the processed CSV)')
cli.add_argument('--full',action='store_true',help='Include both public UCI datasets and all controls')
cli.add_argument('--controls',action='store_true',help='Rerun the synthetic controls and exact certificate checks')
a=cli.parse_args()
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',MPLBACKEND='Agg')
def call(script,*args,base='study'):
    print(script,flush=True)
    subprocess.run([sys.executable,script+'.py',*args],check=True,cwd=P/base)
if a.full and not (a.workbook or (P/'study/data/knit.csv.gz').exists()):
    cli.error('Supply --workbook with the raw Mendeley file for the full experiment')
if a.controls or a.full:
    if not a.full:call('robust_family')
    src=P/'original'
    (src/'paper').mkdir(exist_ok=True)
    for js in ['origin/test.js','site/test.js','audit_source.js']:
        subprocess.run(['node',js],check=True,cwd=src)
    for script in ('experiment','geometry','boundary','dependence','saddle_lp','verify','summary','figures'):
        call('study/'+script,base='original')
    for s in ('exact_bands','bands','dirichlet','separation','leaf_audit','rollout','protected','release_audit'):
        call(s)
if a.workbook:call('knit_source',str(a.workbook.resolve()))
if a.workbook or a.full:
    extra=[] if a.full else ['--knit-only']
    if a.full:call('prepare','../input')
    call('experiment','../input',*([ ] if a.full else ['knit']))
    call('policy_replay','../input',*extra)
    call('day_check')
    call('missing')
    call('team','../input',*extra)
    call('power_team',*extra)
    call('check_team',*extra)
    call('ontology_study')
    call('ontology_edges')
    call('plot_ontology')
    call('counterfactual')
    call('frontier')
    call('robust_family','--knit')
    call('plot_frontier')
    if a.full:
        call('finite_batch')
        call('plot_revision')
        call('plot_team')
call('check_frontier')
call('check_ontology')
call('check_results',base='.')
call('check_team')
