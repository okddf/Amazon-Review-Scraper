from datetime import datetime
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support import expected_conditions as EC
import time
import os
from dotenv import load_dotenv

load_dotenv()

AMAZON_EMAIL = os.getenv("EMAIL")
AMAZON_PASSWORD = os.getenv("PASS")

def handle_login_if_required():
    """Check if login is required and perform login if needed"""
    if "signin" in driver.current_url.lower():
        print("Login required - performing login...")
        
        email_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "ap_email_login"))
        )
        email_field.send_keys(AMAZON_EMAIL)
        
        continue_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CLASS_NAME, "a-button-input"))
        )
        continue_button.click()
        
        password_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "ap_password"))
        )
        password_field.send_keys(AMAZON_PASSWORD)
        
        signin_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "signInSubmit"))
        )
        signin_button.click()
        
        WebDriverWait(driver, 10).until(
            lambda d: "signin" not in d.current_url.lower()
        )
        print("Login successful")

def get_reviews(media):
    while True:
        review_elements = driver.find_elements(By.CSS_SELECTOR, "li[data-hook='review']")
        for review_element in review_elements:
            try:
                id = review_element.get_attribute("id")

                rating = review_element.find_element(
                    By.CSS_SELECTOR, "i[data-hook='review-star-rating'] span.a-icon-alt"
                ).get_attribute("textContent")
                
                rating_value = rating.split()[0]


                date = review_element.find_element(
                    By.CSS_SELECTOR, "span[data-hook='review-date']"
                ).text.replace("Reviewed in", "").strip()[21:]

                body = review_element.find_element(
                    By.CSS_SELECTOR, "span[data-hook='review-body'] span"
                ).text

                image_containers = review_element.find_elements(
                    By.CSS_SELECTOR, "span[data-action='a-modal']"
                )
                
                if len(image_containers) > 0 and not media:
                    continue
                image_links = []
                for container in image_containers:
                    img_tag = container.find_element(By.CSS_SELECTOR, "img.review-image-tile")
                    img_src = img_tag.get_attribute("src")
                    img_src = img_src[:-7] + "L1600_.jpg"
                    image_links.append(img_src)

                reviews.append({
                    "rating": int(float(rating_value)),
                    "date": datetime.strptime(date, "%B %d, %Y").strftime("%Y-%m-%d"),
                    "body": body,
                    "images": image_links
                })
            except Exception as e:
                print("Error extracting review:", e)
            
        print("Next Page")
        time.sleep(2)
        try:
            next_page = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "li.a-last a"))
            )
            next_page.click()
            time.sleep(3)
        except Exception as e:
            print("Error extracting review:", e)
            print("No more pages. Exiting loop.")
            break



options = webdriver.ChromeOptions()
options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

driver.get("https://www.amazon.com/dp/B0C4JTVBBH")

review_link = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "a[data-hook='see-all-reviews-link-foot']"))
        ).get_attribute("href")

driver.get(review_link) 
handle_login_if_required()
a = input()
star_filter = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.ID, "star-count-dropdown"))
)
select = Select(star_filter)
select.select_by_value("five_star")

time.sleep(2)

media_filter = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.ID, "media-type-dropdown"))
)
media_select = Select(media_filter)
media_select.select_by_value("media_reviews_only")
time.sleep(5)
reviews = []
get_reviews(True)

media_select.select_by_value("all_contents")
time.sleep(5)
get_reviews(False)

select.select_by_value("four_star")
time.sleep(5)
get_reviews(False)

media_select.select_by_value("media_reviews_only")
time.sleep(5)
get_reviews(True)

df = pd.DataFrame(reviews)
print(df)
a = input()
df.to_csv("amazon_reviews.csv", index=False, encoding='utf-8-sig')
print("Saved reviews to amazon_reviews.csv")