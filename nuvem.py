import json,re,html,urllib.request as u
from datetime import datetime,timedelta,timezone
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36","Accept-Language":"pt-BR"}
def g(x):
    try: return u.urlopen(u.Request(x,headers=H),timeout=25).read().decode("utf-8","ignore")
    except Exception as e: print("FALHA",x,e); return ""
CAT=["notebook","macbook","chromebook","monitor","smartphone","celular","iphone","galaxy s","galaxy a","galaxy z","motorola edge","moto g","xiaomi","redmi","poco"]
EXC=["para ","capa","película","pelicula","case","suporte","cabo","carregador","bateria","teclado","mochila","base ","adaptador","fonte ","dock","braço","watch","buds","fone","tablet","tela "]
LOJ=["amazon","mercado livre","mercadolivre","magazine luiza","magalu","kabum","shopee","americanas","casas bahia","ponto","extra","carrefour","fast shop","samsung","apple","dell","lenovo","acer","asus","lg","motorola","xiaomi","girafa","pichau","terabyte","tiktok","aliexpress","submarino","shoptime"]
TETO={"iphone 1":1500,"macbook":2500,"galaxy s2":1200,"galaxy z":1500,"notebook":900,"monitor":100,"smartphone":200,"celular":200}
BUG=["bug","erro de pre","preço errado","preco errado","glitch"]
def pr(t):
    m=re.search(r"R\$\s*([\d.]+(?:,\d{1,2})?)",t or "");return float(m.group(1).replace(".","").replace(",",".")) if m else None
def avalia(tit,loja,p,de):
    tl=tit.lower()
    if any(x in tl for x in EXC) or not any(0<=tl.find(c)<=30 for c in CAT): return None
    if not any(l in loja.lower() for l in LOJ): return None
    if any(b in tl for b in BUG): return "bug"
    for k,t in TETO.items():
        if 0<=tl.find(k)<=30 and p and 0<p<=t: return f"-{(1-p/t)*100:.0f}% vs teto R${t}"
    if p and de and de>=800 and p<=de*0.30: return f"-{(1-p/de)*100:.0f}% vs de R${de:.0f}"
corte=datetime.now(timezone.utc)-timedelta(minutes=75);out=[]
s=g("https://www.promobit.com.br/promocoes/recentes/")
m=re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',s,re.S)
def w(o):
    if isinstance(o,dict):
        if "offerTitle" in o and "offerId" in o:
            try: t=datetime.fromisoformat(o["offerPublished"])
            except Exception: t=None
            if t and t<corte: return
            r=avalia(o["offerTitle"],o.get("storeName") or "",o.get("offerPrice"),o.get("offerOldPrice"))
            if r: out.append((r,o["offerTitle"],o.get("offerPrice"),o.get("storeName"),f"https://www.promobit.com.br/oferta/{o.get('offerSlug')}/"))
            return
        for v in o.values(): w(v)
    elif isinstance(o,list):
        for v in o: w(v)
if m: w(json.loads(m.group(1)))
s=g("https://t.me/s/pelandobr")
for b in s.split('<div class="tgme_widget_message_wrap')[1:]:
    tm=re.search(r'datetime="([^"]+)"',b);tx=re.search(r'tgme_widget_message_text[^>]*>(.*?)</div>',b,re.S)
    if not tx or (tm and datetime.fromisoformat(tm.group(1))<corte): continue
    t=re.sub("<[^>]+>","",html.unescape(re.sub(r"<br\s*/?>","\n",tx.group(1)))).strip()
    lj=re.search(r"📍\s*([^\n]+)",t);lk=re.search(r'href="(https?://(?!t\.me)[^"]+)"',tx.group(1))
    r=avalia(t.split("\n")[0],lj.group(1) if lj else "",pr(t),None)
    if r: out.append((r,t.split("\n")[0],pr(t),lj.group(1) if lj else "",lk.group(1) if lk else ""))
s=g("https://www.hardmob.com.br/forums/407-Promocoes")
for href,tid,tit in re.findall(r'<a class="title" href="([^"]*?)" id="thread_title_(\d+)">(.*?)</a>',s):
    tit=html.unescape(re.sub("<[^>]+>","",tit)).strip();r=avalia(tit,tit.split(" - ")[0],pr(tit),None)
    if r: out.append((r,tit,pr(tit),tit.split(" - ")[0],"https://www.hardmob.com.br/"+href.split("?")[0]))
for c in ["computadores/notebooks","computadores/monitores","celular-smartphone"]:
    s=g(f"https://www.kabum.com.br/{c}?page_size=100")
    for o in re.findall(r'\\?"code\\?":(\d+),.*?\\?"name\\?":\\?"(.*?)\\?",.*?\\?"oldPrice\\?":([\d.]+),.*?\\?"priceWithDiscount\\?":([\d.]+)',s):
        r=avalia(o[1],"kabum",float(o[3]),float(o[2]))
        if r: out.append((r,o[1],float(o[3]),"KaBuM",f"https://www.kabum.com.br/produto/{o[0]}"))
seen=set()
for r in out:
    if r[4] in seen: continue
    seen.add(r[4]);print("ACHADO|",r[0],"|",r[1][:120],"| R$",r[2],"|",r[3],"|",r[4])
if not seen: print("NADA")
