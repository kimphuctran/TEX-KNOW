"""Write the knitting replay payload. Accept an optional path to the study results."""
from pathlib import Path
from csv import DictReader
import json
import sys

root = Path(__file__).resolve().parent
folders = [root/'study/results', root.parent/'study/results', root.parent/'work/study/results']
source = Path(sys.argv[1]) if len(sys.argv)>1 else next(f for f in folders if (f/'dro_replay.csv').is_file())
rows = ['penalty_0', 'known_f000', 'joint_tv_05_f000', 'single_00_p00_f000',
        'pair_00_p00_f000', 'pair_00_p05_f000']
payload = {}
with (source/'dro_replay.csv').open() as f:
    replay = {(r['target'], r['rule']):r for r in DictReader(f)}
for test in ('August', 'new_lots'):
    payload[test] = [{key:float(replay[test,rule][key]) for key in
                      ('J','worst','spend','error','G1','L0','P0')} | {'id':rule}
                     for rule in rows]
(root/'transfer-data.js').write_text('window.TEX_TRANSFER='+json.dumps(payload,separators=(',',':'),allow_nan=False)+';\n')
