import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
from transformers import pipeline
import time

# --- SAYFA AYARLARI ---
st.set_page_config(
    page_title="Restoran Yatırım DSS",
    page_icon="🍔",
    layout="wide"
)

# --- MODEL YÜKLEME (CACHE) ---
@st.cache_resource
def load_model():
    # model_name = "savasy/bert-base-turkish-sentiment-cased"
    model_name = "../fine_tuned_bert_v1" # Özel eğitilmiş model
    return pipeline("sentiment-analysis", model=model_name, tokenizer=model_name)

# --- BAŞLIK VE GİRİŞ ---
st.title("🍔 Mekansal-Anlamsal Karar Destek Sistemi")
st.markdown("""
**Proje Amacı:** İstanbul'daki hamburger restoranlarına yapılan müşteri yorumlarını 
**BERT (Bidirectional Encoder Representations from Transformers)** modeli ile analiz ederek, 
hizmet kalitesinin düşük olduğu (yatırım fırsatı sunan) lokasyonları tespit etmektir.
""")

# --- SOL MENÜ ---
st.sidebar.header("🕹️ Kontrol Paneli")
page = st.sidebar.radio("Sayfa Seçiniz:", ["Genel Bakış", "Canlı NLP Testi", "Veri Analizi"])

if page == "Genel Bakış":
    st.header("📊 Proje Özeti")
    
    col1, col2, col3 = st.columns(3)
    
    # Burada statik veri yerine CSV'den okuyacağız ilerde
    try:
        df = pd.read_csv("../data/akademik_ozet.csv")
        total_restaurants = len(df)
        high_risk = len(df[df["Risk_Durumu"] == "YÜKSEK"])
        avg_score = df["Memnuniyetsizlik_Endeksi"].mean()
        
        col1.metric("Analiz Edilen Restoran", f"{total_restaurants}", help="İstanbul genelinde taranan ve NLP analizi yapılan toplam restoran sayısı.")
        col2.metric("Yüksek Fırsat (Riskli) Nokta", f"{high_risk}", help="Yatırım için en uygun görülen (memnuniyetsizliğin en yoğun olduğu) öncelikli restoranlar.")
        col3.metric("Ort. Memnuniyetsizlik Endeksi", f"{avg_score:.1f}", help="Tüm restoranların ortalama şikayet ve operasyonel hata puanı (0-100 arası).")

        # Model Başarım Metrikleri (Statik - Eğitimden gelen veriler)
        st.divider()
        st.subheader("🧪 Model Başarımı (Validasyon)")
        m1, m2, m3 = st.columns(3)
        m1.metric("Model Doğruluğu (Accuracy)", "%93.15", help="Modelin yorumları doğru sınıflandırma (Pozitif/Negatif/Nötr) başarısı.")
        m2.metric("Negatif Yakalama (Recall)", "%93.00", help="Gerçek sorunlu (Negatif) yorumları tespit etme başarısı.")
        m3.metric("Test Verisi Büyüklüğü", "146 Yorum", help="Modelin test edildiği elle etiketlenmiş veri kümesi.")
        
        st.subheader("📍 Yatırım Fırsat Haritası")
        st.info("Kırmızı noktalar: İlçe bazında memnuniyetsizliğin en yüksek olduğu kritik 'Fırsat' restoranlarını (Top %20) gösterir.")
        
        # Basit Harita (İstanbul odaklı)
        m = folium.Map(location=[41.0082, 28.9784], zoom_start=11)
        
        for index, row in df.iterrows():
            if pd.notna(row['Enlem']) and pd.notna(row['Boylam']):
                color = "red" if row['Risk_Durumu'] == "YÜKSEK" else "green"
                tooltip_text = f"{row['Restoran']} (Skor: {row['Memnuniyetsizlik_Endeksi']})"
                
                folium.CircleMarker(
                    location=[row['Enlem'], row['Boylam']],
                    radius=8 if color == "red" else 4,
                    color=color,
                    fill=True,
                    fill_color=color,
                    tooltip=tooltip_text
                ).add_to(m)

        st_folium(m, width=1200, height=500)
        
    except FileNotFoundError:
        st.warning("Henüz analiz sonuçları ('akademik_ozet.csv') bulunamadı. Lütfen önce analizi çalıştırın.")

elif page == "Canlı NLP Testi":
    # Custom Header Tasarımı
    st.markdown("""
        <div style='background-color: #262730; padding: 1.5rem; border-radius: 10px; border-left: 5px solid #ff4b4b; margin-bottom: 20px;'>
            <h2 style='margin:0; color: white;'>⚡ Gerçek Zamanlı BERT Analizi</h2>
            <p style='margin:0; color: #bbfcff; font-size: 0.9rem;'>Bu modül, doğal dil işleme modelimizin kapasitesini test etmeniz için tasarlanmıştır.</p>
        </div>
    """, unsafe_allow_html=True)
    
    # st.header("🧠 Transformer Modeli Test Simülasyonu") # Eski başlık kaldırıldı
    # st.markdown("Bu modül, geliştirdiğimiz sistemin anlık olarak metni nasıl analiz ettiğini kanıtlamak için tasarlanmıştır.")
    
    user_input = st.text_area("Müşteri Yorumu Giriniz:", "")
    
    if st.button("Analiz Et"):
        with st.spinner("BERT Modeli Çalışıyor..."):
            # Modeli yükle
            classifier = load_model()
            result = classifier(user_input)[0]
            
            label = result['label']
            score = result['score']
            
            # Sonuç Gösterimi
            st.divider()
            c1, c2 = st.columns(2)
            
            if "negative" in label.lower() or "label_0" in label.lower():
                c1.error(f"**Sonuç:** NEGATİF 😡")
            elif "neutral" in label.lower() or "label_1" in label.lower():
                c1.warning(f"**Sonuç:** NÖTR 😐")
            else:
                c1.success(f"**Sonuç:** POZİTİF 😊")
                
            c2.info(f"**Güven Skoru:** %{score*100:.2f}")
            
            # st.json(result) # Raw çıktı gizlendi

elif page == "Veri Analizi":
    st.header("📈 Detaylı Veri İnceleme")
    try:
        df = pd.read_csv("../data/bert_analiz_sonuclari.csv")
        
        district_filter = st.sidebar.multiselect("İlçe Filtrele", df["İlçe"].unique())
        if district_filter:
            df = df[df["İlçe"].isin(district_filter)]
            
        st.dataframe(df)
        
        csv = df.to_csv().encode('utf-8')
        st.download_button("Sonuçları İndir (CSV)", csv, "analiz_sonuclari.csv", "text/csv")
        
    except Exception as e:
         st.error("Veri dosyası yüklenemedi. Analiz tamamlandı mı?")



st.sidebar.markdown("---")
st.sidebar.caption("Geliştiriciler: Hasan & Esra")
