"""Vector figures for the Turkish statistical report. No browser or network dependency."""
from html import escape
from pathlib import Path
from xml.etree import ElementTree
from phase4.report import NAMES
from phase5.study import MODELS, KINDS, indexed, require

IMAGES = Path("docs/phase5")
INK, MUTED, TEAL, RUST = "#142f43", "#465f6f", "#006b69", "#9a4126"
KINDS_TR = dict(ascii="ASCII",delete="Harf silme",insert="Harf ekleme",repeat="Harf tekrarı")


def fmt(v,d=2,signed=False):
    x = float(v)
    if abs(x)<.5*10**(-d):
        x = 0.
    return (f"{x:+.{d}f}" if signed else f"{x:.{d}f}").replace("-","−").replace(".",",")


def pt(v,d=2,signed=False):
    return fmt(100*float(v),d,signed)


class Figure:
    def __init__(self,w,h,title,subtitle):
        self.w, self.h = w,h
        self.xml = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
                    '<title id="title">'+escape(title)+'</title>', '<desc id="desc">'+escape(subtitle)+'</desc>',
                    '<g font-family="Arial, Liberation Sans, sans-serif" font-variant-numeric="tabular-nums">']
        self.rect(0,0,w,h,"#ffffff")
        self.text(30,42,title,26,INK,True)
        self.text(30,71,subtitle,16,MUTED)
        self.line(30,91,w-30,91,"#b6c7cf")

    def text(self,x,y,s,size=16,fill=INK,bold=False,anchor="start"):
        self.xml.append(f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" text-anchor="{anchor}" font-weight="{700 if bold else 400}">{escape(str(s))}</text>')

    def line(self,x,y,x2,y2,color=INK,width=1):
        self.xml.append(f'<line x1="{x}" x2="{x2}" y1="{y}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>')

    def rect(self,x,y,w,h,color):
        self.xml.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    def whisker(self,x,y,row,color,prefix="",square=False):
        a,b,c = (x(float(row[prefix+k])*100) for k in ("low","delta","high"))
        require(0<a<=b<=c<self.w,"Out-of-range interval")
        self.line(a,y,c,y,color,2.4)
        for end in (a,c):
            self.line(end,y-5,end,y+5,color,2)
        if square:
            self.rect(b-6,y-6,12,12,color)
        else:
            self.xml.append(f'<circle cx="{b}" cy="{y}" r="5" fill="{color}"/>')

    def end(self):
        s="\n".join(self.xml+["</g>","</svg>",""])
        ElementTree.fromstring(s)
        return s


def axes(fig, x, ticks, top, bottom):
    for v in ticks:
        fig.line(x(v),top,x(v),bottom,"#8da5ae" if not v else "#dbe4e7",1.7 if not v else 1)
        fig.text(x(v),bottom+20,fmt(v,0,v!=0),14,MUTED,False,"middle")


def effects(tables):
    f=Figure(1060,640,"Eğitimde yazım hatası eklemenin etkisi",
        "Macro-F1 farkı (puan)  ·  Çizgiler %95 grup bootstrap aralığını gösterir. Sağ taraf ilk yöntemin lehine.")
    rows=indexed(tables["contrasts"],"split","model","contrast")
    def x(v):
        require(-2<=v<=3,"Effect exceeds axis")
        return 265+(v+2)*78
    for i,(split,contrast,title) in enumerate((
        ("external","C-B","C − B     Gözlenen dağılım ile eşit olasılıklı artırma  ·  765 dış yorum"),
        ("test","B-A","B − A     Eşit olasılıklı artırma ile özgün eğitim  ·  12 koşul, 899 grup"))):
        top=124+248*i
        f.text(30,top,title,18,INK,True)
        f.text(765,top,"Fark",15,MUTED,True,"end")
        f.text(1023,top,"%95 aralık",15,MUTED,True,"end")
        f.rect(25,top+13,1009,39,"#e9f5f3" if i==0 else "#f0f4f6")
        axes(f,x,range(-2,4),top+13,top+178)
        for j,model in enumerate(MODELS):
            row=rows[split,model,contrast]
            y=top+33+j*41
            main=(i==0 and j==0)
            color=TEAL if main else INK
            f.text(34,y+6,NAMES[model],17,color,main)
            f.whisker(x,y,row,color,square=main)
            f.text(765,y+6,pt(row["delta"],3,True),17,color,True,"end")
            f.text(1023,y+6,pt(row["low"],2,True)+"   ile   "+pt(row["high"],2,True),17,color,False,"end")
    f.line(30,594,1030,594,"#b6c7cf")
    f.text(30,621,"Kare tek birincil karşılaştırmayı gösterir. Her aralık tek bir fark içindir. Üç eğitim tohumu birlikte tutuldu.",16,MUTED)
    return f.end()


def shade(val):
    # Fixed divergent scale in F1 points. Values are printed in each cell.
    strength=min(abs(val)/2.3,1.)
    target=(149,58,30) if val>0 else (14,100,106)
    rgb=[round(a*(1-strength)+b*strength) for a,b in zip((246,247,246),target)]
    def linear(x):
        s=x/255
        return s/12.92 if s<=.04045 else ((s+.055)/1.055)**2.4
    luminance=sum(w*linear(x) for w,x in zip((.2126,.7152,.0722),rgb))
    return "#%02x%02x%02x"%tuple(rgb), "#ffffff" if luminance<.18 else "#080f14"


def noise(tables):
    f=Figure(1130,761,"Yazım hatası türüne ve düzeyine göre macro-F1 kaybı",
        "Özgün puan − bozulmuş puan  ·  A kolu  ·  Pozitif değer düşüş, negatif değer artış gösterir.")
    rows=indexed(tables["noise"],"kind","rate","model","subset")
    for x,label in ((30,"Müdahale"),(159,"Oran"),(220,"Değişen")):
        f.text(x,157,label,15,MUTED,True)
    for left,title in [(309,"Tüm metinler  ·  1.561 kaynak"),(717,"Yalnızca değişen metinler")]:
        f.text(left+189,123,title,18,INK,True,"middle")
        for j,name in enumerate(("BERTurk","ELECTRA","BERTweet","SVM")):
            f.text(left+47+95*j,157,name,15,MUTED,True,"middle")
    for i,kind in enumerate(KINDS):
        for j,rate in enumerate(("5","10","20")):
            y=173+i*128+j*39
            if j==0:
                f.text(30,y+24,KINDS_TR[kind],17,INK,True)
            f.text(199,y+24,"%"+rate,16,MUTED,False,"end")
            f.text(285,y+24,rows[kind,rate,"berturk","all"]["changed"],16,INK,False,"end")
            for l,(left,subset) in enumerate(((309,"all"),(717,"changed"))):
                for col,m in enumerate(MODELS):
                    r=rows[kind,rate,m,subset]
                    v=float(r["loss_delta"])*100
                    bg,fg=shade(v)
                    x=left+95*col
                    f.rect(x,y,93,37,bg)
                    f.text(x+46.5,y+24,fmt(v,2,True),17,fg,False,"middle")
    f.line(30,690,1100,690,"#b6c7cf")
    f.text(30,718,"Değişen sütunu, karakter dizisi farklılaşan metin sayısıdır. Sağda her metin kendi özgün sürümüyle karşılaştırıldı.",16,MUTED)
    f.text(30,743,"BERTweet = TurkishBERTweet. Her değer üç sabit tohumun ortalamasıdır. Birim macro-F1 puanıdır.",16,MUTED)
    return f.end()


def shared(tables):
    rows=sorted([r for r in tables["performance"] if r["split"]=="shared"], key=lambda r:-float(r["score"]))
    f=Figure(1110,638,"Gürültü altındaki başarı ve özgün puana göre kayıp",
        "Ortak FSMTSAD örneklemi  ·  300 grup  ·  12 koşul  ·  Birim macro-F1 puanı")
    def x(v):
        require(-3<=v<=6,"Loss outside axis")
        return 550+(v+3)*36
    for x0,s in ((25,"Sistem"),(276,"Özgün"),(388,"Gürültülü"),(489,"Kayıp"),(1079,"%95 aralık")):
        f.text(x0,124,s,16,MUTED,True,"end" if x0>25 else "start")
    f.text(712,124,"Kayıp ve belirsizlik",16,MUTED,True,"middle")
    for i in range(0,9,2):
        f.rect(22,139+45*i,1066,43,"#f3f6f7")
    axes(f,x,(-3,0,3,6),139,542)
    for i,r in enumerate(rows):
        y=160+i*45
        f.text(30,y+6,NAMES[r["model"]],17,INK,True)
        f.text(276,y+6,pt(r["base"]),17,MUTED,False,"end")
        f.text(388,y+6,pt(r["score"]),17,INK,True,"end")
        f.text(489,y+6,pt(r["loss_delta"],2,True),17,INK,False,"end")
        f.whisker(x,y,r,TEAL if r["model"] in MODELS else INK,"loss_",r["model"] in MODELS)
        f.text(1079,y+6,pt(r["loss_low"],2,True)+"   ile   "+pt(r["loss_high"],2,True),16,INK,False,"end")
    f.line(30,575,1080,575,"#b6c7cf")
    f.text(30,600,"Kareler denetimli modelleri, daireler dil modellerini gösterir. Her aralık aynı sistemin özgün ve gürültülü puan farkına aittir.",15,MUTED)
    f.text(30,622,"Sıralama gürültülü ortalamaya göredir. Modeller arası farklar ayrı sınandı.",15,MUTED)
    return f.end()
