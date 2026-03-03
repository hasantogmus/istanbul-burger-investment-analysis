import pandas as pd
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

# 1. Veriyi Yükle
df = pd.read_csv("../data/hamburgerciler.csv")

# Sadece etiketlenmiş verileri al
df_labeled = df[df["Gercek_Etiket"].notna() & (df["Gercek_Etiket"] != "")].copy()

print(f"Toplam Etiketli Veri Sayısı: {len(df_labeled)}")

# 2. Modeli Yükle
model_path = "../fine_tuned_bert_v1"
print(f"Model yükleniyor: {model_path}...")
tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoModelForSequenceClassification.from_pretrained(model_path)

classifier = pipeline("sentiment-analysis", model=model, tokenizer=tokenizer)

# 3. Tahmin Yap
print("Tahminler yapılıyor...")
predictions = []
true_labels = []

# Etiket Haritası (Sizin eğitirken kullandığınız mantık)
label_map = {
    "Pozitif": 2, "Olumlu": 2,
    "Nötr": 1, "Notr": 1,
    "Negatif": 0, "Olumsuz": 0,
    "Karmaşık": 0, "Mixed": 0 # Karmaşık'ı Negatif kabul etmiştik
}

# Model Çıktı Haritası (LABEL_0 -> 0)
model_id_map = {
    "LABEL_0": 0, "NEGATIVE": 0,
    "LABEL_1": 1, "NEUTRAL": 1,
    "LABEL_2": 2, "POSITIVE": 2
}

for index, row in df_labeled.iterrows():
    text = row["Yorum Metni"]
    real_label_text = row["Gercek_Etiket"]
    
    # Gerçek etiketi sayıya çevir
    if real_label_text not in label_map:
        continue # Tanımsız etiket varsa atla
        
    true_label_id = label_map[real_label_text]
    
    # Model tahmini (512 token limitiyle)
    try:
        result = classifier(text, truncation=True, max_length=512)[0]
        pred_label_str = result['label'].upper()
        
        # Model çıktısını ID'ye çevir
        # Bazen model "LABEL_0" bazen "NEGATIVE" döndürebilir, hepsini kapsayalım
        pred_label_id = -1
        for form, pid in model_id_map.items():
            if form in pred_label_str:
                pred_label_id = pid
                break
        
        if pred_label_id != -1:
            predictions.append(pred_label_id)
            true_labels.append(true_label_id)
            
    except Exception as e:
        print(f"Hata (Satır {index}): {e}")

# 4. Raporlama
report_content = []
report_content.append("="*40)
report_content.append("📊 MODEL KARNESİ (PERFORMANS RAPORU)")
report_content.append("="*40)

acc = accuracy_score(true_labels, predictions)
report_content.append(f"Genel Doğruluk (Accuracy): %{acc*100:.2f}")

target_names = ["Negatif (Risk)", "Nötr", "Pozitif"]
report_content.append("\nDetaylı Sınıflandırma Raporu:")
report_content.append(classification_report(true_labels, predictions, target_names=target_names))

report_content.append("\nKarmaşıklık Matrisi (Confusion Matrix):")
cm = confusion_matrix(true_labels, predictions)
report_content.append(str(cm))

report_content.append("\n" + "="*40)

final_report = "\n".join(report_content)
print(final_report)

# Dosyaya kaydet
with open("../data/model_karnesi.txt", "w", encoding="utf-8") as f:
    f.write(final_report)

print("Rapor 'model_karnesi.txt' dosyasına kaydedildi.")
