#!/usr/bin/env python3
"""Fabrique fiches.json à partir des exports de la base (un document JSON par ligne).
Usage : publier.py --fiches F [F...] --articles A [A...] --sortie fiches.json
Ne publie que les fiches au statut « valide ». Codes : 0 fait, 3 rien de changé, 2 refus."""
import argparse,datetime,json,os,re,sys
p=argparse.ArgumentParser();p.add_argument('--fiches',nargs='+',required=True);p.add_argument('--articles',nargs='+',required=True);p.add_argument('--sortie',required=True)
a=p.parse_args()
def refus(m):print('REFUS :',m);sys.exit(2)
def lire(fs):
    r={}
    for f in fs:
        for l in open(f,encoding='utf-8'):
            if not l.strip().startswith('{'):continue
            try:d=json.loads(l)
            except ValueError:refus('ligne illisible dans '+os.path.basename(f))
            if 'id' in d and 'data' in d:r[d['id']]=d['data']
    return r
F,A=lire(a.fiches),lire(a.articles)
if not F:refus('aucune fiche lue, export vide ou illisible')
norm=lambda s:re.sub(r'\s+',' ',str(s or '')).strip().lower()
arts=[x for x in A.values() if x.get('statut') in('valide','reporte')]
out=[]
for i,x in sorted(F.items()):
    if x.get('statut')!='valide':continue
    out.append(dict(id=i,nom=x['nom'],groupe=x.get('groupe') or 'Thèmes',synonymes=x.get('synonymes') or [],date_validation=x.get('date_validation') or '',cles=x.get('cles') or [],
        sections=[dict(t=s['t'],l=s['l']) for s in x.get('sections') or []],sources=[dict(t=s['t'],u=s.get('u') or '') for s in x.get('sources') or []],
        **({'urgence':dict(t=x['urgence']['t'],u=x['urgence']['u'])} if (x.get('urgence') or {}).get('u') else {}),
        ajouts=[dict(rubrique=y.get('rubrique') or '',date=y.get('date_valide') or y.get('numero') or '',texte=y.get('ajout') or '',conflit=y.get('conflit') or '') for _,y in sorted(A.items()) if y in arts and norm(y.get('fiche'))==norm(x['nom'])]))
# garde-fou : rien de personnel dans un dépôt public
M=[('adresse e-mail',r'[\w.+-]+@[\w-]+\.\w+'),('téléphone',r'(?<![\d.])0[1-9](?:[ .]?\d\d){4}(?!\d)|\+\d{2,3}[ .]?\d(?:[ .]?\d\d){4}'),('poste interne',r'\b(?:poste|bip|DECT|tél\w*)\b[^\w\n]{0,4}(?:interne)?[^\w\n]{0,4}\d'),('numéro de sécurité sociale ou IPP',r'\b[12]\d{12}(?:\d\d)?\b|\bIPP\b'),('date de naissance',r'\b(?:né|née) le\b|\bDDN\b')]
pb=[]
for f in out:
    t='\n'.join([f['nom'],*f['cles'],*[l for s in f['sections'] for l in s['l']],*[y['texte']+' '+y['conflit'] for y in f['ajouts']]])
    for n,r in M:
        m=re.search(r,t,re.I)
        if m:pb.append(f"{f['id']} : {n} (« {m.group(0)} »)")
if pb:refus('contenu à vérifier avant publication\n  '+'\n  '.join(pb))
old={}
if os.path.exists(a.sortie):old=json.load(open(a.sortie,encoding='utf-8'))
if old.get('fiches')==out:print(len(out),'fiches validées, rien de changé');sys.exit(3)
av={f['id'] for f in old.get('fiches',[])};ap={f['id'] for f in out}
json.dump(dict(maj=(datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(hours=3)).date().isoformat(),fiches=out),open(a.sortie,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(out),'fiches validées. Ajoutées :',sorted(ap-av) or 'aucune','| Retirées :',sorted(av-ap) or 'aucune')
