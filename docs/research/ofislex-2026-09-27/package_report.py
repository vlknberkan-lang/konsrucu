from pathlib import Path
import re, json, html, hashlib, math
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

BASE = Path(__file__).resolve().parent
TEXT = (BASE/'fizibilite.md').read_text(encoding='utf-8')
SOURCES = [json.loads(x) for x in (BASE/'sources.jsonl').read_text(encoding='utf-8').splitlines() if x]
URLS = {str(s['display_number']):s['url'] for s in SOURCES}

def inline(text, pdf=False):
    text = html.escape(text)
    text = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',lambda m: f'<a href="{m[2]}"'+(' color="#005c77"' if pdf else '')+f'>{m[1]}</a>',text)
    text = re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',text)
    text = re.sub(r'`([^`]+)`', r'<font color="#425466">\1</font>' if pdf else r'<code>\1</code>',text)
    text = re.sub(r'\[(\d+)\]',lambda m:f'<a href="{URLS.get(m[1],"#")}"'+(' color="#005c77"' if pdf else '')+f'>[{m[1]}]</a>',text)
    if pdf:
        text=text.replace('→',' - ').replace('−','-').replace('–','-').replace('—','-')
    return text

def blocks(text):
    lines=text.splitlines(); i=0
    while i<len(lines):
        s=lines[i].strip()
        if not s: i+=1; continue
        if s.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                row=[v.strip() for v in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?',v) for v in row): rows.append(row)
                i+=1
            yield ('table',rows); continue
        h=re.match(r'^(#{1,3}) (.+)$',s)
        if h: yield('h'+str(len(h[1])),h[2]); i+=1; continue
        p=[s]; i+=1
        while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','|')):
            p.append(lines[i].strip()); i+=1
        yield('p',' '.join(p))

BLOCKS=list(blocks(TEXT))
content=[]; toc=[]; section=0
for kind,value in BLOCKS:
    if kind=='h1': continue
    if kind=='table':
        content.append('<div class="table-scroll"><table><thead><tr>'+''.join('<th>'+inline(c)+'</th>' for c in value[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+inline(c)+'</td>' for c in row)+'</tr>' for row in value[1:])+'</tbody></table></div>')
    elif kind in ('h2','h3'):
        section+=1; anchor='bolum-'+str(section)
        content.append(f'<{kind} id="{anchor}">'+inline(value)+f'</{kind}>')
        if kind=='h2': toc.append(f'<a href="#{anchor}">'+html.escape(value)+'</a>')
    else: content.append('<p>'+inline(value)+'</p>')

CSS='''*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;color:#172638;background:#eef2f4;font:16px/1.7 Arial,sans-serif}header{background:#003d5c;color:white;padding:48px max(24px,calc((100vw - 1120px)/2))}header .kicker{font-size:12px;letter-spacing:.16em;color:#bdd3df}h1{font-size:38px;line-height:1.2;margin:18px 0}header p{max-width:780px;color:#d3e2e9}nav{background:white;border-bottom:1px solid #cbd5df;padding:14px 24px;display:flex;flex-wrap:wrap;gap:8px 22px;justify-content:center;font-size:13px}nav a{color:#174763}main{max-width:1120px;margin:24px auto 60px;background:white;padding:36px 50px}h2{font-size:25px;line-height:1.3;border-top:2px solid #003d5c;padding-top:25px;margin-top:44px;color:#003d5c;scroll-margin-top:25px}h3{font-size:22px;line-height:1.4;color:#003d5c;margin-top:36px}p{margin:16px 0}a{color:#005e80;text-underline-offset:3px}code{font-size:.86em;overflow-wrap:anywhere}table{width:100%;border-collapse:collapse;font-size:13px;line-height:1.45;margin:14px 0}th{background:#003d5c;color:white;text-align:left}td,th{padding:11px 10px;border:1px solid #d3dce3;vertical-align:top}tr:nth-child(even){background:#f4f7f9}.table-scroll{overflow:auto}.calc{background:#f2f7f8;border-left:5px solid #087f8c;padding:26px;margin-bottom:36px}.calc h2{border:0;padding:0;margin-top:0}.fields{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}label{font-size:13px;font-weight:bold;display:block}input{width:100%;padding:10px;font:18px Arial;margin-top:6px;border:1px solid #7994a5;background:white}input:focus,button:focus{outline:3px solid #e29e32;outline-offset:2px}.results{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:22px}.result{background:white;border:1px solid #cddfe3;padding:18px}.result span{font-size:12px;color:#536775;display:block}.result strong{display:block;font-size:24px;margin-top:6px}.note{font-size:12px;color:#4f6370}.chart{width:100%;height:180px;display:block;margin-top:22px}button{cursor:pointer;background:#003d5c;color:white;border:0;padding:10px 16px;font-size:14px}.calc-actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}footer{font-size:12px;color:#557080;padding:24px;text-align:center}@media(max-width:700px){h1{font-size:29px}main{margin:0;padding:24px 18px}.fields,.results{grid-template-columns:1fr 1fr}.results .result:last-child{grid-column:1/-1}.calc{padding:18px}header{padding:32px 22px}}@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}@media print{body{background:white}header{padding:20px;color:#003d5c;background:white}header p,header .kicker{color:#334}main{margin:0;max-width:none;padding:0}nav,.calc{display:none}h2,h3{break-after:avoid}tr{break-inside:avoid}a{color:inherit;text-decoration:none}}'''
CALC='''<section class="calc" aria-labelledby="hesap-title"><h2 id="hesap-title">Kendi varsayımlarınla hesapla</h2><p>Fiyatı ve giderleri değiştir. Bu model ölçülmüş gelir tahmini değildir; geliştirme yatırımı, vergi ve finansman gideri aylık sonuca dahil değildir.</p><div class="fields"><label>Ücretli büro sayısı<input id="n" type="number" min="0" step="1" value="30"></label><label>Gelir / büro / ay (TL)<input id="p" type="number" min="0" step="10" value="3990"></label><label>Değişken gider / büro (TL)<input id="v" type="number" min="0" step="10" value="900"></label><label>Aylık sabit gider (TL)<input id="f" type="number" min="0" step="1000" value="140000"></label></div><p class="note">Gelir: KDV hariç, indirim/iade sonrası, ödeme komisyonu öncesi. Komisyonu değişken giderde tut. Ekip emeği nakden ödenmiyorsa ekonomik sonuç ile nakit sonucu farklıdır.</p><div class="results" aria-live="polite"><div class="result"><span>AYLIK GELİR</span><strong id="revenue"></strong></div><div class="result"><span>FAALİYET SONUCU</span><strong id="profit"></strong></div><div class="result"><span>BAŞABAŞ BÜRO SAYISI</span><strong id="breakeven"></strong></div></div><svg id="chart" class="chart" role="img" aria-label="Müşteri sayısına göre aylık faaliyet sonucu"></svg><p class="note" id="explain"></p><div class="calc-actions"><button id="reset" type="button">Temel varsayımlara dön</button><button id="print" type="button">Raporu yazdır</button></div></section>'''
JS='''function calculate(n,p,v,f){const contribution=p-v;return {revenue:n*p,profit:n*contribution-f,contribution,breakeven:contribution>0?Math.ceil(f/contribution):(f===0&&contribution===0?0:null)}}
const fmt=new Intl.NumberFormat('tr-TR',{maximumFractionDigits:0});
function update(){const [n,p,v,f]=['n','p','v','f'].map(id=>Math.max(0,Number(document.getElementById(id).value)||0));const r=calculate(Math.floor(n),p,v,f);document.getElementById('revenue').textContent=fmt.format(r.revenue)+' TL';document.getElementById('profit').textContent=fmt.format(r.profit)+' TL';document.getElementById('profit').style.color=r.profit<0?'#a23731':'#086c54';document.getElementById('breakeven').textContent=r.breakeven===null?'Ulaşılamaz':fmt.format(r.breakeven);document.getElementById('explain').textContent='Büro başına katkı: '+fmt.format(r.contribution)+' TL. Başabaş = sabit gider / büro başına katkı (yukarı yuvarlanır).';const maxN=Math.max(100,Math.floor(n)*1.2,(r.breakeven||0)*1.3);const a=-f,b=maxN*r.contribution-f,min=Math.min(a,b,0),max=Math.max(a,b,1);const y=z=>145-(z-min)/(max-min)*115;const x=q=>55+q/maxN*740;const svg=document.getElementById('chart');svg.setAttribute('viewBox','0 0 830 180');svg.innerHTML='<line x1="55" x2="795" y1="'+y(0)+'" y2="'+y(0)+'" stroke="#91a4b2"/><path d="M55 '+y(a)+' L795 '+y(b)+'" fill="none" stroke="#087f8c" stroke-width="3"/><circle cx="'+x(Math.floor(n))+'" cy="'+y(r.profit)+'" r="5" fill="#c66a20"/><text x="55" y="172" font-size="12">0 büro</text><text x="735" y="172" font-size="12">'+fmt.format(maxN)+' büro</text><text x="55" y="18" font-size="12">'+fmt.format(a)+' TL → '+fmt.format(b)+' TL</text>'}
document.querySelectorAll('.fields input').forEach(e=>e.addEventListener('input',update));document.getElementById('reset').addEventListener('click',()=>{[30,3990,900,140000].forEach((v,i)=>document.getElementById(['n','p','v','f'][i]).value=v);update()});document.getElementById('print').addEventListener('click',()=>window.print());update();'''
page='<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Konsrücü - Ürün ve büyüme fizibilitesi</title><style>'+CSS+'</style></head><body><header><div class="kicker">KARAR RAPORU / 27 EYLÜL 2026</div><h1>Konsrücü nasıl satılabilir<br>bir hukuk ürününe dönüşür?</h1><p>Ofislex / Robolex analizi, mevcut kodun değerlendirmesi, organik müşteri planı ve senaryolu birim ekonomi.</p></header><nav aria-label="Rapor bölümleri">'+''.join(toc)+'</nav><main>'+CALC+''.join(content)+'</main><footer>21 web kaynağı + yerel kod incelemesi • Üretici beyanları, gözlemler ve varsayımlar ayrı tutulmuştur.</footer><script>'+JS+'</script></body></html>'
(BASE/'fizibilite.html').write_text(page,encoding='utf-8')

pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Bold','C:/Windows/Fonts/arialbd.ttf'))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='Arial-Bold',italic='Arial',boldItalic='Arial-Bold')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyTR',fontName='Arial',fontSize=10.2,leading=15.3,spaceAfter=9,textColor=colors.HexColor('#172638')))
styles.add(ParagraphStyle(name='H2TR',fontName='Arial-Bold',fontSize=17,leading=22,spaceBefore=22,spaceAfter=12,keepWithNext=True,textColor=colors.HexColor('#003d5c')))
styles.add(ParagraphStyle(name='H3TR',fontName='Arial-Bold',fontSize=14,leading=19,spaceBefore=18,spaceAfter=10,keepWithNext=True,textColor=colors.HexColor('#003d5c')))
styles.add(ParagraphStyle(name='CellTR',fontName='Arial',fontSize=7.5,leading=10.6,spaceAfter=0,wordWrap='LTR'))
styles.add(ParagraphStyle(name='HeadCellTR',parent=styles['CellTR'],fontName='Arial-Bold',textColor=colors.white))
styles.add(ParagraphStyle(name='CoverTR',fontName='Arial-Bold',fontSize=31,leading=39,textColor=colors.HexColor('#003d5c'),spaceAfter=24))
styles.add(ParagraphStyle(name='SubTR',fontName='Arial',fontSize=14,leading=21,textColor=colors.HexColor('#425466'),spaceAfter=16))
story=[Spacer(1,75),Paragraph('Konsrücü',styles['CoverTR']),Paragraph('Ürün ve organik büyüme<br/>fizibilitesi',styles['CoverTR']),Paragraph('Ofislex / Robolex karşılaştırması<br/>27 Eylül 2026',styles['SubTR']),Spacer(1,32),Paragraph('Önerilen başlangıç: sigorta rücu ve icra büroları',styles['H3TR']),Paragraph('10-16 hafta planlama bandı<br/>5 ücretli pilotla talep doğrulama<br/>Temel varsayımlarla 46 büroda başabaş',styles['SubTR']),Spacer(1,24),Paragraph('Süre ve finans rakamları planlama varsayımıdır. Canlı ürün doğruluğu veya gelir garantisi içermez.',styles['BodyTR']),PageBreak()]
WIDTH=A4[0]-84
for kind,value in BLOCKS:
    if kind=='h1': continue
    if kind=='table':
        n=len(value[0]); weights={3:[.24,.38,.38],4:[.20,.30,.32,.18],5:[.24,.19,.19,.19,.19],6:[.22,.15,.15,.15,.15,.18],7:[.16,.09,.15,.15,.15,.15,.15]}.get(n,[1/n]*n)
        data=[[Paragraph(inline(cell,True),styles['HeadCellTR' if i==0 else 'CellTR']) for cell in row] for i,row in enumerate(value)]
        table=Table(data,colWidths=[WIDTH*w for w in weights],repeatRows=1,hAlign='LEFT')
        table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#003d5c')),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#cfdae2')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f2f6f8')]),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
        story.extend([table,Spacer(1,12)])
    elif kind=='h2':
        if value == 'Kaynakça': story.append(PageBreak())
        story.append(Paragraph(inline(value,True),styles['H2TR']))
    elif kind=='h3': story.append(Paragraph(inline(value,True),styles['H3TR']))
    else: story.append(Paragraph(inline(value,True),styles['BodyTR']))

def furniture(c,d):
    c.saveState(); c.setFont('Arial',8); c.setFillColor(colors.HexColor('#607688'))
    if d.page>1:
        c.drawString(42,A4[1]-28,'KONSRÜCÜ / ÜRÜN VE BÜYÜME FİZİBİLİTESİ')
        c.line(42,A4[1]-34,A4[0]-42,A4[1]-34)
    c.drawString(42,25,'27.09.2026 • Karar amaçlı araştırma');c.drawRightString(A4[0]-42,25,str(d.page));c.restoreState()
doc=SimpleDocTemplate(str(BASE/'fizibilite.pdf'),pagesize=A4,leftMargin=42,rightMargin=42,topMargin=48,bottomMargin=44,title='Konsrücü - Ofislex / Robolex Fizibilitesi',author='Konsrücü araştırma')
doc.build(story,onFirstPage=furniture,onLaterPages=furniture)

# Adapt only section labels for validators written for English reports.
validation=TEXT
for a,b in {'## Yönetici özeti':'## Executive Summary','## Kapsam ve yöntem':'## Introduction','## Ana analiz':'## Main Analysis','## Bulguların birlikte anlamı':'## Synthesis','## Sınırlamalar ve karşı kanıtlar':'## Limitations - Counterevidence Register','## Önerilen 90 günlük program':'## Recommendations','## Kaynakça':'## Bibliography','## Yöntem eki':'## Methodology'}.items(): validation=validation.replace(a,b)
(BASE/'raw'/'validation-copy.md').write_text(validation,encoding='utf-8')

vendor=json.loads((BASE/'ofislex-kaynaklar.json').read_text(encoding='utf-8'))['records']
ev=[]
for s in SOURCES:
    match=next((x for x in vendor if x['url']==s['url']),None)
    row={'source_id':s['source_id'],'date':'2026-09-27','url':s['url'],'status':'vendor_claim' if s['type'].startswith('vendor') else 'official_statement'}
    if match: row.update(quote=match['quote'],claim=match['claim'],locator='Resmi sayfa; ayrıntılı inceleme ve kaynak kaydı')
    ev.append(row)
extra={13:('206.678','Tablo TOPLAM satırı; 31.12.2025 kayıtlı avukat sayısı.'),14:('Sigorta Rücu','Resmi alan adına ait indekslenmiş modül menüsü; canlı özellik doğrulanmadı.'),15:('icra tek Türkiye Barolar Birliği tarafından avukatlar için özel olarak hazırlanmış bir online icra takip sistemidir.','Tanıtım; eski fiyat rakamı kullanılmadı.'),16:('13 Mayıs 2026','Resmi e-imza duyurusu, devreye alınma tarihi.'),17:('uygun güvence sağlama yöntemi','Yurt dışına aktarım düzenlemeleri, standart sözleşme ve bağlayıcı şirket kuralları.'),18:('insan denetimi ve veri güvenliği','TBB tavsiye rehberi duyurusu; taslak ve özetlerde insan denetimi.'),19:('first-hand expertise','Helpful content, people-first soruları.'),20:('9.500 ₺ / ay + KDV','Fiyat sayfası Solo; diğer planlar 15.000 ve 23.000 TL.'),21:('without adding value for users','Üretken AI ile ölçekli içerik spam riski.')}
for row in ev:
    n=int(row['source_id'][1:])
    if n in extra: row.update(quote=extra[n][0],claim=extra[n][1],locator=extra[n][1])
(BASE/'evidence.jsonl').write_text('\n'.join(json.dumps(x,ensure_ascii=False) for x in ev)+'\n',encoding='utf-8')
claims=[]
for row in ev: claims.append({'claim_id':'C'+row['source_id'][1:],'claim':row.get('claim'),'source_ids':[row['source_id']],'support_status':row['status'],'independent_validation':False if row['status']=='vendor_claim' else None})
claims.extend([{'claim_id':'K01','claim':'Büro/müvekkil ayrımı gerekli; mevcut tenant anlamları çakışıyor.','source_ids':['local:schema.prisma','local:app/kayit/actions.ts'],'support_status':'static_code_observation','locator':'konsrucu-teknik-inceleme.md bulgu 1-3'}, {'claim_id':'K02','claim':'UYAP evrak isteği ilk sayfaya sınırlı.','source_ids':['local:extension/content.js:588'],'support_status':'static_code_observation'}, {'claim_id':'K03','claim':'Hugo action indirme değil çekildi işaretlemesi.','source_ids':['local:app/(app)/atanan-dosyalar/actions.ts'],'support_status':'static_code_observation'}, {'claim_id':'K04','claim':'AI özellikleri kodda var; canlı açık oldukları doğrulanmadı.','source_ids':['local:lib/ai/bayrak.ts','local:lib/konsrucu/dilekce-v2/bayrak.ts'],'support_status':'static_code_observation'}, {'claim_id':'K05','claim':'Mevcut fiyat 2250/5500 TL; havale ve elle aktivasyon.','source_ids':['local:app/(app)/abonelik/page.tsx'],'support_status':'static_code_observation'}, {'claim_id':'A01','claim':'Odaklı sürüm 24-36 kişi-hafta / 10-16 takvim haftası.','support_status':'planning_assumption_not_fact'}, {'claim_id':'A02','claim':'3.990 gelir, 900 değişken maliyet, 140.000 sabit gider ile başabaş 46 büro.','support_status':'computed_from_assumptions','formula':'ceil(140000/(3990-900))'}, {'claim_id':'A03','claim':'Beş ücretli pilot ve dört düzenli kullanıcı 90 günlük karar hedefidir.','support_status':'proposed_target_not_forecast'}])
(BASE/'claims.jsonl').write_text('\n'.join(json.dumps(x,ensure_ascii=False) for x in claims)+'\n',encoding='utf-8')
assert math.ceil(140000/(3990-900))==46
assert math.ceil(240000/(3990-900))==78
assert math.ceil(140000/(3990-1800))==64
assert math.ceil(140000/(3250-900))==60
assert 6*(140000-20*(3990-900))==469200
print(json.dumps({'word_count':len(TEXT.split()),'sources':len(SOURCES),'outputs':['fizibilite.md','fizibilite.html','fizibilite.pdf'],'arithmetic':'passed'},ensure_ascii=False))
