"""Regenerate numeric rows for the revised article from aggregate results."""
from pathlib import Path
import csv, json
def render(original,analysis,output):
    def table(name):
        p=next(t/(name+'.csv') for t in (analysis,original,analysis.parent.parent/'replicated',analysis.parent.parent)
               if (t/(name+'.csv')).exists())
        with p.open(encoding='utf-8-sig',newline='') as f:
            return list(csv.DictReader(f))
    def r(t,model='berturk',**kw):
        hit,=[row for row in table(t) if row["model"]==model and all(row[k]==v for k,v in kw.items())]
        return hit
    def score(a,k,prec=2):
        return f'{100*float(a[k]):.{prec}f}'
    def delta(a,k='delta',prec=2):
        return f"\u0024{100*float(a[k]):+.{prec}f}\u0024"
    def ci(a,prefix='',prec=2):
        return f"\u0024[{100*float(a[prefix+'low']):+.{prec}f}, {100*float(a[prefix+'high']):+.{prec}f}]\u0024"
    def save(name,rows):
        txt='\n'.join(' & '.join(row)+r' \\' if isinstance(row,list) else row for row in rows)
        (output/('rows-'+name+'.tex')).write_text(txt+'\n',encoding='utf8')
    models={"berturk":"BERTurk","electra":"ELECTRA","turkishbertweet":"TurkishBERTweet","char-svm":"Character SVM"}
    def audit(name):
        for root in (analysis, original, analysis.parent.parent):
            path=root/(name+'.json')
            if path.is_file():
                return json.loads(path.read_text(encoding='utf8'))
        raise FileNotFoundError(name+'.json')
    counts=audit('insertions')
    pre,post=(counts[k] for k in ('development_before','development_after'))
    N,M=sum(pre.values()),sum(post.values())
    rows=[]
    for key,name in [('ascii','ASCII folding'),('delete','Deletion'),('insert','Insertion'),('repeat','Repetition')]:
        a,b=pre[key],post[key]
        assert a>=b>=0 and a>0
        rows.append([name,str(a),f'{100*a/N:.1f}',str(b),f'{100*b/a:.1f}',
                     f'{100*b/M:.1f}',f'{100*(b+1)/(M+len(post)):.1f}'])
    rows.extend([r'\midrule',['Total',str(N),'100.0',str(M),f'{100*M/N:.1f}','100.0','100.0']])
    save('filter',rows)
    ext=[]; grid=[]; joint=[]; repair=[]
    for model,label in models.items():
        e=r('confirm',model,split='external',contrast='C-B')
        x=[r("external_scores",model,arm=a) for a in "ABC"]
        ext.append([label,*[score(a,k) for k in ('raw','proposal') for a in x],delta(e),ci(e)])
        a=r("exposure",model,kind="grid",subset="all")
        grid.append([label,*[score(a,k) for k in ("A0","A","B0","B")],delta(a,prec=3),
                     delta(a,"net_delta",3),ci(a,"net_",3)])
        acc={k:r('joint',model,arm=k) for k in ('A','B','C','D','guard')}
        for pair in ('C-B','D-A','guard-D'):
            a,b=pair.split('-')
            diff=float(acc[a]['all_correct'])-float(acc[b]['all_correct'])
            assert abs(diff-float(r("joint_pairs",model,contrast=pair)['delta']))<1e-12
        cb=r("joint_pairs",model,contrast="C-B")
        joint.append([label,*[score(v,'all_correct') for v in acc.values()],delta(cb),ci(cb)])
        effects=[]
        for pair in ('D-A','guard-D'):
            effects.append(r("joint_pairs",model,contrast=pair))
        for pair in ('D-A','guard-D'):
            effects.append(r("confirm",model,split="external",contrast=pair))
        repair.append([label,*[delta(a)+r'\,'+ci(a) for a in effects]])
    save("external",ext)
    save("grid",grid)
    save("joint",joint)
    save("repair",repair)
    changes=[]
    for k,desc in [('ascii','Folding'),('delete','Deletion'),('insert','Insertion'),('repeat','Repetition'),('grid','All types')]:
        a=r("exposure",kind=k,subset="all")
        b=r("exposure",kind=k,subset="changed")
        if k=="grid": changes.append(r'\midrule')
        changes.append([desc,f"{int(b['condition_rows']):,}",delta(a),delta(b),ci(b),delta(a,"net_delta"),delta(b,"net_delta")])
    save('exposure',changes)
    cases=[]
    for scope in ('original','variants'):
        if cases: cases.append(r'\midrule')
        for j,(pair,name) in enumerate([('D-A',r'A $\rightarrow$ D'),('guard-A',r'A $\rightarrow$ Guard'),('guard-D',r'D $\rightarrow$ Guard')]):
            a=r("decisions",contrast=pair,scope=scope)
            same=int(a['same_correct'])+int(a['same_incorrect'])
            cases.append([scope.capitalize() if j==0 else '',name,f"{same:,}",a["harmed"],a["helped"],a["changed_incorrect"],delta(a),ci(a)])
    save('decisions',cases)
    human=[]
    for label,role,ref,metric in [('Main','main','source','macro_f1'),('Main','main','consensus','macro_f1'),
                                   ('Diagnostic','diagnostic','source','accuracy'),('Diagnostic','diagnostic','consensus','accuracy')]:
        a=r('reviewed',role=role,reference=ref,metric=metric,contrast='C-B')
        human.append([label,ref.title(),a['n'],'/'.join(a[v] for v in ('negative','neutral','positive')),
                      *[score(a,k) for k in ('A','B','C','D','guard')]])
    save('review',human)
    rows=[]
    for k in ('negative','neutral','positive'):
        rec=[int(next(v for v in table("label_transitions") if v['role']=='main' and v['source']==k and v['human']==h)['n']) for h in ('negative','neutral','positive')]
        rows.append([k.title(),*map(str,rec),str(sum(rec))])
    save('labels',rows)
    rows=[]
    for k in ('ascii','delete','insert','repeat'):
        values=[next(v for v in table('restoration') if v['arm']==a and v['kind']==k) for a in ('D','guard')]
        rows.append([{'ascii':'Folding','delete':'Deletion','insert':'Insertion','repeat':'Repetition'}[k],
            *[v for t in values for v in (t['recovered']+'/'+t['attempts'],score(t,'precision',1),score(t,'recovery',1))]])
    save('recovery',rows)
    rows=[]
    for m,label in models.items():
        a=r('confirm',m,split='external',contrast='C-B')
        b=r('stratified',m,contrast='C-B')
        rows.append([label,*[delta(a,k) for k in ['seed_42','seed_43','seed_44','delta']],ci(a),ci(b)])
    save('seeds',rows)
    stages=audit('lineage')['stages']
    rows=[]
    for key,title in [
        ('public','Public TRSAv1'),('local','Local predecessor'),('fixed','Local fixed file'),
        ('eligible','Length and initial restrictions'),('screen','Fixed spelling mappings'),
        ('unblocked','No reserved exact overlap'),('unique_nonconflicting','Unique nonconflicting keys'),
        ('contact_screen','Additional contact checks'),('families','Components after similarity checks'),
        ('main','Main sample'),('random_audit','Random subset of main sample'),
        ('diagnostic','Separate diagnostic pairs')]:
        if key in ('fixed','main','diagnostic'): rows.append(r'\midrule')
        rows.append([title,*[f'{stages[key][col]:,}' for col in ['rows','negative','neutral','positive']]])
    save('flow',rows)
    rows=[]
    for m,name in models.items():
        a=r("performance",m,split="test",arm="A")
        rows.append([name,score(a,'base'),score(a,'score'),score(a,'loss_delta',3),ci(a,'loss_',3)])
    save('loss',rows)
    def one(name,**selector):
        row,=[v for v in table(name) if all(v[k]==x for k,x in selector.items())]
        return row
    rows=[]
    for ref,name in [('source93','Source (93)'),('consensus93','Consensus (93)'),
                     ('source113','Source (113)'),('reader1','Reader 1 (113)'),('reader2','Reader 2 (113)')]:
        if ref=='source113': rows.append(r'\midrule')
        for arm in 'BC':
            a=one('reader_classes',reference=ref,arm=arm)
            rows.append([name if arm=='B' else '',arm,a['neutral'],*[score(a,k) for k in
                        ('neg_f1','neu_f1','pos_f1','macro','accuracy')]])
    save('classes',rows)
    rows=[]
    for kind,name in [('ascii','Folding'),('delete','Deletion'),('insert','Insertion'),('repeat','Repetition')]:
        a=r('matched_operations',operation=kind,subset='all')
        b=r('matched_operations',operation=kind,subset='unrecognized')
        rows.append([name,score(a,'B'),score(a,'C'),delta(a),ci(a),f"{int(b['n']):,}",delta(b),ci(b)])
    save('operations',rows)
    # Project the same rounded estimates as the full supplementary table.
    save('operations-short', [
        [name, full + r'\,' + full_ci, restricted + r'\,' + restricted_ci, count]
        for name, _, _, full, full_ci, count, restricted, restricted_ci in rows
    ])
    rows=[];reps=[]
    for panel,name in [('main_all','All'),('main_no_comma','No comma'),('main_comma','Comma'),
                       ('challenge_all','All'),('challenge_miss','No match'),('challenge_hit','Match')]:
        if panel=='challenge_all':
            rows.append(r'\midrule')
            reps.append(r'\midrule')
        arms=[one('public_scores',panel=panel,arm=a) for a in ('A','B','C','D','guard')]
        cb=one('public_contrasts',panel=panel,contrast='C-B')
        rows.append([name,f"{int(cb['n']):,}",*[score(a,'macro') for a in arms],delta(cb),ci(cb)])
        estimates=[one('public_contrasts',panel=panel,contrast=k) for k in ('C-A','D-A','guard-D')]
        reps.append([name,arms[0]['D_changed'],arms[0]['guard_changed'],*[delta(a)+r'\,'+ci(a) for a in estimates]])
    save('public',rows)
    save('public-repair',reps)

if __name__=="__main__":
    here=Path(__file__).resolve().parent
    if (here/'contrasts.csv').exists():
        dest=here/"regenerated"
        dest.mkdir(exist_ok=True)
        render(here,here/'replicated',dest)
    else:
        src=Path("paper/revision/source")
        render(Path("results/phase5"),Path("results/revision/counts/replicated"),src)
        for name in ('seeds','recovery','flow','loss','classes','operations','public-repair'):
            (src/('rows-'+name+'.tex')).replace(src.parent/'appendix'/('rows-'+name+'.tex'))
