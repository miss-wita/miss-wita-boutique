#!/usr/bin/env python3
"""Correctif de code (idempotent) : bulles de couleur cliquables qui changent la photo,
couleur épuisée affichée « Rupture de stock » (photo grisée, bouton désactivé)."""
import sys
path=sys.argv[1]
s=open(path,encoding='utf-8').read()
def rep(old,new):
    global s
    assert s.count(old)==1,('introuvable ou en double',old[:70],s.count(old))
    s=s.replace(old,new)
if 'function pickSw(' in s:
    print('déjà appliqué'); sys.exit(0)

# 1. liste : bulles cliquables
rep("function swC(it){var c=colList(it);return c.length?'<p class=\"pc-sw\">'+c.map(function(x){return '<span class=\"sw-d'+(x.out?' out':'')+'\" style=\"--c:'+esc(x.c)+'\" title=\"'+esc(x.n)+(x.out?' (épuisée)':'')+'\"></span>'}).join('')+'</p>':''}",
"""function swC(it){var c=colList(it),ps=photos(it);return c.length?'<p class="pc-sw">'+c.map(function(x){var cl='sw-d'+(x.out?' out':''),st=' style="--c:'+esc(x.c)+'" title="'+esc(x.n)+(x.out?' (épuisée)':'')+'"';if(typeof x.img==='number'&&ps[x.img])return '<button type="button" class="'+cl+'" data-act="swc" data-v="'+esc(it.id)+'|'+x.img+'|'+(x.out?1:0)+'"'+st+' aria-label="'+esc(x.n)+(x.out?' (épuisée)':'')+'" aria-pressed="false"></button>';return '<span class="'+cl+'"'+st+'></span>'}).join('')+'</p>':''}
function pickSw(t){var p=String(t.getAttribute('data-v')).split('|'),it=itemById(p[0]),i=+p[1],out=p[2]==='1';if(!it)return;var src=photos(it)[i];if(!src)return;var card=t.closest('.pc');if(!card)return;var m=card.querySelector('.pc-media'),im=m&&m.querySelector('img:not(.alt)'),pr=card.querySelector('.pc-price');if(card.getAttribute('data-op')===null){var b0=m&&m.querySelector('.pc-badge');card.setAttribute('data-op',pr?pr.innerHTML:'');card.setAttribute('data-ob',b0?b0.outerHTML:'')}
if(im){im.src=u(src);im.removeAttribute('srcset')}var al=m&&m.querySelector('img.alt');if(al)al.remove();
var bd=m&&m.querySelector('.pc-badge');if(bd)bd.remove();
if(out){card.classList.add('is-sold');if(m)m.insertAdjacentHTML('beforeend','<span class="pc-badge sold">Rupture de stock</span>');if(pr)pr.innerHTML='<s>'+dh(it.price)+'</s><span class="sold-t">Rupture de stock</span>'}
else{card.classList.remove('is-sold');if(m)m.insertAdjacentHTML('beforeend',card.getAttribute('data-ob')||'');if(pr)pr.innerHTML=card.getAttribute('data-op')}
[].forEach.call(card.querySelectorAll('.sw-d[data-act="swc"]'),function(b){b.setAttribute('aria-pressed',String(b===t))})}
function outPhotos(it){var o={},c=colList(it).filter(function(x){return typeof x.img==='number'}),n=photos(it).length;c.forEach(function(x){if(!x.out)return;var e=n;c.forEach(function(y){if(y.img>x.img&&y.img<e)e=y.img});for(var k=x.img;k<e;k++)o[k]=1});return o}
function showPhoto(i){var g=document.getElementById('gal');if(!g)return;var k=g.children[i];if(!k)return;var b=REDUCE?'auto':'smooth';if(getComputedStyle(g).display==='grid'){k.scrollIntoView({behavior:b,block:'center'});return}g.scrollTo({left:i*g.clientWidth,behavior:b});var r=g.getBoundingClientRect();if(r.top<80||r.bottom>window.innerHeight)window.scrollTo({top:Math.max(0,window.pageYOffset+r.top-100),behavior:b})}""")

# 2. fiche : couleur choisie -> photo
rep("function pickColor(c){pdpColor=c;refreshPdp()}",
    "function pickColor(c){pdpColor=c;refreshPdp();var r=parse(),it=r.p==='product'?itemById(r.id):null;if(!it)return;var x=colList(it).filter(function(z){return z.n===c})[0];if(x&&typeof x.img==='number')showPhoto(x.img)}")

# 3. fiche : galerie, photos des couleurs épuisées grisées + étiquette
old_gal="ps.map(function(p,i){return '<button type=\"button\" class=\"gal-i\" data-act=\"lb\" data-v=\"'+i+'\" aria-label=\"Agrandir la photo '+(i+1)+'\">'+img(p,it.name+' — photo '+(i+1),{eager:!i})+'</button>'})"
new_gal="ps.map(function(p,i){var oc=!sold&&OC[i];return '<button type=\"button\" class=\"gal-i'+(oc?' sold-c':'')+'\" data-act=\"lb\" data-v=\"'+i+'\" aria-label=\"Agrandir la photo '+(i+1)+'\">'+img(p,it.name+' — photo '+(i+1),{eager:!i})+(oc?'<span class=\"gal-sold\">Rupture de stock</span>':'')+'</button>'})"
rep(old_gal,new_gal)
rep("var allc=sold?[]:colList(it),cl1=sold?[]:colOk(it);","var OC=outPhotos(it),allc=sold?[]:colList(it),cl1=sold?[]:colOk(it);")

# 4. fiche : boutons couleur épuisée cliquables (si photo associée)
rep("(c.out?' disabled':'')+'><i></i><span>'","(c.out&&typeof c.img!=='number'?' disabled':'')+'><i></i><span>'")

# 5. fiche : état « rupture » quand la couleur choisie est épuisée
rep("""var a=document.getElementById('pdp-atc');if(a&&avail(it)){a.disabled=!!need;a.textContent=atcLabel(it,need)}
var b=document.getElementById('stk-atc');if(b){b.disabled=!!need;b.textContent=need?'Choisir '+need:'Ajouter'}
var w=document.getElementById('pdp-wa');if(w)w.href=orderHref(it,pdpSize,pdpColor)}""",
"""var cx=colList(it).filter(function(z){return z.n===pdpColor})[0],oc=!!(cx&&cx.out&&avail(it));
var a=document.getElementById('pdp-atc');if(a&&avail(it)){a.disabled=!!need||oc;a.textContent=oc?'Rupture de stock':atcLabel(it,need)}
var b=document.getElementById('stk-atc');if(b){b.disabled=!!need||oc;b.textContent=oc?'Rupture de stock':need?'Choisir '+need:'Ajouter'}
var w=document.getElementById('pdp-wa');if(w){w.href=orderHref(it,pdpSize,pdpColor);w.style.display=oc?'none':''}
var pp=document.querySelector('.pdp-p');if(pp&&avail(it))pp.innerHTML=oc?'<s>'+dh(it.price)+'</s><span class="sold-t">Rupture de stock</span>':priceH(it)}""")

# 6. panier : jamais une couleur épuisée
rep("if((l.length>1&&!size)||(cl.length>1&&!co)){MW.push=true;location.hash=id;return}",
    "if(co&&colList(it).some(function(c){return c.n===co&&c.out}))return;\nif((l.length>1&&!size)||(cl.length>1&&!co)){MW.push=true;location.hash=id;return}")

# 7. clic sur une bulle
rep("else if(act==='color')pickColor(v);","else if(act==='color')pickColor(v); else if(act==='swc')pickSw(t);")

# 8. style
rep(".sw-d.out::after{background:#fff}",""".sw-d.out::after{background:#fff}
.pc-sw button.sw-d{padding:0;cursor:pointer;-webkit-appearance:none;appearance:none}
.pc-sw button.sw-d::before{content:"";position:absolute;inset:-4px}
.sw-d[aria-pressed="true"]{outline:1.5px solid #111;outline-offset:2px}
.cs.out:not([disabled]){cursor:pointer}
.gal-i.sold-c img{filter:grayscale(.75);opacity:.55}
.gal-sold{position:absolute;left:8px;top:8px;z-index:2;background:rgba(247,243,237,.94);color:var(--sold);font:500 9px/1 var(--sans);letter-spacing:.2em;text-transform:uppercase;padding:7px 8px 6px}""")
open(path,'w',encoding='utf-8').write(s)
print('correctif appliqué')
