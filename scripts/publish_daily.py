import argparse, datetime as dt, json, pathlib, os, tempfile
from zoneinfo import ZoneInfo
START=dt.date(2026,12,5)
LOCALES={'ko','en','zh-CN','de','ja','es'}
def validate(d):
    date=dt.date.fromisoformat(d['date']); n=(date-START).days+1
    assert 1<=n<=365 and d['id']==f'day-{n:03}' and d['schema_version']==1
    assert all(isinstance(d[k],str) and d[k].strip() for k in ('creator','theme','url','principle','review_status','publication_status','audio_status'))
    assert d['creator']=='Moon Choon Sik' and d['url']=='https://ggsr333.github.io/ggsr6/'
    assert len(d['languages'])==6 and {l['locale'] for l in d['languages']}==LOCALES
    for l in d['languages']:
        assert all(isinstance(l[k],str) and l[k].strip() for k in ('label','sentence','pronunciation'))
        assert l['keywords'] and all(isinstance(w[k],str) and w[k].strip() for w in l['keywords'] for k in ('word','meaning'))
    assert set(d['missions'])=={'Goal','Go','Stop','Repeat'} and all(isinstance(v,str) and v.strip() for v in d['missions'].values())
    return date

def run(root,today,write=True):
    target=root/'lessons.json'; doc=json.loads(target.read_text(encoding='utf-8')); old=doc['days']; assert old
    known={}; themes=set()
    for d in old:
        date=validate(d); assert date not in known and d['theme'] not in themes; known[date]=d; themes.add(d['theme'])
    assert sorted(known)==[START+dt.timedelta(days=i) for i in range(len(old))]
    candidates={}
    for p in sorted((root/'incoming').glob('day-*.json')):
        d=json.loads(p.read_text(encoding='utf-8')); date=validate(d); assert p.stem==d['id'] and date not in candidates
        if date in known: assert d==known[date], 'Published content conflict'
        candidates[date]=d
    new=[]; next_date=START+dt.timedelta(days=len(old))
    while next_date<=today and next_date in candidates:
        d=candidates[next_date]; assert d['theme'] not in themes; themes.add(d['theme']); new.append(d); next_date+=dt.timedelta(days=1)
    if next_date<=today and next_date<START+dt.timedelta(days=365): print('NOTICE: missing content for',next_date)
    if new and write:
        doc['days']=old+new
        fd,tmp=tempfile.mkstemp(dir=root); os.close(fd)
        try:
            pathlib.Path(tmp).write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); os.replace(tmp,target)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
    print('New lessons:',len(new)); return len(new)
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('--root',type=pathlib.Path,default=pathlib.Path('.')); a.add_argument('--date',type=dt.date.fromisoformat); a.add_argument('--dry-run',action='store_true'); args=a.parse_args(); run(args.root,args.date or dt.datetime.now(ZoneInfo('Asia/Seoul')).date(),not args.dry_run)
