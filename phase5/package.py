"""Offline copy of the validated analysis and an explicit allowlist of aggregate files."""
from html import escape
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZipFile, ZIP_DEFLATED
import re

from robustness.common import write_atomic, write_json
from phase5.report import FIGURES, IMAGES, APPENDIX, DOCS, appendix
from phase5.run import load_results, COUNTS
from phase5.study import REPORT, read, require, sha256

MAIN = DOCS/"besinci_asama.md"
GUIDE = DOCS/"besinci_asama_kontrol.md"
HTML = REPORT/"istatistik.html"
BUNDLE = REPORT/"istatistik-paketi.zip"
STYLE = """
*{box-sizing:border-box}body{margin:0;color:#152f42;background:#fff;font:17px/1.62 'Segoe UI',Arial,sans-serif}
main,header,nav div,footer{width:min(1100px,93vw);margin:auto}
header{padding:38px 0 20px;display:flex;justify-content:space-between;flex-wrap:wrap;color:#006b69;font-weight:650;font-size:14px;letter-spacing:.03em}
nav{position:sticky;top:0;background:#102f41;color:#fff;z-index:1}
nav div{display:flex;gap:5px;flex-wrap:wrap}nav a{color:#fff;padding:12px 15px;text-decoration:none;font-weight:600;font-size:15px}
nav a:hover,nav a:focus{background:#006b69}h1,h2,h3,h4{line-height:1.22;max-width:920px;text-wrap:balance}
h1{font:600 clamp(32px,4.5vw,52px)/1.12 Georgia,serif;letter-spacing:-.02em;margin:38px 0 24px}
h2{font-size:26px;border-top:1px solid #c4d2d8;padding-top:20px;margin-top:44px}
h3{font-size:21px;margin-top:32px;color:#00625f}h4{font-size:18px;margin-top:28px}
p,ul{max-width:880px;margin:16px 0}li{margin-bottom:.65em}ul,ol{padding-left:1.4em;max-width:920px}
article{scroll-margin-top:80px;margin-bottom:70px}article+article{border-top:5px solid #006b69}
#analysis h2:first-of-type+p{border-left:4px solid #00736f;background:#edf7f6;padding:20px 24px;font-size:19px;max-width:960px}
#analysis>p:first-of-type{color:#496070;font-size:15px}a{color:#006862}
figure{margin:28px 0}figure svg{display:block;width:100%;height:auto;min-width:760px}
.table,figure{overflow-x:auto;margin:18px 0 25px}
table{font-variant-numeric:tabular-nums;border-collapse:collapse;width:100%;font-size:15px;line-height:1.4}
th,td{padding:10px;text-align:right;border-bottom:1px solid #d8e3e5;vertical-align:top;white-space:nowrap}
th{color:#234250;background:#e7f0f2;font-size:14px}th:first-child,td:first-child{text-align:left}
tr:nth-child(even){background:#f6f9fa}tr:hover td{background:#ebf6f4}
.textual th,.textual td{text-align:left;white-space:normal;min-width:110px}
code,pre{font:14px/1.6 Consolas,monospace;overflow-wrap:anywhere}code{background:#eaf1f3;padding:2px}
pre{background:#f2f5f7;padding:16px;white-space:pre-wrap}
footer{border-top:1px solid #c4d2d8;padding:20px 0 35px;font-size:14px}
@media(max-width:700px){header{padding-top:18px}nav a{padding:11px 8px;font-size:14px}
body{font-size:16px}h2{font-size:23px}.table,.textual{font-size:14px}article{scroll-margin-top:108px}th,td{padding:8px}}
@media print{nav,header,footer{display:none}body{font:10pt/1.4 Arial,sans-serif}main{width:100%}
h1{font-size:23pt}h2{font-size:15pt}h3{font-size:12pt}article+article{break-before:page}
h1,h2,h3,h4{break-after:avoid}tr,figure{break-inside:avoid}
figure svg{min-width:0}table,th,td,code,pre{font-size:8pt}
th,td{padding:4px 3px;white-space:normal}figure,.table{overflow:visible}
thead{display:table-header-group}*{print-color-adjust:exact}}
"""


def inline(s):
    body = escape(s)
    body = re.sub(r"\*\*([^*]+)\*\*",r"<strong>\1</strong>",body)
    return re.sub(r"`([^`]+)`",r"<code>\1</code>",body)


def section(path,key):
    """The three source documents use only headings, lists, tables, fenced commands and figures."""
    lines=path.read_text(encoding="utf8").splitlines()
    result=[f'<article id="{key}">']
    i=0
    while i<len(lines):
        line=lines[i]
        i+=1
        if not line or line.startswith("["):
            continue  # Source navigation is replaced by the single-file menu.
        if line.startswith("#"):
            tag,heading=line.split(" ",1)
            n=len(tag)
            result.append(f"<h{n}>"+inline(heading)+f"</h{n}>")
        elif line.startswith("!["):
            name=line.split("](")[-1].removesuffix(")")
            require(name in {f"phase5/{n}.svg" for n in FIGURES},"Unexpected figure")
            svg=(DOCS/name).read_text(encoding="utf8")
            label = Path(name).stem
            svg = (svg.replace('id="title"',f'id="{label}Title"')
                      .replace('id="desc"',f'id="{label}Desc"')
                      .replace('aria-labelledby="title desc"',f'aria-labelledby="{label}Title {label}Desc"'))
            result.append('<figure tabindex="0">'+svg+"</figure>")
        elif line.startswith("|"):
            columns=[c.strip() for c in line.strip("|").split("|")]
            align=lines[i].strip("|").split("|")
            require(len(columns)==len(align) and all(re.fullmatch(":?-+:?",s) for s in align),"Bad table")
            i+=1
            css=' class="textual"' if not align[-1].endswith(":") else ''
            result.append('<div class="table" tabindex="0"><table'+css+'><thead><tr>'+
                          "".join('<th scope="col">'+inline(c)+'</th>' for c in columns)+"</tr></thead><tbody>")
            while i<len(lines) and lines[i].startswith("|"):
                cells=[c.strip() for c in lines[i].strip("|").split("|")]
                require(len(cells)==len(columns),"Missing column")
                result.append("<tr>"+"".join("<td>"+inline(c)+"</td>" for c in cells)+"</tr>")
                i+=1
            result.append("</tbody></table></div>")
        elif line.startswith("```"):
            j=lines.index("```",i)
            result.append("<pre>"+escape("\n".join(lines[i:j]))+"</pre>")
            i=j+1
        elif re.match(r"^(?:- |\d+\. )",line):
            tag="ul" if line.startswith("- ") else "ol"
            result.append("<"+tag+">")
            i-=1
            while i<len(lines) and re.match(r"^(?:- |\d+\. )",lines[i]):
                result.append("<li>"+inline(lines[i].split(" ",1)[1])+"</li>")
                i+=1
            result.append("</"+tag+">")
        else:
            result.append("<p>"+inline(line)+"</p>")
    return "\n".join(result+["</article>"])


def render():
    return """<!doctype html><html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Türkçe duygu analizi · İstatistiksel sonuçlar</title>
<style>"""+STYLE+"""</style></head><body><header><span>TÜRKÇE DUYGU ANALİZİ</span><span>Uraz Kağan Güneş · 27 Aralık 2026</span></header>
<nav aria-label="Rapor bölümleri"><div><a href="#analysis">Bulgular</a><a href="#tables">İstatistik ekleri</a>
<a href="#methods">Yöntem ve veri sözlüğü</a></div></nav><main>"""+section(MAIN,"analysis")+section(APPENDIX,"tables")+section(GUIDE,"methods")+"""
</main><footer><a href="#analysis">Bulgulara dön</a></footer></body></html>"""


def build():
    d=load_results()
    hashes=read(REPORT/"figures_and_tables.json")
    require(all(sha256(name)==expected for name,expected in hashes.items()),"Modified report")
    require(appendix(d)==APPENDIX.read_text(encoding="utf8"),"Stale tables")
    for name,fn in FIGURES.items():
        require(fn(d)==(IMAGES/(name+".svg")).read_text(encoding="utf8"),"Stale figure")
    for source in (MAIN,APPENDIX,GUIDE):
        for target in re.findall(r"\]\(([^)]+)\)",source.read_text(encoding="utf8")):
            require((source.parent/target).is_file(),"Broken local link "+target)
    html=render()
    require(html.count("<svg ")==3 and html.count("<table")==html.count("</table>") and
            not re.search(r'\b(?:src|href)="(?!#)|<script|\ufffd',html),"Broken standalone file")
    write_atomic(HTML,lambda stream:stream.write(html))
    files={"istatistik.html":HTML,"verified.json":REPORT/"verified.json"}
    files.update({"csv/"+k+".csv":REPORT/(k+".csv") for k in COUNTS})
    files.update({"figures/"+k+".svg":IMAGES/(k+".svg") for k in FIGURES})
    with NamedTemporaryFile(suffix=".zip",delete=False,dir=REPORT) as f:
        tmp=Path(f.name)
    try:
        with ZipFile(tmp,"w",compression=ZIP_DEFLATED) as z:
            for name,file in files.items():
                z.write(file,name)
        with ZipFile(tmp) as z:
            require(z.testzip() is None and set(z.namelist())==set(files) and
                    all(z.read(k)==f.read_bytes() for k,f in files.items()),"Bad archive")
        tmp.replace(BUNDLE)
    finally:
        tmp.unlink(missing_ok=True)
    write_json(REPORT/"package.json",dict(report=sha256(HTML),archive=sha256(BUNDLE),
              files={name:sha256(file) for name,file in files.items()}))
    print("Verified",len(files),"aggregate files in",BUNDLE)


if __name__=="__main__":
    build()
