"""The inputs for splitting people who share a name (docs/agents/people-split-guide.md): one file a Nave heading.

    python -X utf8 scripts/people/split-inputs.py OUT_DIR

Scope: a person article whose Nave heading has 12 or more verses and whose Easton or Smith entry numbers two or more
people, or a person article with 6 or more verses that has other articles of the same first name (john-the-baptist).
Groups (Levites, scribes, Hittites) and Jesus Christ are left out. Each file holds the article's intro, the other
same-name articles, both dictionary entries, and every Nave reference with its BSB text (at most four verses).
"""
import json,os,re,ast,sys,collections,html as H
sys.path.insert(0, os.path.dirname(__file__))
A='data/biblepedia/articles'
nave={x['slug']:x['verses'] for x in json.load(open('data/topical/nave.json',encoding='utf8'))}
books=[b['name'] for b in json.load(open('data/bible/books.json',encoding='utf8'))]
R=re.compile(r'^(.+?) (\d+)(?::(\d+))?(?:-(\d+)(?::(\d+))?)?$')
def pr(ref):
    m=R.match(ref.strip())
    if not m: return None
    b,c,v,x,y=m.groups(); c=int(c)
    if b=='Psalm': b='Psalms'
    if v is None: return (b,c,1,c+(int(x)-c if x else 0),999)
    v=int(v)
    if x is None: return (b,c,v,c,v)
    if y is None: return (b,c,v,c,int(x))
    return (b,c,v,int(x),int(y))
def clean_label(h):
    t=H.unescape(re.sub(r'<[^>]+>','',h)).strip()
    t=re.sub(r'\s*\([^()]*\)','',t)            # drop "(Gen. 30:24)" and the like
    t=re.split(r'(?<=[a-z][.;])\s', t)[0]
    return t[:160]
def senses(id_):
    best=[]
    for src in ('dictionary','smith'):
        p=f'data/{src}/{id_}.json'
        if not os.path.exists(p): continue
        h=json.load(open(p,encoding='utf8')).get('html','')
        parts=re.split(r'\((\d+)\.?\)\s*', h); out=[]; want=1; buf=None; i=1
        while i < len(parts)-1:
            n=int(parts[i]); body=parts[i+1]
            if n==want:
                if buf: out.append(buf)
                buf={'n':n,'html':body}; want+=1
            elif buf: buf['html']+='('+parts[i]+'.) '+body
            i+=2
        if buf: out.append(buf)
        for s in out:
            s['refs']=re.findall(r'data-ref="([^"]+)"', s['html']); s['label']=clean_label(s['html']); s['src']=src; del s['html']
        if len(out)>len(best): best=out
    return best
OUT=sys.argv[1]; os.makedirs(OUT, exist_ok=True)
A='data/biblepedia/articles'
arts={}
for f in os.listdir(A):
    d=json.load(open(os.path.join(A,f),encoding='utf8'))
    if d.get('category')=='people': arts[d['id']]=d
bsb={}
def text(ref, cap=4):
    q=pr(ref)
    if not q: return None
    b=q[0]; bid=re.sub(r'[^a-z0-9]','',b.lower())
    if bid not in bsb:
        p=f'data/bible/BSB/{bid}.json'; bsb[bid]=json.load(open(p,encoding='utf8'))['chapters'] if os.path.exists(p) else {}
    ch=bsb[bid]; out=[]
    c,v,c2,v2=q[1],q[2],q[3],q[4]
    while (c,v)<=(c2,v2) and len(out)<cap:
        t=ch.get(str(c),{}).get(str(v))
        if t is None:
            if str(c) in ch and v<200: v+=1; 
            else: c+=1; v=1
            if c>c2+1: break
            continue
        out.append(f'{c}:{v} '+re.sub(r'<[^>]+>','',t)); v+=1
    return ' '.join(out)+(' …' if len(out)>=cap else '')
def plain(h, n=400):
    t=H.unescape(re.sub(r'<[^>]+>','',h or '')).strip(); return t[:n]
def ns_of(d):
    ns=d.get('nave_slugs') or []
    return ast.literal_eval(ns) if isinstance(ns,str) else ns
SKIP={'jesus-christ','hittites','levites','scribes'}
scope=[]
for id_,d in sorted(arts.items()):
    vs=[r for s in ns_of(d) for r in nave.get(s,[])]
    if not vs: continue
    base=id_.split('-')[0]
    sib=[k for k in arts if k!=id_ and (k.startswith(base+'-') or k==base)]
    if id_ in SKIP: continue
    if (len(senses(id_))>=2 and len(vs)>=12) or (sib and len(vs)>=6): scope.append((id_,sib,vs))
for id_,sib,vs in scope:
    d=arts[id_]
    dic={}
    for src in ('dictionary','smith'):
        p=f'data/{src}/{id_}.json'
        if os.path.exists(p): dic[src]=plain(json.load(open(p,encoding='utf8')).get('html',''), 6000)
    pk={'id':id_,'term':d['term'],'article_intro':plain(d.get('intro',''),500),
        'other_articles':[{'id':k,'term':arts[k]['term'],'intro':plain(arts[k].get('intro',''),300)} for k in sib],
        'dictionaries':dic,
        'nave_heading':ns_of(d),
        'verses':[{'ref':r,'text':text(r)} for r in vs]}
    json.dump(pk,open(os.path.join(OUT,id_+'.json'),'w',encoding='utf8'),ensure_ascii=False,indent=1)
print(len(scope),'names;', sum(len(v) for _,_,v in scope),'verses')
print(' '.join(i for i,_,_ in scope))
