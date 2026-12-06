import csv, re, sys, unicodedata, collections, itertools

ABBR = {'inds':'industries','ind':'industries','elec':'electronics','engg':'engineering','eng':'engineering',
 'bros':'brothers','intl':'international','natl':'national','os':'overseas','mfg':'manufacturing','grp':'group',
 'hldgs':'holdings','hlds':'holdings','chem':'chemicals','tech':'technologies','logis':'logistics','svcs':'services',
 'exp':'exports','exps':'exports','glob':'global','assoc':'associates','co':'company','corp':'corporation','&':'and'}
LEGAL = {'ltd','limited','pvt','private','plc','sa','gmbh','llc','inc','incorporated','nv','bv','sarl','kk','pte','co',
 'company','corp','corporation','fze','ag','sas','spa','srl','kabushiki','kaisha','lda','ltda','oy','ab','as','sl','jsc','llp','lp','de','cv','sdn','bhd','the','and'}

def strip_acc(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s) if not unicodedata.combining(c))

def norm_tokens(name):
    s = strip_acc(name).lower().replace('&',' and ').replace('o/s',' overseas ')
    s = re.sub(r"[^a-z0-9 ]+"," ",s)
    return s.split()

def core(name):
    t=[ABBR.get(w,w) for w in norm_tokens(name)]
    return [w for w in t if w not in LEGAL]

def load(p):
    with open(p,newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))

LEGAL_COMPACT = ['limited','ltd','pvt','private','plc','sa','gmbh','llc','inc','incorporated','nv','bv','sarl','kk','pte','co','company',
 'corp','corporation','fze','ag','aktiengesellschaft','kabushiki','kaisha','ltda','sas','spa','srl','sdn','bhd','lda','oy','ab','and']
ABBR2 = {'inds':'industries','elec':'electronics','engg':'engineering','bros':'brothers','intl':'international','natl':'national',
 'os':'overseas','mfg':'manufacturing','grp':'group','hldgs':'holdings','chem':'chemicals','tech':'technologies','pharma':'pharmaceuticals',
 'logis':'logistics','svcs':'services','exp':'exports','glob':'global','assoc':'associates','sys':'systems','agro':'agro','bearing':'bearings',
 'infra':'infrastructure','const':'construction','dev':'development','ent':'enterprises','fin':'finance','intnl':'international'}
LEG_SET=set(LEGAL_COMPACT)|{'the'}

def tokens(name):
    s = strip_acc(name or '').lower().replace('&',' and ').replace('o/s',' overseas ')
    s = re.sub(r"(?<=\b[a-z])\.(?=[a-z]\b)","",s)       # g.m.b.h -> gmbh (iteratively)
    for _ in range(3): s = re.sub(r"\b([a-z])\.\s?([a-z])\b",r"\1\2",s)
    s = re.sub(r"[^a-z0-9 ]+"," ",s)
    s = re.sub(r"\b([a-z]) ([a-z])\b",r"\1\2",s)         # k k -> kk
    t = [ABBR2.get(w,w) for w in s.split()]
    return t

def core_tokens(name):
    t=tokens(name)
    # glue-detect: strip legal tokens anywhere
    out=[w for w in t if w not in LEG_SET]
    return out

def compact(name): return ''.join(core_tokens(name))

def tri(s):
    s='^'+s+'$'
    return {s[i:i+3] for i in range(len(s)-2)}

MON={m:i+1 for i,m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
def parse_date(s):
    """return (year, set of (month,day) interpretations) or None"""
    s=(s or '').strip()
    if not s or s=='-': return None
    m=re.fullmatch(r"(\d{4})",s)
    if m: return (int(m.group(1)),frozenset())
    m=re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})",s)
    if m: return (int(m.group(1)),frozenset([(int(m.group(2)),int(m.group(3)))]))
    m=re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})",s)
    if m:
        x,y,yr=int(m.group(1)),int(m.group(2)),int(m.group(3))
        opts=set()
        if 1<=y<=12 and 1<=x<=31: opts.add((y,x))   # dd/mm
        if 1<=x<=12 and 1<=y<=31: opts.add((x,y))   # mm/dd
        return (yr,frozenset(opts))
    m=re.fullmatch(r"(\d{1,2}) ([A-Za-z]{3})[a-z]* (\d{4})",s)
    if m: return (int(m.group(3)),frozenset([(MON.get(m.group(2).lower(),0),int(m.group(1)))]))
    m=re.search(r"(\d{4})",s)
    return (int(m.group(1)),frozenset()) if m else None

def date_feat(a,b):
    if a is None or b is None: return 0.0
    if a[0]!=b[0]: return -1.0
    if a[1] and b[1]: return 1.0 if (a[1]&b[1]) else -1.0
    return 0.4

def city_norm(c): return re.sub(r"[^a-z]","",strip_acc(c or '').lower())
def city_feat(a,b):
    a,b=city_norm(a),city_norm(b)
    if not a or not b: return 0.0
    if a==b: return 1.0
    s,l=(a,b) if len(a)<=len(b) else (b,a)
    if len(s)>=3 and l.startswith(s): return 0.9
    if len(s)>=3 and s[0]==l[0] and set(s)<=set(l) : return 0.5  # DUB/Dubai like
    return -1.0

def ref_digits(r):
    d=re.sub(r"\D","",r or '')
    return d if len(d)>=6 else ''

def addr_key(a):
    m=re.match(r"\s*(\d+)\s+([A-Za-z]+)",a or '')
    return (m.group(1),m.group(2).lower()[:3]) if m else None

def prep(rows):
    out=[]
    for r in rows:
        ct=core_tokens(r['name']); c=''.join(ct)
        out.append(dict(id=r['record_id'],name=r['name'],jur=(r['jurisdiction'] or '').strip().upper(),city=r['city'],
            ct=ct,c=c,tri=tri(c),date=parse_date(r['incorporated']),ref=ref_digits(r['registry_ref']),addr=addr_key(r['address_line']),
            dfull=bool(parse_date(r['incorporated']) and parse_date(r['incorporated'])[1])))
    return out

def tok_keys(p):
    ks=set(); tp=[t[:5] for t in p['ct'] if len(t)>=3][:5]
    for t in tp: ks.add('p'+t)
    for t in p['ct']:
        if len(t)>=5: ks.add('s'+t[-5:]); ks.add('m'+t[:2]+t[-3:])
    for i in range(len(tp)):
        for j in range(i+1,len(tp)): ks.add('q'+tp[i]+'|'+tp[j])
    if p['c']: ks.add('c'+p['c'][:7]); ks.add('e'+p['c'][-7:])
    return ks

CAP={'q':400,'c':400,'e':400,'p':150,'s':150,'m':150}
def candidates(PA,PB):
    idx=collections.defaultdict(list)
    for j,p in enumerate(PB):
        for k in tok_keys(p): idx[k].append(j)
    ref=collections.defaultdict(list); dk=collections.defaultdict(list)
    for j,p in enumerate(PB):
        if p['ref']: ref[p['ref']].append(j)
        if p['dfull'] and p['city']:
            for md in p['date'][1]: dk[(p['jur'],city_norm(p['city'])[:3],p['date'][0],md)].append(j)
    cand=[]
    for i,p in enumerate(PA):
        s=set()
        for k in tok_keys(p):
            l=idx.get(k)
            if l and len(l)<=CAP[k[0]]: s.update(l)
        if p['ref']: s.update(ref.get(p['ref'],()))
        if p['dfull'] and p['city']:
            for md in p['date'][1]: s.update(dk.get((p['jur'],city_norm(p['city'])[:3],p['date'][0],md),()))
        cand.append(s)
    return cand

def feats(a,b):
    if a['jur'] and b['jur'] and a['jur']!=b['jur']: return None
    ta,tb=a['tri'],b['tri']
    if not ta or not tb: ns=0.0;pref=0
    else:
        inter=len(ta&tb); ns=inter/len(ta|tb)
        pref=0
        s,l=(a['c'],b['c']) if len(a['c'])<=len(b['c']) else (b['c'],a['c'])
        if len(s)>=5 and l.startswith(s[:max(5,len(s)-1)]) and s!=l: pref=1
    eq=1 if a['c']==b['c'] and a['c'] else 0
    jur=1 if (a['jur'] and a['jur']==b['jur']) else 0
    cf=city_feat(a['city'],b['city'])
    d=date_feat(a['date'],b['date'])
    rf=1 if (a['ref'] and a['ref']==b['ref']) else (-1 if a['ref'] and b['ref'] else 0)
    af=0
    if a['addr'] and b['addr']: af=1 if a['addr']==b['addr'] else -1
    return [ns,eq,pref,jur,cf,d,rf,af]
