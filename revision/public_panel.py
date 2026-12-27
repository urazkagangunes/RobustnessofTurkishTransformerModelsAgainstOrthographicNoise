"""Select new, disjoint public-release groups before local BERTurk inference."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import sys,csv,json,re
from robustness.common import LABELS, read_rows, write_rows, write_json, rng, sha256
from robustness.leakage import fingerprint
from scripts.prepare_transfer import independent, propose
from scripts.phase2_sources import exclusions
from scripts.phase2_panel import safe
from scripts.phase2_benchmark import DATA,BUNDLE
from phase5.study import require

BASE=Path('results/revision/public')
PUB=Path('tmp/TRSAv1-public.csv')
RELEASE='9a4ed0fdb4ae45f2d16322d9b459b4e924c39b2c18c43c29378adc417d966589'
KEY='public-trsa-v1-exploratory-20261227'
PLAN=dict(key=KEY, public_sha256=RELEASE, scope='exploratory; no retraining or human reference',
          primary='400 per source class x comma status, blind to screen, 800 shortlisted per cell',
          challenge='from remaining groups, min(60, smallest cell) per class x comma x screen; 160 shortlisted per cell',
          outcome='source-label macro-F1 on raw reviews, per seed then averaged',
          policies=['A','B','C','D','guard'],seeds=[42,43,44],
          differences=['C-B','C-A','D-A','guard-D','guard-A'],
          resampling='10000 paired draws within design cells, preserving all seeds, seed 20261222; descriptive percentile intervals only',
          units='unique normalized public text, exclude prior groups, no pooling the two samples',
          screen='original 50 mappings', length=[25,240])
def prior(folder):
    base,blocked=exclusions(folder,DATA,BUNDLE,Path('data/upstream/fsmtsa.csv'))
    for d in (Path('data/transfer_v1'),BUNDLE,Path('results/phase2b'),Path('results/phase2b_v2')):
        for name in ('external','dev','main','diagnostic'):
            file=d/(name+'.jsonl')
            if file.exists():
                base.extend(r[k] for r in read_rows(file) for k in ('text','corrected'))
    blocked.update(map(fingerprint,base))
    for split in ('validation','test'):
        blocked.update(fingerprint(r['text']) for r in read_rows(DATA/(split+'.jsonl')))
    return list(dict.fromkeys(base)),blocked

def select(folder):
    BASE.mkdir(exist_ok=True,parents=True)
    require(not (BASE/'selection.json').exists(),'Use an empty destination for selection')
    require(sha256(PUB)==RELEASE,'Different public file')
    write_json(BASE/'plan.json',PLAN)
    base,blocked=prior(folder)
    print('Prior raw and proposed inputs',len(base),'exclusion keys',len(blocked))
    with PUB.open(encoding='utf-8-sig',newline='') as f:
        raw=[(r['review'].strip(),r['score'].strip().lower()) for r in csv.DictReader(f)]
    require(len(raw)==150000 and set(y for x,y in raw)==set(LABELS),'release inventory')
    freq=Counter(fingerprint(x) for x,y in raw)
    pool=defaultdict(list)
    flow=Counter()
    for x,y in raw:
        if not (25<=len(x)<=240) or re.search(r'[@#]|https?://|www\.|\d{6}',x) or not safe([dict(text=x)]):continue
        flow['eligible']+=1
        k=fingerprint(x)
        if freq[k]!=1:continue
        flow['unique_in_release']+=1
        target=propose(x)
        if k in blocked or fingerprint(target) in blocked:continue
        flow['after_exact_exclusions']+=1
        pool[y,int(',' in x)].append(dict(text=x,corrected=target,label=y,comma=int(',' in x),hit=int(x!=target),key=k))
    def take(values,n,tag):
        items=sorted(values,key=lambda r:r['key'])
        rng(KEY,tag).shuffle(items)
        return items[:n]
    first=list(product(LABELS,(0,1)))
    second=list(product(LABELS,(0,1),(0,1)))
    short=[r for key in first for r in take(pool[key],800,('main',key))]
    for r in short:r['part']='main'
    used={r['key'] for r in short}
    for a,b,c in second:
        eligible=[r for r in pool[a,b] if r['hit']==c and r['key'] not in used]
        for r in take(eligible,160,('challenge',a,b,c)):
            r['part']='challenge'
            short.append(r)
    # Place the full screen-blind shortlist first. Component representatives
    # follow this random order. Exclude all components touching prior groups.
    flow['shortlisted']=len(short)
    print('Checking connected components',len(short),flush=True)
    keep=independent(short,base)
    flow['after_component_filter']=len(keep)
    cells=defaultdict(list)
    for r in keep:
        key=(r['label'],r['comma'])
        if r['part']=='challenge':key+=(r['hit'],)
        cells[key].append(r)
    q=min([60]+[len(cells[key]) for key in second])
    require(q>0 and min(len(cells[key]) for key in first)>=400,'Panel too small')
    selected=[r for key in first+second for r in cells[key][:(400 if len(key)==2 else q)]]
    require(len({r['key'] for r in selected})==len(selected)==2400+12*q,'Repeated panel member')
    rng(KEY,'final').shuffle(selected)
    write_rows(BASE/'panel.jsonl',selected)
    manifest=dict(plan_sha256=sha256(BASE/'plan.json'),script_sha256=sha256(Path(__file__)),
                  panel_sha256=sha256(BASE/'panel.jsonl'),flow=dict(flow),
                  challenge_quota=q,counts={str(k):len(cells[k]) for k in first+second},
                  main_hits=sum(r['hit'] for r in selected if r['part']=='main'),
                  total=len(selected),prior_texts=len(base),prior_keys=len(blocked))
    write_json(BASE/'selection.json',manifest)
    print(manifest)

def panel():
    j=json.loads((BASE/'selection.json').read_text('utf8'))
    require(j['panel_sha256']==sha256(BASE/'panel.jsonl') and j['plan_sha256']==sha256(BASE/'plan.json')
            and PLAN==json.loads((BASE/'plan.json').read_text('utf8')),'Frozen selection changed')
    return read_rows(BASE/'panel.jsonl')

if __name__=='__main__':select(Path(sys.argv[1]))
