import csv
import time
import random
import re
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def get_coordinates(driver, url):
    # URL'den koordinat çekme
    try:
        match = re.search(r'@([-0-9.]+),([-0-9.]+)', url)
        if match:
            return float(match.group(1)), float(match.group(2))
        
        match = re.search(r'!3d([-0-9.]+)!4d([-0-9.]+)', url)
        if match:
            return float(match.group(1)), float(match.group(2))
            
    except Exception:
        pass
    return 0.0, 0.0

def scrape_district(driver, district_name, writer, limit=40):
    print(f"\n--- {district_name} Taranıyor ---")
    
    try:
        driver.get("https://www.google.com/maps")
        time.sleep(random.uniform(3, 5))
        
        # Arama
        search_box = driver.find_element(By.ID, "searchboxinput")
        search_box.clear()
        search_box.send_keys(f"{district_name} Hamburger")
        time.sleep(1)
        search_box.send_keys(Keys.ENTER)
        
        time.sleep(random.uniform(5, 7))
        
        # Scroll işlemi (Daha fazla sonuç için)
        try:
            scrollable_div = driver.find_element(By.CSS_SELECTOR, 'div[role="feed"]')
            for _ in range(5):
                driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", scrollable_div)
                time.sleep(random.uniform(2, 3))
        except:
            print("Scroll alanı bulunamadı, mevcut sonuçlarla devam ediliyor.")

        # Linkleri topla
        links = driver.find_elements(By.CSS_SELECTOR, 'a')
        restaurant_urls = []
        for link in links:
            href = link.get_attribute("href")
            if href and "/maps/place/" in href:
                restaurant_urls.append(href)
        
        # Benzersiz linkler
        restaurant_urls = list(dict.fromkeys(restaurant_urls))[:limit]
        print(f"{len(restaurant_urls)} restoran bulundu.")
        
        total_scraped = 0
        
        for url in restaurant_urls:
            try:
                driver.get(url)
                time.sleep(random.uniform(3, 6))
                
                # İsim
                try:
                    name = driver.find_element(By.TAG_NAME, "h1").text
                except:
                    continue
                    
                # Filtreleme
                name_lower = name.lower()
                invalid_keywords = ["çiğköfte", "cigkofte", "pide", "lahmacun", "kebap", "tantuni", "kokoreç", "sushi", "balık", "tavuk pilav", "starbucks", "kahve"]
                if any(kw in name_lower for kw in invalid_keywords):
                    continue

                # Koordinat
                lat, lng = get_coordinates(driver, driver.current_url)
                
                # Yorumlar Sekmesi
                try:
                    buttons = driver.find_elements(By.TAG_NAME, "button")
                    review_btn = None
                    total_reviews = 0
                    
                    for btn in buttons:
                        aria_label = btn.get_attribute("aria-label")
                        if aria_label and "yorum" in aria_label.lower():
                            review_btn = btn
                            # Yorum sayısını al
                            nums = re.findall(r'\d+', aria_label.replace('.', '').replace(',', ''))
                            if nums:
                                total_reviews = int(nums[0])
                            break
                    
                    if review_btn:
                        review_btn.click()
                        time.sleep(random.uniform(3, 5))
                        
                        # Yorumları çek
                        review_elements = driver.find_elements(By.CLASS_NAME, "wiI7pd")
                        reviews_text = [r.text for r in review_elements[:15] if len(r.text) > 20] # Kısa yorumları atla
                        
                        if not reviews_text:
                            reviews_text = ["Yorum yok."]
                            
                        # CSV'ye yaz
                        for text in reviews_text:
                            writer.writerow({
                                "İlçe": district_name,
                                "Restoran Adı": name,
                                "Enlem": lat,
                                "Boylam": lng,
                                "Yorum Metni": text.replace("\n", " "),
                                "Gercek_Yorum_Sayisi": total_reviews
                            })
                        
                        total_scraped += 1
                        print(f"✅ {name} - {len(reviews_text)} yorum alındı.")
                        
                except Exception as e:
                    print(f"❌ {name} yorum hatası: {e}")
                    
            except Exception as e:
                print(f"Hata: {e}")
                
        print(f"--- {district_name}: {total_scraped} restoran tamamlandı ---")

    except Exception as e:
        print(f"Bölge hatası: {e}")

def main():
    print("🚀 Güçlendirilmiş Veri Kazıyıcı Başlatılıyor...")
    
    options = uc.ChromeOptions()
    options.add_argument("--lang=tr")
    driver = uc.Chrome(options=options)
    
    districts = ["Kadıköy", "Beşiktaş", "Şişli", "Üsküdar"]
    
    with open("../data/hamburgerciler.csv", mode='w', encoding='utf-8-sig', newline='') as f:
        fieldnames = ["İlçe", "Restoran Adı", "Enlem", "Boylam", "Yorum Metni", "Gercek_Yorum_Sayisi"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        try:
            for district in districts:
                scrape_district(driver, district, writer)
        finally:
            driver.quit()
            print("\n🏁 İşlem Tamamlandı!")

if __name__ == "__main__":
    main()
