#!/usr/bin/env python3
"""Publie les articles préparés (brouillons/*.json) dans index.html.
Usage : python3 publier.py index.html AAAA-MM-JJ
 - applique le correctif de code « la bulle de couleur change la photo » (une seule fois)
 - insère les articles au début de items, dans l'ordre du fichier, avec added = jour de publication
"""
import sys,re,json,glob,os
path,day=sys.argv[1],sys.argv[2]
s=open(path,encoding='utf-8').read()

def rep(old,new):
    global s
    assert s.count(old)==1,('introuvable ou en double',old[:60],s.count(old))
    s=s.replace(old,new)

if 'function pickSw(' not in s:
    rep("function swC(it){var c=colList(it);return c.length?'<p class=\"pc-sw\">'+c.map(function(x){return '<span class=\"sw-d'+(x.out?' out':'')+'\" style=\"--c:'+esc(x.c)+'\" title=\"'+esc(x.n)+(x.out?' (épuisée)':'')+'\"></span>'}).join('')+'</p>':''}",
"""function swC(it){var c=colList(it),ps=photos(it);return c.length?'<p class="pc-sw">'+c.map(function(x){var cl='sw-d'+(x.out?' out':''),st=' style="--c:'+esc(x.c)+'" title="'+esc(x.n)+(x.out?' (épuisée)':'')+'"';if(typeof x.img==='number'&&ps[x.img]&&!x.out)return '<button type="button" class="'+cl+'" data-act="swc" data-v="'+esc(it.id)+'|'+x.img+'"'+st+' aria-label="'+esc(x.n)+'" aria-pressed="false"></button>';return '<span class="'+cl+'"'+st+'></span>'}).join('')+'</p>':''}
function pickSw(t){var p=String(t.getAttribute('data-v')).split('|'),it=itemById(p[0]),i=+p[1];if(!it)return;var src=photos(it)[i];if(!src)return;var card=t.closest('.pc');if(!card)return;var m=card.querySelector('.pc-media'),im=m&&m.querySelector('img:not(.alt)');if(im){im.src=u(src);im.removeAttribute('srcset')}var al=m&&m.querySelector('img.alt');if(al)al.remove();[].forEach.call(card.querySelectorAll('.sw-d[data-act="swc"]'),function(b){b.setAttribute('aria-pressed',String(b===t))})}
function showPhoto(i){var g=document.getElementById('gal');if(!g)return;var k=g.children[i];if(!k)return;var b=REDUCE?'auto':'smooth';if(getComputedStyle(g).display==='grid'){k.scrollIntoView({behavior:b,block:'center'});return}g.scrollTo({left:i*g.clientWidth,behavior:b});var r=g.getBoundingClientRect();if(r.top<80||r.bottom>window.innerHeight)window.scrollTo({top:Math.max(0,window.pageYOffset+r.top-100),behavior:b})}""")
    rep("function pickColor(c){pdpColor=c;refreshPdp()}",
        "function pickColor(c){pdpColor=c;refreshPdp();var r=parse(),it=r.p==='product'?itemById(r.id):null;if(!it)return;var x=colList(it).filter(function(z){return z.n===c})[0];if(x&&typeof x.img==='number')showPhoto(x.img)}")
    rep("else if(act==='color')pickColor(v);","else if(act==='color')pickColor(v); else if(act==='swc')pickSw(t);")
    rep(".sw-d.out::after{background:#fff}",".sw-d.out::after{background:#fff}\n.pc-sw button.sw-d{padding:0;cursor:pointer;-webkit-appearance:none;appearance:none}\n.pc-sw button.sw-d::before{content:\"\";position:absolute;inset:-4px}\n.sw-d[aria-pressed=\"true\"]{outline:1.5px solid #111;outline-offset:2px}")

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
