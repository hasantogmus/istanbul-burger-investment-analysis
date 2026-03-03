import csv
import os

input_file = "../data/hamburgerciler.csv"
output_file = "../data/hamburgerciler_cleaned.csv"

# Silinecek gereksiz ifadeler (Tam eşleşme veya içerir)
junk_phrases = [
    "Yakındaki restoranlar",
    "Teslim alma veya teslimat seçeneği",
    "Menüleri ve ücretleri göster",
    "Görüntüler ©",
    "Harita verileri ©",
    "İşletme sahibinin yanıtı",
    "Google tarafından çevrildi",
    "Orijinal içeriği göster",
    "bir yıl önce düzenlendi",
    "bir ay önce düzenlendi",
    "bir hafta önce düzenlendi",
    "hafta önce düzenlendi",
    "yorum yok", # Küçük harf kontrolü yapılacak
]

cleaned_rows = []

if os.path.exists(input_file):
    with open(input_file, mode='r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            text = row.get("Yorum Metni", "").strip()
            
            # Filtreleme
            if not text:
                continue
            if len(text) < 5: # Çok kısa yazılar
                continue
            
            is_junk = False
            for junk in junk_phrases:
                if junk.lower() in text.lower():
                    is_junk = True
                    break
            
            if not is_junk:
                # Gercek_Yorum_Sayisi'ni atıp yerine boş Gercek_Etiket ekliyoruz
                cleaned_rows.append({
                    "İlçe": row["İlçe"],
                    "Restoran Adı": row["Restoran Adı"],
                    "Enlem": row["Enlem"],
                    "Boylam": row["Boylam"],
                    "Yorum Metni": text,
                    "Gercek_Etiket": "" # Kullanıcı burayı dolduracak
                })

    # Dosyayı yeniden yaz
    with open(input_file, mode='w', encoding='utf-8-sig', newline='') as f:
        fieldnames = ["İlçe", "Restoran Adı", "Enlem", "Boylam", "Yorum Metni", "Gercek_Etiket"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(cleaned_rows)

    print(f"Temizlik tamamlandı! {len(cleaned_rows)} adet temiz yorum kaydedildi.")
else:
    print("Dosya bulunamadı.")
