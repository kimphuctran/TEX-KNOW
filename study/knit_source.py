"""Reconstruct the analysis extract from the original Mendeley workbook.
For a full refit, this script creates a local extract without the original lot codes.
The public checks and transfer experiments run from the aggregate tables.
"""
import pandas as pd, numpy as np, hashlib, sys
from pathlib import Path
from datetime import datetime
def tidy(x):
    if pd.isna(x): return 'UNKNOWN'
    if isinstance(x, datetime): return f'{x.day}/{x.month}'
    return ' '.join(str(x).strip().upper().split())
def convert(source,out):
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='52a886f5eb01d5c114d56dcc54fa0698cfb82a73563536bbff2c93ffed9f2f7f'
    a=pd.read_excel(source,engine='openpyxl')
    assert a.shape==(12569,21)
    dt=pd.to_datetime(a['Production Date'].map(tidy),format='%d-%m-%Y')
    lots=[{v.strip().upper() for v in x.split(',') if v.strip()} for x in a['Lot'].fillna('')]
    prev=set().union(*(s for s,m in zip(lots,dt.dt.month) if m<8))
    new=np.array([bool(s) and not (s&prev) for s in lots]) & (dt.dt.month==8)
    q=pd.to_numeric(a['Reject Qty'],errors='coerce')
    assert (q.dropna()>=0).all() and (q>0).sum()==298
    data=pd.DataFrame(dict(date=dt,novel=new.astype(int),rejection=np.where(q.isna(),-1,(q>0).astype(int)),
                         absent=a['Reject Qty'].isna().astype(int),GSM=pd.to_numeric(a.GSM.map(tidy))))
    for old,name in zip(['M/C Brand','M/C Dia & Gauge','Construction','Yarn Count','Composition','Stich'],
                  ['brand','machine','construction','yarn','composition','stitch']):
        data[name]=a[old].map(tidy)
    out.parent.mkdir(parents=True,exist_ok=True)
    data.to_csv(out,index=False,compression={'method':'gzip','mtime':0})
    print(data.shape, data.novel.sum(),data.rejection.value_counts())
if __name__=='__main__':
    convert(Path(sys.argv[1]), Path('data/knit.csv.gz'))
