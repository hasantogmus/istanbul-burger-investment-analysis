import csv
import sys
import torch
from transformers import pipeline

# Akademik Referans: "savasy/bert-base-turkish-sentiment-cased"
# Bu model Türkçeye özgü eğitilmiş modern bir Transformer modelidir.
# MODEL_NAME = "savasy/bert-base-turkish-sentiment-cased" 
MODEL_NAME = "../fine_tuned_bert_v1" # Eğittiğimiz özel model

def init_model():
    print(f"Model yükleniyor: {MODEL_NAME}...")
    device = 0 if torch.cuda.is_available() else -1
    print(f"Kullanılan Cihaz: {'GPU' if device == 0 else 'CPU'}")
    
    # Sentiment Analysis Pipeline
    sentiment_analyzer = pipeline("sentiment-analysis", model=MODEL_NAME, tokenizer=MODEL_NAME, device=device)
    return sentiment_analyzer

def main():
    print("--- Akademik NLP Analiz Modülü (BERT) ---")
    
    try:
        classifier = init_model()
    except Exception as e:
        print(f"Model yükleme hatası: {e}")
        print("Lütfen 'pip install transformers torch' komutunu çalıştırdığınızdan emin olun.")
        return

    input_file = "../data/hamburgerciler.csv"
    output_file = "../data/bert_analiz_sonuclari.csv"
    
    # Hizmet odaklı anahtar kelimeler (Servis kalitesini ölçmek için)
    service_keywords = ["hizmet", "garson", "servis", "hız", "beklemek", "gelmedi", "soğuk", "ilgi", "güler yüz", "suratsız"]

    print(f"Veri işleniyor: {input_file}...")
    
    results = []
    
    try:
        with open(input_file, mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            data = list(reader)
            
            if not data:
                print("Veri bulunamadı.")
                return

            print(f"Toplam {len(data)} yorum analiz edilecek.")
            
            # Batch processing yapmak hız açısından daha iyidir ama şimdilik döngü ile yapalım, ilerlemenin görünmesi için.
            for i, row in enumerate(data):
                text = row.get("Yorum Metni", "")
                
                label = "Nötr"
                score = 0.0
                
                if text and len(text.strip()) > 3:
                     # BERT Analizi
                    try:
                        # Truncation: Model sınırı (512 token) aşılırsa kes
                        prediction = classifier(text, truncation=True, max_length=512)[0]
                        
                        # Model çıktıları genellikle "positive" / "negative" şeklindedir
                        bert_label = prediction['label'].lower()
                        bert_score = prediction['score']
                        
                        if "positive" in bert_label or "label_2" in bert_label:
                            label = "Pozitif"
                            score = bert_score
                        elif "negative" in bert_label or "label_0" in bert_label:
                            label = "Negatif"
                            score = bert_score
                        elif "label_1" in bert_label:
                            label = "Nötr"
                            score = bert_score
                        elif "neutral" in bert_label:
                             label = "Nötr"
                             score = bert_score
                        else:
                            label = "Nötr"
                            score = bert_score
                            
                    except Exception as e:
                        print(f"Analiz hatası (Satır {i}): {e}")
                
                # Hizmet Tespiti (Rule-based + Semantic ilerde eklenebilir)
                text_lower = text.lower()
                is_service_related = any(kw in text_lower for kw in service_keywords)
                
                # --- LİTERATÜR KATKISI: MEMNUNİYETSİZLİK ENDEKSİ VERİSİ ---
                # Sadece negatif olması yetmez, hizmet kusuru varsa "Operasyonel Hata" olarak işaretlenir.
                is_operational_failure = (label == "Negatif" and is_service_related)

                row["Model_Tahmini"] = label
                row["Guven_Skoru"] = round(score, 4)
                row["Operasyonel_Hata_Mi"] = "EVET" if is_operational_failure else "HAYIR"
                
                results.append(row)
                
                if (i+1) % 10 == 0:
                    sys.stdout.write(f"\rİşlenen: {i+1}/{len(data)}")
                    sys.stdout.flush()

            print("\nAnaliz tamamlandı.")

    except FileNotFoundError:
        print("Dosya bulunamadı. Lütfen önce veri çekme işlemini yapın.")
        return

    # Kaydetme
    if results:
         # Restoran Bazlı İstatistikler (CSAT Benzeri)
        restaurant_stats = {}
        
        for row in results:
            name = row["Restoran Adı"]
            if name not in restaurant_stats:
                restaurant_stats[name] = {
                    "Total": 0, 
                    "Negative": 0, 
                    "Operational_Failures": 0, 
                    "District": row.get("İlçe", ""),
                    "Enlem": row.get("Enlem", ""),
                    "Boylam": row.get("Boylam", "")
                }
            
            restaurant_stats[name]["Total"] += 1
            if row["Model_Tahmini"] == "Negatif":
                restaurant_stats[name]["Negative"] += 1
            if row["Operasyonel_Hata_Mi"] == "EVET":
                restaurant_stats[name]["Operational_Failures"] += 1

        # Skor Hesaplama ve İlçe Şampiyonlarını Belirleme
        # Adım 1: Her restoranın puanını hesapla ve ilçe bazlı en yüksek puanı bul
        district_max_scores = {}
        for name, stats in restaurant_stats.items():
            total = stats["Total"]
            if total < 3: 
                stats["di_score"] = 0
                continue

            neg_ratio = stats["Negative"] / total
            ops_ratio = stats["Operational_Failures"] / total
            
            # MEMNUNİYETSİZLİK ENDEKSİ
            di_score = (neg_ratio * 0.4 + ops_ratio * 0.6) * 100
            stats["di_score"] = di_score

            # İlçe max skorunu güncelle
            district = stats["District"]
            if district not in district_max_scores:
                district_max_scores[district] = 0
            
            if di_score > district_max_scores[district]:
                district_max_scores[district] = di_score

        # Adım 2: Listeyi oluştur ve "YÜKSEK" risklileri seç
        summary_data = []
        for name, stats in restaurant_stats.items():
            total = stats["Total"]
            if total < 3: continue 

            score = stats.get("di_score", 0)
            district = stats["District"]
            
            # Kural 1: Eşik değeri 25'i geçerse YÜKSEK (Top %20 - En Riskli Grup)
            # Kural 2: Kendi ilçesinin en kötüsü (en yüksek puanlısı) ise YÜKSEK (Fırsat Noktası)
            is_high_risk = False
            
            if score > 25:
                is_high_risk = True
            elif score > 0 and score == district_max_scores.get(district, 0):
                is_high_risk = True # İlçe birincisi (kötü anlamda)
            
            summary_data.append({
                "Restoran": name,
                "İlçe": district,
                "Enlem": stats["Enlem"],
                "Boylam": stats["Boylam"],
                "Toplam Yorum": total,
                "Memnuniyetsizlik_Endeksi": round(score, 2),
                "Risk_Durumu": "YÜKSEK" if is_high_risk else "NORMAL"
            })
        # Detaylı Dosya
        with open(output_file, mode='w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=results[0].keys())
            writer.writeheader()
            writer.writerows(results)
            
        # Özet Dosya
        with open("../data/akademik_ozet.csv", mode='w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=["Restoran", "İlçe", "Enlem", "Boylam", "Toplam Yorum", "Memnuniyetsizlik_Endeksi", "Risk_Durumu"])
            writer.writeheader()
            writer.writerows(summary_data)
            
        print(f"Sonuçlar '{output_file}' ve 'akademik_ozet.csv' dosyalarına kaydedildi.")

if __name__ == "__main__":
    main()
