"""Generate the Turkish PDF directly from completed scores and the cross-run audit."""
import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

from robustness.common import sha256

W,H=A4
M=42
D=W-2*M
BLUE="#123048"
INK="#193347"
MUTED="#405E6F"
JADE="#006B63"
TERRA="#B24D2B"
WHITE="#FFFFFF"
MINT="#E2F3EE"
PALE="#F1F5F7"
RULE="#CCDBE1"
NAMES={"berturk":"BERTurk","electra":"ELECTRA","char-svm":"Karakter SVM"}
EDITS={"ascii":"ASCII","delete":"Silme","insert":"Ekleme","repeat":"Tekrar"}
E=("berturk","electra")
EXT="external/provisional"
TERMS={"A":"A   Özgün eğitim", "B":"B   Rastgele", "C":"C   Tahmini sıklık",
       "D":"D   Düzeltme", "E":"E   ASCII hariç","guard":"Koruma", "G":"G   Birleşim"}


def num(x, signed=False):
    return (f"{100*x:+.2f}" if signed else f"{100*x:.2f}").replace(".",",")


def read_table(path):
    with path.open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))


class Report:
    date = "21 ARALIK 2026"
    page_count = 4
    footer = "Uraz Kağan Güneş   /   FSMTSAD grouped-v2   •   Doğrulama ve dış pilot"

    def __init__(self,folder,out,fonts,preview):
        self.metrics,self.ci={},{}
        if not preview:
            audit=json.loads((folder/"audit.json").read_text(encoding="utf-8"))
            if audit["missing"] or len(audit["predictions"])!=60:
                raise ValueError("First run scripts.audit_transfer --complete")
            if audit["only_ascii"]!=282 or audit["eligible_negation"]!=105:
                raise ValueError("Different cohort")
        for model in NAMES:
            for row in read_table(folder/"summary"/f"{model}.csv"):
                if not preview and row["seeds"]!="42 43 44":
                    raise ValueError("Incomplete seeds")
                self.metrics[model,row["arm"],row["panel"]]=row
            for r in read_table(folder/"summary"/f"{model}-contrasts.csv"):
                if not preview and (r["seeds"]!="42 43 44" or int(r["bootstrap"])!=10000):
                    raise ValueError("Incomplete contrast")
                self.ci[model,r["contrast"],r["panel"]]=[float(r[x]) for x in ("delta","ci_low","ci_high")]
        for name,font in (("Body","segoeui.ttf"),("B","segoeuib.ttf"),("T","georgiab.ttf")):
            pdfmetrics.registerFont(TTFont(name,str(fonts/font)))
        self.preview=preview
        out.parent.mkdir(parents=True,exist_ok=True)
        self.cv=Canvas(str(out),pagesize=A4)
        self.cv.setTitle("Türkçe yazım hataları ve duygu analizi | Altı deney")
        self.cv.setSubject("FSMTSAD v2 doğrulaması ve TRSAv1 dış pilotu")

    def v(self,m,a,k="original",what="f1"):
        return float(self.metrics[m,a,k][what])

    def avg(self,m,a,what="f1",panel="grid/"):
        return mean(float(r[what]) for (model,arm,k),r in self.metrics.items()
                    if model==m and arm==a and k.startswith(panel))

    def box(self,x,y,w,h,color):
        self.cv.setFillColor(HexColor(color))
        self.cv.rect(x,H-y-h,w,h,fill=1,stroke=0)

    def text(self,x,y,message,size=10,font="Body",color=INK,right=False):
        self.cv.setFont(font,size)
        self.cv.setFillColor(HexColor(color))
        fn=self.cv.drawRightString if right else self.cv.drawString
        fn(x,H-y,message)

    def body(self,message,small=False):
        size=9.3 if small else 11
        p=Paragraph(escape(message),ParagraphStyle("body",fontName="Body",fontSize=size,
                        textColor=HexColor(MUTED if small else INK),leading=size*1.39))
        _,height=p.wrap(D,990)
        p.drawOn(self.cv,M,H-self.y-height)
        self.y+=height+10

    def title(self,t):
        self.text(M,self.y+14,t,13.4,"B",JADE)
        self.y+=23

    def begin(self,n,section,title):
        self.cv.bookmarkPage("p"+str(n))
        self.cv.addOutlineEntry(title,"p"+str(n))
        self.box(M,29,25,4,JADE)
        self.text(M+32,34,"DERİN ÖĞRENME    /    ARAŞTIRMA SONUÇLARI",8.2,"B",BLUE)
        self.text(W-M,34,"ÖNİZLEME" if self.preview else self.date,8.2,"B",MUTED,True)
        self.box(M,46,D,.7,RULE)
        self.text(M,69,f"{n:02d}    /    "+section,9.6,"B",TERRA)
        size=23.4
        while pdfmetrics.stringWidth(title,"T",size)>D:
            size-=.2
        self.text(M,101,title,size,"T",BLUE)
        self.y=116
        self.box(M,H-45,D,.65,RULE)
        self.text(M,H-27,self.footer,8.6,"Body",MUTED)
        self.text(W-M,H-27,f"{n:02d}   /   {self.page_count:02d}",9,"B",JADE,True)

    def finish(self):
        print(self.cv.getPageNumber(),round(self.y))
        if self.y>H-48:
            raise ValueError("Content reaches footer")
        self.cv.showPage()

    def table(self,header,rows,widths,accent=(),height=22):
        assert sum(widths)==100
        self.y+=2
        for j,values in enumerate([header]+rows):
            assert len(values)==len(widths)
            self.box(M,self.y,D,height,BLUE if j==0 else (MINT if j in accent else (WHITE if j%2==0 else PALE)))
            x=M
            for col,(value,width) in enumerate(zip(values,widths)):
                w=D*width/100
                f="B" if not col or not j else "Body"
                size=9.5 if j else 9.1
                while pdfmetrics.stringWidth(value,f,size)>w-10:
                    size-=.15
                if size<8.1:
                    raise ValueError("Small table text: "+value)
                self.text(x+w-6 if col else x+6,self.y+height/2+3.1,value,size,f,
                          WHITE if not j else BLUE,right=bool(col))
                x+=w
            self.y+=height
            self.box(M,self.y-.4,D,.4,RULE)
        self.y+=9

    def forest(self,items):
        maximum=max(abs(x) for _,vals in items for x in vals[1:])
        lim=max(int(maximum)+1,1)
        xl,xr=M+152,M+346
        def scale(v): return xl+(v+lim)*(xr-xl)/(2*lim)
        def signed(v): return num(v/100,True)
        self.y+=5
        self.text(M,self.y+8,"Karşılaştırma",9,"B",MUTED)
        self.text(W-M,self.y+8,"Fark ve %95 güven aralığı",9,"B",MUTED,True)
        for x in (-lim,0,lim):
            self.text(scale(x)-5,self.y+8,str(x),8.7,"B",MUTED)
        self.y+=14
        for j,(name,(est,lo,hi)) in enumerate(items):
            y=self.y+12
            hue=JADE if est>=0 else TERRA
            self.box(M,self.y,D,24,PALE if j%2==0 else WHITE)
            self.box(scale(0)-.4,self.y,.8,24,"#97ACB4")
            self.box(scale(lo),y-.8,scale(hi)-scale(lo),1.6,hue)
            for v in (lo,hi):
                self.box(scale(v)-.5,y-3,1,6,hue)
            self.cv.setFillColor(HexColor(hue))
            self.cv.circle(scale(est),H-y,3.5,fill=1,stroke=0)
            self.text(M+6,y+3,name,9.4,"B",INK)
            self.text(W-M-5,y+3,f"{signed(est)}     [{signed(lo)} ile {signed(hi)}]",9.35,"Body",INK,True)
            self.y+=24
        self.y+=10

    def forestrow(self,name,model,contrast,panel):
        return name,[100*v for v in self.ci[model,contrast,panel]]

    def build(self):
        self.begin(1,"BULGULAR","Yazım hataları ve Türkçe duygu analizi")
        self.body("İki Türkçe encoder, dört eğitim stratejisi ve üç tohumla 24 kez ince ayarlandı. "
                  "Ana soru, kullanıcı yazımından tahmin edilen hata sıklıklarının aynı sayıda rastgele hataya kıyasla bağımsız yorumlarda ek yarar sağlayıp sağlamadığıydı.")
        self.title("Özgün doğrulama ve 300 dış yorum")
        self.table(["Yöntem","BERTurk","ELECTRA","BERTurk / F","ELECTRA / F"],
                   [[TERMS[a]]+[num(self.v(m,a,k)) for k in ("original",EXT) for m in E] for a in TERMS],
                   [31,15,16,18,20],(2,3),23)
        self.body("Değerler üç tohumun ortalama macro-F1 puanlarıdır (0-100). İlk iki sayı sütunu 1.561 özgün FSMTSAD doğrulama metnini, F sütunları dış yorumların kaynak sürümünü gösterir. D, koruma ve G aynı A ağırlıklarını kullanır.",True)
        self.title("Dış pilotta eğitim stratejileri arasındaki fark")
        self.forest([self.forestrow(NAMES[m]+"    "+k,m,k,EXT) for k in ("C-B","B-A") for m in E])
        self.body("Nokta iki yöntem arasındaki farkı, çizgi %95 güven aralığını gösterir. Sıfırın sağında ilk yöntem daha yüksek puan alır. Farklar yuvarlama öncesi puanlardan hesaplanır.",True)
        findings=[self.ci[m,"C-B",EXT] for m in E]
        if all(lo<=0<=hi for _,lo,hi in findings):
            self.title("Ana bulgu")
            self.body("C ile B arasındaki farkın güven aralığı her iki modelde de sıfırı içerdi. Bu pilotta hata sıklıklarını ayrı bir derlemden tahmin etmek, rastgele artırmaya göre güvenilir bir ek yarar göstermedi. Sonuç, yöntemlerin eşdeğer olduğunu kanıtlamıyor.")
        self.body("Dış kümede her duygu sınıfından 100 yorum var. Çiftlerin 282’sinde yalnız Türkçe harfler geri getirildi. Düzeltmeler henüz bağımsız insan onayından geçmedi. FSMTSAD son testi puanlanmadı.")
        self.finish()
        self.begin(2,"KONTROLLÜ BOZULMA","Hangi yazım işlemi daha fazla etkiliyor?")
        self.body("Aşağıdaki kayıplar ek gürültüyle eğitilmemiş modellerde özgün macro-F1 eksi bozulmuş macro-F1 olarak hesaplandı. Pozitif değer düşüş, negatif değer artış anlamına gelir.")
        self.title("A modeli için kayıp, yüzde puan")
        rows=[]
        for op,t in EDITS.items():
            rows.append([t]+[num(self.v(m,"A",f"grid/{op}-{r:02d}","drop"),True)
                           for m in E for r in (5,10,20)])
        self.table(["İşlem","BERTurk %5","%10","%20","ELECTRA %5","%10","%20"],rows,
                   [19,16,12,12,17,12,12],height=23)
        self.body("İlk üç sütun BERTurk, son üç sütun ELECTRA sonuçlarıdır. Dozlar uygun sözcüklerin hedef yüzdesini gösterir. Her hücrede değişmeden kalanlar dahil 1.561 metin vardır.",True)
        self.title("Tek konumda eşleştirilmiş deney")
        self.body("1.462 metinde aynı sözcüğün aynı iç harfi seçildi. Her seferinde tek bir işlem uygulandı. Bu alt küme 830 farklı gruptan geliyor. İlk deneydeki tüm sözcüğü ASCII’ye dönüştürme işlemi burada yalnız bir harfe uygulandı.")
        self.table(["Model / A","Özgün","ASCII","Silme","Ekleme","Tekrar"],
                   [[NAMES[m],num(self.v(m,"A","matched/ascii","base_f1"))]+
                    [num(self.v(m,"A","matched/"+k)) for k in EDITS] for m in NAMES],
                   [25,15,15,15,15,15],height=23)
        self.title("12 koşuldaki ortalama başarı ve kayıp")
        self.table(["Yöntem","BERTurk F1","Kayıp","ELECTRA F1","Kayıp"],
                   [[TERMS[a]]+[num(self.avg(m,a,f),f=="drop") for m in E for f in ("f1","drop")] for a in TERMS],
                   [32,19,14,20,15],(1,7),22)
        self.body("Dört işlem ve üç doz eşit ağırlıkla ortalandı. Yüksek bozuk metin puanı ile küçük kayıp ayrı ölçütlerdir. Başlangıç puanı düşük bir sistem de küçük kayıp gösterebilir.",True)
        self.finish()
        self.begin(3,"BİÇİMBİLİM","Harf tekrarı kökte mi, ekte mi?")
        self.body("Biçimbilim çözümleyicisinin olası analizleri aynı kök ve olumsuzluk sınırında uzlaştığında tek sözcük seçildi. Sözcüğün bir bölgesindeki tek harf tekrarlandı. Olumsuzluk eki silinmedi.")
        self.table(["Özgün biçim","Kök","Olumsuzluk","Diğer ek"],
                   [["gel-me-di","geelmedi","gelmmedi","gelmeddi"]],[25,25,25,25],height=28)
        self.title("Aynı 1.387 kaynak metinde iki konum")
        self.table(["Model / A","Özgün","Kök","Diğer ek","Kök eksi ek"],
                   [[NAMES[m],num(self.v(m,"A","morph/root","base_f1")),
                    num(self.v(m,"A","morph/root")),num(self.v(m,"A","morph/suffix")),
                    num(self.ci[m,"A","morph/root - morph/suffix"][0],True)] for m in NAMES],
                   [27,17,17,17,22],height=23)
        self.title("Olumsuzluk içeren aynı 105 metinde üç konum")
        self.table(["Model / A","Özgün","Kök","Olumsuzluk","Diğer ek"],
                   [[NAMES[m],num(self.v(m,"A","negated/root","base_f1"))]+
                    [num(self.v(m,"A","negated/"+k)) for k in ("root","negation","suffix")] for m in NAMES],
                   [26,17,16,23,18],height=23)
        self.body("Bu iki tablonun farklı başlangıç puanları örneklem farkından gelir. İlk grupta 803, ikincisinde 74 kaynak ailesi var. Puanları her satırda aynı girdilerin özgün sürümüyle kıyaslamak gerekir.",True)
        self.title("Eşleştirilmiş konum farkları, yüzde puan")
        self.forest([self.forestrow(NAMES[m]+"    "+tag,m,"A",key) for tag,key in
                    (("kök - ek","morph/root - morph/suffix"),
                     ("olumsuzluk - kök","negated/negation - negated/root"),
                     ("olumsuzluk - ek","negated/negation - negated/suffix")) for m in E])
        self.body("Bu analizde ilk konumun puanı daha düşükse fark negatiftir. Kökü değişen veya birden çok sınır önerilen sözcükler elendi. Sonuçlar tüm Türkçe sözcüklere ve her yazım hatasına genellenemez.",True)
        key="negated/negation - negated/suffix"
        if (self.ci["electra","A",key][1]>0 and
                self.ci["berturk","A",key][1]<=0<=self.ci["berturk","A",key][2]):
            self.body("ELECTRA’da olumsuzluk ile diğer ek arasındaki farkın aralığı sıfırı dışarıda bıraktı. BERTurk’ta aynı örüntü görülmedi. Bu karşılaştırma küçük bir alt kümede yapıldı ve çoklu test düzeltmesi uygulanmadı. Bulgu keşifseldir.",True)
        self.finish()
        self.begin(4,"YÖNTEM VE SINIRLAR","Korumalı düzeltme ne kazandırdı?")
        self.body("D, yalnız eğitim metinlerinden kurulan sözlükte tek bir sık düzeltme adayı bulduğunda bu adayı kullanır. Koruma adımı, çözümleyicinin tanıdığı sözcüklere dokunmaz. Tanınmayan hedefleri ve olumsuzlukla ilgili değişiklikleri reddeder.")
        self.body("G, korumalı düzeltme token sayısını azaltırsa iki sürümün sınıf skorlarını birleştirir. Token sayısı d kadar azalırsa düzeltilmiş sürümün ağırlığı d / (1 + d) olarak hesaplanır ve 0,75 ile sınırlanır. Diğer durumlarda model özgün kararı korur.")
        self.title("Dış yorumlarda G’nin katkısı, yüzde puan")
        self.forest([self.forestrow(NAMES[m]+"    "+label,m,k,EXT) for k,label in
                    (("G-A","G - A"),("G-D","G - D"),("G-guard","G - koruma")) for m in E])
        self.body("G deneysel bir çıkarım yöntemidir. Korumayla karşılaştırma, ikinci tahmin ve iki skorun birleştirilmesinin ayrı katkısını ölçer. Bu ek çıkarımın işlem maliyeti vardır.",True)
        if all(self.avg(m,"G","drop")<self.avg(m,"A","drop") and
               self.ci[m,"G-A",EXT][1]<=0<=self.ci[m,"G-A",EXT][2] for m in E):
            self.body("G, iki modelin de yapay hata koşullarında ortalama kaybı azalttı. Dış yorumlarda ise G ile özgün model arasındaki farkın güven aralığı her iki encoder için sıfırı içerdi. Gerçek yazıma aktarım henüz gösterilemedi.")
        self.title("Deneylerin kurulumu")
        self.body("B, C ve E kollarında her tohumda aynı satırlar ve konumlar kullanıldı. 42, 43 ve 44 tohumlarında sırasıyla 5.672, 5.822 ve 5.728 satır değişti. C’nin tür sıklıkları 386 otomatik hata adayından geldi. E’de ASCII eğitim artırmasından çıkarıldı. Ön eğitimde ASCII yazımı görülmüş olabilir.")
        self.body("Dört eğitim kolunun her biri 12.494 satır, üç epoch ve 16 örneklik etkin partiyle çalıştı. En iyi epoch, özgün doğrulama macro-F1 değerine göre seçildi. Karakter SVM, 3-5 karakter dizilerini kullanan ek karşılaştırmadır.")
        self.title("İstatistiksel yorum")
        self.body("Güven aralıkları aynı grupları 10.000 kez yerine koyarak örnekleyen eşleştirilmiş bootstrap ile hesaplandı. Tohum farkları aynı gruplarda ortalandı. Aralıklar eğitim oynaklığının tamamını yansıtmaz. Konum ve yöntem alt karşılaştırmaları keşifseldir.")
        self.body("Veri kaynakları   FSMTSAD grouped-v2, yerel combined_sentiment ve TRSAv1_fixed. Ayrıntılı protokol ve kaynak izleri proje içindeki docs/alti_deney.md ile sonuç manifestlerinde yer alır.",True)
        self.finish()
        self.cv.save()


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,default=Path("results/six_v1"))
    parser.add_argument("--fonts",type=Path,default=Path("C:/Windows/Fonts"))
    parser.add_argument("--preview",action="store_true")
    args=parser.parse_args()
    path=Path("tmp/pdfs/pilot-preview.pdf" if args.preview else "output/pdf/alti_deney_sonuclari.pdf")
    Report(args.root,path,args.fonts,args.preview).build()
    print(path,sha256(path))
