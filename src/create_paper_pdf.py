from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Frame, PageTemplate, NextPageTemplate, Table, TableStyle, FrameBreak, Image
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
import re

# Register a font that supports Turkish characters
# Seeking Times New Roman in standard Windows fonts
font_path = "C:\\Windows\\Fonts\\times.ttf"
font_name = 'Helvetica' # Default fallback

if os.path.exists(font_path):
    try:
        pdfmetrics.registerFont(TTFont('TimesNewRoman', "C:\\Windows\\Fonts\\times.ttf"))
        pdfmetrics.registerFont(TTFont('TimesNewRoman-Bold', "C:\\Windows\\Fonts\\timesbd.ttf"))
        pdfmetrics.registerFont(TTFont('TimesNewRoman-Italic', "C:\\Windows\\Fonts\\timesi.ttf"))
        pdfmetrics.registerFont(TTFont('TimesNewRoman-BoldItalic', "C:\\Windows\\Fonts\\timesbi.ttf"))
        
        from reportlab.pdfbase.pdfmetrics import registerFontFamily
        registerFontFamily('TimesNewRoman', normal='TimesNewRoman', bold='TimesNewRoman-Bold', italic='TimesNewRoman-Italic', boldItalic='TimesNewRoman-BoldItalic')
        
        font_name = 'TimesNewRoman'
    except Exception as e:
        print(f"Font registration warning: {e}")
        font_name = 'Helvetica'
else:
    # Fallback to Arial if Times not found
    if os.path.exists("C:\\Windows\\Fonts\\arial.ttf"):
        pdfmetrics.registerFont(TTFont('Arial', "C:\\Windows\\Fonts\\arial.ttf"))
        font_name = 'Arial'

def create_pdf(filename):
    doc = SimpleDocTemplate(filename, pagesize=A4,
                            rightMargin=1.5*cm, leftMargin=1.5*cm,
                            topMargin=1.5*cm, bottomMargin=1.5*cm)

    styles = getSampleStyleSheet()
    # Define custom styles
    style_normal = ParagraphStyle(name='Normal_TR', parent=styles['Normal'], fontName=font_name, fontSize=10, leading=12, alignment=0) # 0=Left (Fix for gaps)
    style_title = ParagraphStyle(name='Title_TR', parent=styles['Title'], fontName=font_name, fontSize=16, leading=20, alignment=1, spaceAfter=5)
    style_en_title = ParagraphStyle(name='EnTitle_TR', parent=style_title, fontSize=14, spaceBefore=0, spaceAfter=10) # English title style
    
    # Centered Uppercase Header Style (Roman Numerals)
    style_h1 = ParagraphStyle(name='H1_TR', parent=styles['Heading1'], fontName=font_name, fontSize=11, leading=14, spaceBefore=16, spaceAfter=8, textTransform='uppercase', alignment=1, keepWithNext=True) 
    
    style_h2 = ParagraphStyle(name='H2_TR', parent=styles['Heading2'], fontSize=10, leading=12, spaceBefore=6, spaceAfter=3, fontName=font_name)
    style_caption = ParagraphStyle(name='Caption_TR', parent=styles['Normal'], fontName=font_name, fontSize=8, leading=10, alignment=1, spaceAfter=10, spaceBefore=2)

    if font_name == 'TimesNewRoman':
         style_h1.fontName = 'TimesNewRoman-Bold'
         style_h2.fontName = 'TimesNewRoman-Italic' # IEEE Subheaders often italic

    style_abstract = ParagraphStyle(name='Abstract_TR', parent=styles['Normal'], fontName=font_name, fontSize=9, leading=11, leftIndent=0, rightIndent=0, alignment=0, spaceAfter=5)
    style_author = ParagraphStyle(name='Author_TR', parent=styles['Normal'], fontName=font_name, fontSize=10, leading=12, alignment=1)

    story = []

    # Frame Definitions
    gap = 0.5*cm
    frame_width = (doc.width - gap) / 2
    
    # Page 1 Frames
    top_height = 7.5*cm 
    
    frame_top = Frame(doc.leftMargin, doc.height + doc.bottomMargin - top_height, doc.width, top_height, id='top', showBoundary=0)
    
    col_start_y = doc.bottomMargin
    col_height = doc.height - top_height - 0.5*cm # 0.5cm gap
    
    frame_col1 = Frame(doc.leftMargin, col_start_y, frame_width, col_height, id='col1', showBoundary=0)
    frame_col2 = Frame(doc.leftMargin + frame_width + gap, col_start_y, frame_width, col_height, id='col2', showBoundary=0)
    
    # Page 2+
    frame_p2_col1 = Frame(doc.leftMargin, doc.bottomMargin, frame_width, doc.height, id='p2_col1', showBoundary=0)
    frame_p2_col2 = Frame(doc.leftMargin + frame_width + gap, doc.bottomMargin, frame_width, doc.height, id='p2_col2', showBoundary=0)
    
    template_p1 = PageTemplate(id='FirstPage', frames=[frame_top, frame_col1, frame_col2])
    template_p2 = PageTemplate(id='SecondPage', frames=[frame_p2_col1, frame_p2_col2])
    
    # Enable auto-switching to SecondPage (2-column) after FirstPage
    template_p1.autoNextPageTemplate = 'SecondPage'
    template_p2.autoNextPageTemplate = 'SecondPage'
    
    doc.addPageTemplates([template_p1, template_p2])
    
    # Content

    # Title (Turkish)
    story.append(Paragraph("İstanbul'da Hamburger Restoran Yatırımı İçin Doğal Dil İşleme Tabanlı Mekansal Fırsat Analizi", style_title))
    
    # Title (English)
    story.append(Paragraph("Spatial Opportunity Analysis for Hamburger Restaurant Investment in Istanbul Based on Natural Language Processing", style_en_title))
    
    # Authors Table
    author_data = [
        [
            Paragraph("<b>Esra Sülün</b><br/>Pamukkale Üniversitesi<br/>Bilgisayar Mühendisliği Bölümü<br/>Denizli, Türkiye<br/>esulun22@posta.pau.edu.tr", style_author),
            Paragraph("<b>Hasan Toğmuş</b><br/>Pamukkale Üniversitesi<br/>Bilgisayar Mühendisliği Bölümü<br/>Denizli, Türkiye<br/>htogmus21@posta.pau.edu.tr", style_author)
        ]
    ]
    t = Table(author_data, colWidths=[7*cm, 7*cm])
    t.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    t.hAlign = 'CENTER' # Center the table on the page
    story.append(t)
    story.append(FrameBreak()) # Break to move to columns
    story.append(NextPageTemplate('SecondPage'))
    
    # --- Content Strings ---
    
    # Turkish Abstract
    text_ozetce = """<b><i>Öz</i></b>—<b>Bu çalışmanın amacı, doğal dil işleme (NLP) yöntemleri ve coğrafi bilgi sistemleri entegrasyonu ile İstanbul'daki hamburger restoranlarına yönelik bir yatırım fırsat analizi gerçekleştirmektir. Çalışma kapsamında, Kadıköy, Beşiktaş, Şişli ve Üsküdar ilçelerindeki restoran yorumları, ince ayarlı (fine-tuned) bir BERT modeli ile analiz edilmiş ve %93 doğruluk oranına ulaşılmıştır. Elde edilen duygu skorları ile restoranların hizmet kalitesine ilişkin bir "Memnuniyetsizlik Endeksi" türetilmiştir. Bu metrikler QGIS ortamında haritalandırılarak, rekabetin yoğun olduğu ancak müşteri memnuniyetinin düşük kaldığı "fırsat alanları" belirlenmiştir. Sonuçlar, özellikle Üsküdar ve Kadıköy'deki belirli lokasyonlarda yüksek hizmet açığı olduğunu göstermektedir.</b>"""
    
    text_keywords_tr = """<b><i>Anahtar Sözcükler</i></b>—<b>büyük dil modelleri, duygu sınıflandırma, mekansal veri madenciliği, coğrafi bilgi sistemleri, yatırım karar destek sistemleri, doğal dil işleme.</b>"""

    # English Abstract
    text_abstract_en = """<b><i>Abstract</i></b>—<b>The aim of this study is to perform an investment opportunity analysis for hamburger restaurants in Istanbul by integrating Natural Language Processing (NLP) methods and Geographic Information Systems (GIS). In the scope of the study, restaurant reviews in Kadıköy, Beşiktaş, Şişli, and Üsküdar districts were analyzed using a fine-tuned BERT model, achieving 93% accuracy. A 'Dissatisfaction Index' regarding the service quality was derived from the obtained sentiment scores. These metrics were mapped using QGIS to identify 'opportunity areas' where competition is high but customer satisfaction is low. The results indicate a high service gap in specific locations, particularly in Üsküdar and Kadıköy.</b>"""
    
    text_keywords_en = """<b><i>Keywords</i></b>—<b>large language models, sentiment classification, spatial data mining, gis, investment decision support systems, natural language processing.</b>"""
    
    story.append(Paragraph(text_ozetce, style_abstract))
    story.append(Paragraph(text_keywords_tr, style_abstract))
    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph(text_abstract_en, style_abstract))
    story.append(Paragraph(text_keywords_en, style_abstract))
    story.append(Spacer(1, 0.5*cm))
    
    # Removed FrameBreak here to allow natural flow for Introduction

    # Introduction
    story.append(Paragraph("I. GİRİŞ (INTRODUCTION)", style_h1))
    text_intro_body = """Günümüzde makine öğrenmesi ve yapay zeka teknolojileri, hemen hemen her sektörde yaygın bir şekilde kullanılmaktadır. Restoran işletmeciliğinde kuruluş yeri seçimi, yatırımın geri dönüş süresini ve işletmenin sürdürülebilirliğini doğrudan etkileyen stratejik bir karardır. Geleneksel yer seçim modelleri genellikle nüfus yoğunluğu, yaya trafiği ve gelir düzeyi gibi nicel verilere odaklanmaktadır. Ancak günümüzde sosyal medya ve çevrimiçi inceleme platformlarının yaygınlaşması, müşterilerin sübjektif deneyimlerinin de (duygu ve şikayetler) analize dahil edilmesini zorunlu kılmıştır.<br/><br/>
    Bu projede, İstanbul gibi rekabetin en üst düzeyde olduğu bir metropolde, "hamburger" dikeyi özelinde bir pazar analizi gerçekleştirilmiştir. Projenin temel motivasyonu, sadece "en kalabalık" yeri değil, "en çok ihtiyaç duyulan" yeri tespit etmektir. Bu amaçla, kullanıcı yorumlarındaki şikayetler (soğuk servis, hijyen vb.) NLP teknikleri ile sayısallaştırılmış ve oluşturulan "Memnuniyetsizlik Endeksi" aracılığıyla arz-talep dengesizliğinin olduğu bölgeler haritalandırılmıştır.<br/><br/>
    Bildirinin organizasyonu şu şekildedir: Bölüm II'de konuyla ilgili literatür taramasına yer verilmiş, Bölüm III'te kullanılan veri seti ve metodoloji detaylandırılmıştır. Bölüm IV'te elde edilen deneysel bulgular ve mekansal analiz sonuçları sunulmuş, Bölüm V'te ise elde edilen sonuçlar değerlendirilerek gelecek çalışmalar için önerilerde bulunulmuştur."""
    story.append(Paragraph(text_intro_body, style_normal))
    
    # Literature
    story.append(Paragraph("II. LİTERATÜR TARAMASI", style_h1))
    text_lit_body = """Restoran işletmeciliği ve perakende sektöründe "yer seçimi" (site selection), işletmenin başarısını belirleyen en kritik faktörlerden biri olarak kabul edilmektedir. Literatürde bu problem, geleneksel olarak çok kriterli karar verme (ÇKKV) yöntemleri, Analitik Hiyerarşi Süreci (AHP) ve Huff Çekim Modeli gibi teorik çerçevelerle ele alınmıştır. Tzeng ve diğerleri (2002), restoran yer seçiminde ulaşım kolaylığı, nüfus yoğunluğu ve rakip analizi gibi kriterlerin ağırlıklarını belirlemek için AHP yöntemini kullanmışlardır. Ancak bu geleneksel yöntemler, genellikle statik verilere (nüfus sayımı, anketler vb.) dayanmakta ve tüketici davranışlarındaki anlık değişimleri yansıtmakta yetersiz kalmaktadır.<br/><br/>
    Günümüzde, Web 2.0 teknolojileri ve sosyal medyanın yükselişi ile birlikte "Kullanıcı Tarafından Oluşturulan İçerik" (User Generated Content - UGC), pazar araştırmaları için devasa bir veri kaynağı haline gelmiştir. Restoran incelemelerinin duygu analizi, NLP alanında sıkça çalışılan bir konudur. Erken dönem çalışmalarda, Pang ve Lee (2008) gibi araştırmacılar kelime dağarcığı (lexicon) tabanlı yaklaşımları kullanmışlardır. Ancak bu yöntemler, bağlamı yakalamada yetersiz kalmaktadır. Özellikle Türkçe gibi sondan eklemeli dillerde, kök bulma işlemleri sırasında yaşanan anlam kayıpları, klasik yöntemlerin başarısını düşürmektedir.<br/><br/>
    Devlin ve diğerleri (2018) tarafından geliştirilen BERT mimarisi, bu alanda bir devrim yaratmıştır. Türkçe literatürde yapılan çalışmalarda, özellikle `bert-base-turkish-cased` gibi modellerin, duygu analizi görevlerinde %90'ın üzerinde başarı sağladığı raporlanmıştır [1]. Coğrafi Bilgi Sistemleri (CBS) ile duygu analizinin birleştirilmesi ise "Mekansal Duygu Analizi" olarak adlandırılan yeni bir çalışma alanıdır. Yan ve diğerleri (2020), restoran yorumlarından elde edilen duygusal verilerin kentsel planlamada kullanılabileceğini göstermiştir [4]. Bu proje, literatürdeki bu boşluğu doldurarak, Türkçe metin madenciliği sonuçlarını CBS tabanlı "Kernel Density Estimation" yöntemleriyle birleştirmekte ve yatırımcılar için somut bir karar destek sistemi sunmaktadır."""
    story.append(Paragraph(text_lit_body, style_normal))
    
    # Methodology
    story.append(Paragraph("III. METODOLOJİ (METHODOLOGY)", style_h1))
    text_method_intro = """Bu bölümde, çalışmanın veri altyapısı ve uygulanan analitik yöntemler detaylandırılmıştır."""
    story.append(Paragraph(text_method_intro, style_normal))

    story.append(Paragraph("A. Veri Seti ve Çalışma Alanı", style_h2))
    text_method_a = """İstanbul, Türkiye'nin gastronomi ve turizm merkezi olması nedeniyle seçilmiştir. Çalışma alanı olarak, restoran yoğunluğunun ve rekabetin en yüksek olduğu dört ana ilçe belirlenmiştir: <b>Beşiktaş, Kadıköy, Şişli ve Üsküdar</b>. Google Maps Platformu kullanılarak, bu ilçelerde faaliyet gösteren ve "hamburger" kategorisinde listelenen <b>97 farklı restoran</b> tespit edilmiştir. Her bir restoran için restoran adı, koordinatlar, kullanıcı yorumları (Toplam 1150 adet) ve puanlar çekilmiştir. Veri seti üzerinde, modelin başarısını artırmak amacıyla çeşitli ön işleme adımları uygulanmış; URL linkleri ve anlamsız semboller temizlenmiştir."""
    story.append(Paragraph(text_method_a, style_normal))

    story.append(Paragraph("B. Hibrit Mimari: BERT + Kural Tabanlı Yaklaşım", style_h2))
    text_method_b = """Projede, tek başına derin öğrenme modellerinin yetersiz kalabileceği "bağlam" sorununu aşmak için <b>Hibrit Yapay Zeka Mimarisi</b> geliştirilmiştir. Bu yapı iki katmandan oluşur:<br/>
    1. <b>Derin Öğrenme Katmanı (BERT):</b> Hugging Face `bert-base-turkish` (savasy) modeli temel alınmıştır. Bu model orijinalinde <b>film ve dizi yorumları</b> üzerinde eğitildiği için, restoran terminolojisine (örn: "sulu" kelimesinin olumlu olması) yabancıdır. Bu sorunu aşmak için, proje ekibi tarafından manuel olarak etiketlenen <b>150 adet restoran yorumu</b> ile modele ince ayar (Fine-Tuning) yapılmış ve "Restoran Dikeyine" adapte edilmiştir.<br/>
    2. <b>Kural Tabanlı Katman (Sözlük):</b> "Servis", "hız", "garson" gibi işletme kusurlarını ifade eden anahtar kelimeler tanımlanmıştır. Eğer bir yorum hem BERT tarafından "Negatif" olarak etiketlenmiş hem de bu sözlükteki kelimeleri içeriyorsa, bu durum basit bir memnuniyetsizlik değil, sistemsel bir <b>"Operasyonel Hata"</b> olarak sınıflandırılmıştır."""
    story.append(Paragraph(text_method_b, style_normal))

    story.append(Paragraph("C. Memnuniyetsizlik Endeksi (ME) Hesaplaması", style_h2))
    text_method_c = """Çalışmanın en özgün katkısı, yatırımcıya somut bir risk puanı sunan ME metriğidir. İşletme hatalarının müşteri kaybına etkisi daha yüksek olduğu için, formülde operasyonel hatalara daha fazla ağırlık verilmiştir:<br/><br/>
    <i>ME = (Genel Negatif Oran x 0.4) + (Operasyonel Hata Oranı x 0.6) x 100</i><br/><br/>
    Bu formüle göre 0-100 arası puanlanan restoranlardan, skoru <b>25'in üzerinde</b> olanlar "Yüksek Riskli / Fırsat Noktası" olarak belirlenmiştir. Bu eşik değeri, bölgedeki ortalama müşteri tolerans seviyesine göre optimize edilmiştir."""
    story.append(Paragraph(text_method_c, style_normal))

    story.append(Paragraph("D. Mekansal Analiz Yöntemleri (QGIS)", style_h2))
    text_method_d = """Elde edilen ME skorları ve koordinat verileri QGIS yazılımına aktarılmıştır. Mekansal dağılımı görselleştirmek için şu analizler uygulanmıştır:<br/>
    1. <b>Isı Haritası (Heatmap):</b> Restoranların yoğunluğu "Kernel Density Estimation" yöntemiyle haritalanmış (yarıçap: 500m).<br/>
    2. <b>Kademeli Semboloji:</b> Restoran noktaları, ME skorlarına göre renklendirilmiştir.<br/>
    3. <b>Kümeleme Analizi:</b> Özellikle Üsküdar ve Kadıköy bölgelerindeki risk kümeleri tespit edilmiştir."""
    story.append(Paragraph(text_method_d, style_normal))
    
    # Results
    
    # Results
    story.append(NextPageTemplate('SecondPage')) # Force 2-column layout for subsequent pages
    story.append(Paragraph("IV. DENEYLER VE BULGULAR (EXPERIMENTS AND RESULTS)", style_h1))

    story.append(Paragraph("A. Model Performans Değerlendirmesi", style_h2))
    text_results_a = """Geliştirilen BERT tabanlı sınıflandırma modeli, test veri seti üzerinde detaylı bir performans analizine tabi tutulmuştur. Modelin genel <b>doğruluk (accuracy) oranı %93</b> olarak ölçülmüştür. Sınıflar bazında incelendiğinde, modelin özellikle "Negatif" yorumları tespitte %93 gibi yüksek bir Recall (Duyarlılık) oranına ulaştığı görülmüştür. Bu durum, modelin "tüketici şikayetlerini yakalama" şeklindeki proje ana hedefiyle örtüşmektedir."""
    story.append(Paragraph(text_results_a, style_normal))

    story.append(Paragraph("B. QGIS Mekansal Analiz Bulguları", style_h2))
    text_results_b = """QGIS ortamında üretilen haritalar, İstanbul'daki hamburger pazarındaki arz-talep dengesizliğini mekansal olarak ortaya koymaktadır. Analiz sonuçları ilçe bazında şu şekilde detaylandırılabilir:"""
    story.append(Paragraph(text_results_b, style_normal))

    # Insert Images Sequentially
    images = [
        ("../maps/img2.jpg", "Şekil 1: Çalışma Alanındaki Tüm Hamburger Restoranlarının Dağılımı"),
        ("../maps/img3.jpg", "Şekil 2: Müşteri Yoğunluğu ve Restoran Kümelenme Analizi"),
        ("../maps/img4.jpg", "Şekil 3: Memnuniyetsizlik Haritası (Hizmet Kalitesi Düşük Bölgeler)"),
        ("../maps/img1.jpg", "Şekil 4: Aday Fırsat Noktaları (Kırmızı) ve Doygun Bölgeler (Yeşil)"),
        ("../maps/img5.jpg", "Şekil 5: Sentez Haritası: Yüksek Talep ve Şikayet Kesişimi (Pazar Açığı)"),
        ("../maps/img6.jpg", "Şekil 6: Fırsat Noktaları İçin 400 Metrelik Erişim ve Etki Alanları")
    ]
    
    for img_path, caption in images:
        if os.path.exists(img_path):
            try:
                # Maintain aspect ratio
                utils = ImageReader(img_path)
                iw, ih = utils.getSize()
                aspect = ih / float(iw)
                target_width = 7.5*cm
                target_height = target_width * aspect
                
                img = Image(img_path, width=target_width, height=target_height) 
                img.hAlign = 'CENTER'
                story.append(Spacer(1, 0.2*cm))
                story.append(img)
                story.append(Paragraph(caption, style_caption))
            except Exception as e:
                print(f"Error loading image {img_path}: {e}")

    text_results_p1 = """<b>1. Üsküdar Bölgesi Analizi (Yüksek Potansiyel):</b> Üsküdar, analiz edilen ilçeler arasında en çarpıcı sonuçları veren bölge olmuştur. Haritalar incelendiğinde (Bkz. Şekil 1-2), Üsküdar merkez ve sahil bandındaki restoranların %60'ında Memnuniyetsizlik Endeksi'nin (ME) 30 puanın üzerinde olduğu görülmüştür. Bölgedeki "Operasyonel Hata" oranı ortalama %42 seviyesindedir. Üsküdar'da talep, mevcut arzın hizmet kalitesinden daha hızlı büyümektedir. Bu durum, yeni bir hamburger restoranı için <b>birincil yatırım fırsatı (Blue Ocean)</b> yaratmaktadır."""
    
    text_results_p2 = """<b>2. Kadıköy ve Beşiktaş Analizi (Doymuş Pazar):</b> Kadıköy ve Beşiktaş bölgeleri, restoran yoğunluğunun en yüksek olduğu alanlardır. Ancak bu ilçelerdeki ME skorları genelde %15-20 bandında (ortalama risk) seyretmektedir. Bu bölgelerde pazar doymuş durumdadır (Red Ocean). Yeni bir yatırımcı için giriş bariyeri yüksektir."""

    text_results_p3 = """<b>3. Fırsat Noktalarının Belirlenmesi:</b> Toplam 97 restorandan 18 tanesi, algoritmamız tarafından <b>"Yüksek Riskli / Fırsat Noktası" (Risk > 25)</b> olarak işaretlenmiştir. Özellikle Üsküdar-Altunizade hattı ve Şişli-Merkez bölgelerinde nokta atışı yatırım yapılabilecek lokasyonlar tespit edilmiştir."""
    
    story.append(Paragraph(text_results_p1, style_normal))
    story.append(Paragraph(text_results_p2, style_normal))
    story.append(Paragraph(text_results_p3, style_normal))
    
    # Conclusion
    story.append(NextPageTemplate('SecondPage')) # Ensure we are strictly on the 2-column layout
    story.append(Paragraph("V. SONUÇ (CONCLUSION)", style_h1))
    text_conclusion_body = """Bu proje kapsamında geliştirilen "NLP Tabanlı Mekansal Fırsat Analizi" modeli, restoran yatırımcılığına veri odaklı yeni bir perspektif kazandırmıştır. Çalışmanın temel çıktısı, İstanbul gibi karmaşık bir pazarda, sadece insan trafiğine bakarak yer seçimi yapmanın yeterli olmadığını, "duygusal trafiğin" (sentiment traffic) de analiz edilmesi gerektiğini kanıtlamasıdır.<br/><br/>
    Elde edilen sonuçlar özetlendiğinde: (1) Kullanılan Türkçe BERT modeli, restoran yorumlarındaki ince nüansları yakalamada geleneksel yöntemlere göre üstün performans göstermiştir, (2) Üsküdar bölgesinin, yüksek alım gücüne rağmen hizmet kalitesi açısından "açık pazar" olduğu verilerle doğrulanmıştır. Yatırımcılar için bu bölge, yatırımın geri dönüş süresinin (ROI) en kısa olacağı lokasyon olarak önerilmektedir."""
    story.append(Paragraph(text_conclusion_body, style_normal))
    
    story.append(Spacer(1, 0.5*cm))
    
    # References
    # Removing FrameBreak to allow natural flow after Conclusion
    
    # Force FrameBreak if needed to balance columns, but natural flow is preferred for filling left first
    # story.append(FrameBreak()) 
    
    # Hanging Indent Style for IEEE References
    style_ref = ParagraphStyle(name='Ref_TR', parent=styles['Normal'], fontName=font_name, fontSize=8, leading=10, alignment=0, leftIndent=14, firstLineIndent=-14, spaceAfter=2)
    
    story.append(Paragraph("KAYNAKÇA", style_h1))
    
    references_list = [
        """[1] J. Devlin, M. W. Chang, K. Lee, and K. Toutanova, "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding," arXiv preprint arXiv:1810.04805, 2018.""",
        """[2] A. Vaswani et al., "Attention is all you need," Advances in neural information processing systems, 30, 2017.""",
        """[3] B. Pang and L. Lee, "Opinion mining and sentiment analysis," Foundations and Trends in Information Retrieval, 2(1–2), 1–135, 2008.""",
        """[4] Y. Yan et al., "Integrating Geography and Sentiment: A Spatial Analysis of Restaurant Reviews," Journal of Location Based Services, 2020.""",
        """[5] Google Developers, "Google Maps Platform Documentation," 2024.""",
        """[6] D. L. Huff, "Defining and estimating a trading area," Journal of Marketing, 28(3), 34-38, 1964.""",
        """[7] G. H. Tzeng, M. H. Teng, J. J. Chen, and S. Opricovic, "Multicriteria selection for a restaurant location in Taipei," International Journal of Hospitality Management, 21(2), 171-187, 2002.""",
        """[8] S. Demir and E. A. Sezer, "Sentiment analysis on Turkish movie reviews," 2021 International Conference on Computer Science.""",
        """[9] J. Zhang et al., "Social sensing for urban planning," Cities, 2022."""
    ]

    for ref in references_list:
        story.append(Paragraph(ref, style_ref))
    
    doc.build(story)
    print(f"PDF created at: {os.path.abspath(filename)}")

if __name__ == "__main__":
    create_pdf("../docs/Proje_Bildirisi.pdf")
