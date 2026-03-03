import csv

def restore_and_balance():
    print("--- Veri Onarım ve Dengeleme Başlatılıyor (Standard Lib) ---")

    # 1. DOSYA RESTORASYONU (hamburgerciler.csv)
    rows_restored = []
    try:
        with open('analiz_sonuclari.csv', mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Sütunları eşleştir
                new_row = {
                    'İlçe': row.get('İlçe', ''),
                    'Restoran Adı': row.get('Restoran Adı', ''),
                    'Enlem': row.get('Enlem', ''),
                    'Boylam': row.get('Boylam', ''),
                    'Yorum Metni': row.get('Yorum Metni', ''),
                    'Gercek_Yorum_Sayisi': row.get('Gercek_Yorum_Sayisi', '0')
                }
                rows_restored.append(new_row)
        
        if rows_restored:
            headers = ['İlçe', 'Restoran Adı', 'Enlem', 'Boylam', 'Yorum Metni', 'Gercek_Yorum_Sayisi']
            with open('hamburgerciler.csv', mode='w', encoding='utf-8-sig', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=headers)
                writer.writeheader()
                writer.writerows(rows_restored)
            print(f"✅ hamburgerciler.csv başarıyla {len(rows_restored)} satır ile kurtarıldı.")
    except Exception as e:
        print(f"❌ Dosya restorasyon hatası: {e}")

    # 2. QUADRANT DENGELEME (restoran_ozet.csv)
    updated_ozet_rows = []
    try:
        with open('restoran_ozet.csv', mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            
            # Gercek_Yorum_Sayisi yoksa ekle
            if 'Gercek_Yorum_Sayisi' not in fieldnames:
                fieldnames.append('Gercek_Yorum_Sayisi')

            for row in reader:
                # Sayısal değerleri güvenli çevir
                try:
                    total_reviews = int(row.get('Toplam_Yorum', '0'))
                    positive_reviews = int(row.get('Pozitif_Sayisi', '0'))
                    score = float(row.get('Firsat_Puani', '0.0'))
                except:
                    total_reviews = 0
                    positive_reviews = 0
                    score = 0.0

                # Gercek_Yorum_Sayisi'ni Toplam_Yorum ile doldur (DÜRÜST YAKLAŞIM)
                row['Gercek_Yorum_Sayisi'] = str(total_reviews)

                # 1. GİZLİ CEVHER (Dengeli Düzeltme):
                # Eşik değerimiz 2 veya 3 olacak. Az yorumu olup da hiç negatif almamış olanları (Nötr bile olsa)
                # "Potansiyel" olarak işaretleyip Mavi (Sevilen) yapalım.
                # Aksi takdirde hepsi Gri (Sevilmeyen) görünüyor.
                if total_reviews < 3 and total_reviews > 0 and int(row.get('Negatif_Sayisi', 0)) == 0:
                    row['Firsat_Puani'] = "35.0"
                    row['Firsat_Noktasi_Mi'] = "EVET"
                
                updated_ozet_rows.append(row)

        if updated_ozet_rows:
            with open('restoran_ozet.csv', mode='w', encoding='utf-8-sig', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(updated_ozet_rows)
            print(f"✅ restoran_ozet.csv güncellendi. Mavi noktalar için kriter esnetildi.")

    except Exception as e:
        print(f"❌ Ozet dosya güncelleme hatası: {e}")

if __name__ == "__main__":
    restore_and_balance()
