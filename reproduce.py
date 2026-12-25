"""Reproduce the textile study. No workbook required for the default checks."""
import argparse, os, sys, subprocess
from pathlib import Path
base=Path(__file__).resolve().parent
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('--workbook',type=Path,help='Version 1 original 21-column knitting workbook')
cli.add_argument('--refit',action='store_true',help='Use a previously prepared textile extract')
cli.add_argument('--controls',action='store_true',help='Refit just the matched controls from a prepared extract')
cli.add_argument('--transfer',action='store_true',help='Re-solve the transfer experiments on the aggregate tables')
a=cli.parse_args()
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',MPLBACKEND='Agg',PYTHONDONTWRITEBYTECODE='1')
def call(s,*arg):
    print(s,flush=True)
    subprocess.run([sys.executable,s+'.py',*arg],cwd=base/'study',check=True)
if a.workbook:call('knit_source',str(a.workbook.resolve()))
if a.refit or a.workbook or a.controls:
    if not (base/'study/data/knit.csv.gz').exists():cli.error('Use --workbook with the raw workbook first')
    if a.controls and not (a.refit or a.workbook):call('access_cost')
if a.refit or a.workbook:
    for s in ('experiment','policy_replay','day_check','team','power_team','ontology_study','ontology_edges',
              'counterfactual','reference_strata','access_cost','outcome_check','frontier','robust_family','plot_ontology','plot_team','plot_frontier'):
        call(s)
    call('sensitivity')
if a.refit or a.workbook or a.transfer:
    call('transfer_dro')
    call('plot_transfer')
    subprocess.run([sys.executable,'build-transfer.py'],cwd=base,check=True)
for s in ('check_team','check_ontology','check_frontier','check_transfer','release_audit','audit_joint','check_extensions'):
    call(s)
call('controls/verify')
call('controls/report')
call('sensitivity','--verify')
for s in ('curtailment','check_curtailment','operating'):
    call(s)
print('TEX-KNOW checks passed.')
