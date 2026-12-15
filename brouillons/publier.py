#!/usr/bin/env python3
"""Publie les articles préparés (brouillons/*.json) dans index.html.
Usage : python3 publier.py index.html AAAA-MM-JJ
 - insère les articles au début de items, dans l'ordre du fichier, avec added = jour de publication
"""
import sys,re,json,glob,os
path,day=sys.argv[1],sys.argv[2]
s=open(path,encoding='utf-8').read()

def rep(old,new):
    global s
    assert s.count(old)==1,('introuvable ou en double',old[:60],s.count(old))
    s=s.replace(old,new)

# le correctif de code (bulles de couleur) est déjà en ligne ; au besoin : python3 code_patch.py index.html

m=re.search(r'(<script type="application/json" id="mw-data">)(.*?)(</script>)',s,re.S)
raw=m.group(2); d=json.loads(raw)
kw=dict(ensure_ascii=False,separators=(',',':'))
assert json.dumps(d,**kw)==raw,'JSON non identique'
new=[]
here=os.path.dirname(os.path.abspath(__file__))
for f in sorted(glob.glob(os.path.join(here,'*.json'))):
    for it in json.load(open(f,encoding='utf-8'))['items']:
        if any(x['id']==it['id'] for x in d['items']): continue
        it=dict(it); it['added']=day; new.append(it)
d['items']=new+d['items']
s=s[:m.start(2)]+json.dumps(d,**kw)+s[m.end(2):]
open(path,'w',encoding='utf-8').write(s)
print('articles ajoutés :',[(i['name'],i['price']) for i in new])
