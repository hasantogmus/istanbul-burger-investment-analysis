from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments
from datasets import Dataset
import pandas as pd
import torch
import csv

# 1. Veri Hazırlığı
def load_and_prepare_data(file_path):
    print(f"📂 Veri okunuyor: {file_path}")
    
    # CSV'yi oku
    data = []
    with open(file_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            text = row.get('Yorum Metni', '').strip()
            label_text = row.get('Gercek_Etiket', '').strip() # Kullanıcının girdiği etiket
            
            # Sadece etiketi olanları al (Boş olanları atla)
            if label_text:
                # Etiketleri Sayıya Çevir (Mapping)
                label_id = -1
                if label_text in ["Pozitif", "Olumlu"]:
                    label_id = 2
                elif label_text in ["Nötr", "Notr"]:
                    label_id = 1
                elif label_text in ["Negatif", "Olumsuz"]:
                    label_id = 0
                elif label_text in ["Karmaşık", "Mixed"]:
                    label_id = 0 # Şimdilik Karmaşık'ı Negatif'e yakın (Dikkat Çekici) sayalım veya 1 (Nötr) yapabiliriz.
                                 # Hoca 4 sınıf istediyse modelin output layer'ını 4 yapacağız.
                                 # Mevcut model 3 sınıflı (0:Negatif, 1:Nötr, 2:Pozitif)
                                 # Karmaşık'ı aslında "Yatırım Riski" olduğu için NEGATİF (0) tarafına çekmek mantıklı.
                                 # Çünkü içinde "AMA" var, bir sorun var demektir.
                
                if label_id != -1 and text:
                    data.append({"text": text, "label": label_id})

    print(f"✅ Toplam {len(data)} adet etiketli veri bulundu.")
    return pd.DataFrame(data)

# 2. Model ve Tokenizer Yükle
model_name = "savasy/bert-base-turkish-sentiment-cased"
print(f"🤖 Model yükleniyor: {model_name}")
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=3, ignore_mismatched_sizes=True) # 3 sınıf: Neg, Nötr, Poz

# 3. Tokenize İşlemi
def tokenize_function(examples):
    return tokenizer(examples["text"], padding="max_length", truncation=True, max_length=128)

# Ana Akış
if __name__ == "__main__":
    import sys
    # Çıktıların anında görünmesi için
    sys.stdout.reconfigure(encoding='utf-8')
    
    df = load_and_prepare_data("../data/hamburgerciler.csv")
    
    if len(df) < 5:
        print("❌ HATA: Yeterli veri yok! En az 10-20 tane etiketleyin.")
    else:
        # Dataset objesine çevir
        dataset = Dataset.from_pandas(df)
        tokenized_datasets = dataset.map(tokenize_function, batched=True)

        # Eğitim %80, Test %20 ayıralım
        train_test = tokenized_datasets.train_test_split(test_size=0.2)
        
        print(f"📊 Eğitim Seti: {len(train_test['train'])} satır")
        print(f"📊 Test Seti: {len(train_test['test'])} satır")
        
        # Eğitim Argümanları
        training_args = TrainingArguments(
            output_dir="../yeni_model_cikti",
            eval_strategy="epoch", # Yeni versiyonlarda ismi değişti
            num_train_epochs=3, 
            per_device_train_batch_size=4, # CPU için düşürdük
            save_steps=500,
            save_total_limit=1,
            use_cpu=not torch.cuda.is_available(), # GPU yoksa CPU zorla
            logging_steps=5, # Sık logla
        )

        # Trainer Başlat
        trainer = Trainer(
            model=model,
            args=training_args,
            train_dataset=train_test["train"],
            eval_dataset=train_test["test"],
        )

        print("🚀 Eğitim Başlıyor... (Bu işlem bilsiyar hızına göre 5-10 dk sürebilir)")
        trainer.train()
        
        print("💾 Model Kaydediliyor...")
        model.save_pretrained("../fine_tuned_bert_v1")
        tokenizer.save_pretrained("../fine_tuned_bert_v1")
        print("🎉 İŞLEM TAMAM! Yeni modeliniz './fine_tuned_bert_v1' klasöründe hazır.")
