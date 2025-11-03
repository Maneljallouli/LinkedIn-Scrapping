import time
import traceback
from typing import Dict
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # À restreindre en prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

LINKEDIN_USERNAME = "jallouli.manel.44@gmail.com"
LINKEDIN_PASSWORD = "Manel_linkedin@@123"

def scrape_linkedin_profile(profile_url: str) -> Dict:
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # version stable du mode headless
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--disable-software-rasterizer")
    chrome_options.add_argument("--remote-debugging-port=9222")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-infobars")
    chrome_options.add_argument("--disable-browser-side-navigation")
    chrome_options.add_argument("--disable-features=VizDisplayCompositor")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    

    driver = webdriver.Chrome(options=chrome_options)

    try:
        driver.get("https://www.linkedin.com/login")
        wait = WebDriverWait(driver, 15)
        username_field = wait.until(EC.presence_of_element_located((By.ID, "username")))
        password_field = driver.find_element(By.ID, "password")
        username_field.send_keys(LINKEDIN_USERNAME)
        password_field.send_keys(LINKEDIN_PASSWORD)
        driver.find_element(By.XPATH, "//button[@type='submit']").click()

        wait.until(EC.any_of(
            EC.url_contains("feed"),
            EC.url_contains("/checkpoint/"),
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[aria-label='Rechercher']"))
        ))

        driver.get(profile_url)
        time.sleep(5)

        def scroll_to_end():
            last_height = driver.execute_script("return document.body.scrollHeight")
            for _ in range(30):
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1)
                new_height = driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break
                last_height = new_height

        scroll_to_end()

        def get_section_titles(title_text):
            try:
                section = driver.find_element(By.XPATH, f"//section[.//*[contains(text(), '{title_text}')]]")
                items = section.find_elements(By.XPATH, ".//li | .//div[@class='pvs-entity']")
                results = []
                for item in items:
                    try:
                        spans = item.find_elements(By.TAG_NAME, "span")
                        if len(spans) >= 2:
                            title = spans[0].text.strip()
                            company = spans[1].text.strip()
                            if title and company:
                                results.append(f"{title} @ {company}")
                            elif title:
                                results.append(title)
                    except:
                        continue
                return results if results else [f"No content found in {title_text}"]
            except NoSuchElementException:
                return [f"{title_text} section not found"]

        profile_data = {
            "about": get_section_titles("À propos"),
            "experience": get_section_titles("Expérience"),
            "education": get_section_titles("Formation"),
            "certifications": get_section_titles("Licences et certifications"),
            "skills": get_section_titles("Compétences"),
        }

        return profile_data
    except Exception as e:
        print("❌ Erreur complète :", traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Erreur scraping LinkedIn : {e}")
    finally:
        driver.quit()

@app.get("/scrape")
def scrape(contactId: str = Query(...), linkedin: str = Query(...)):
    profile_data = scrape_linkedin_profile(linkedin)
    return {
        "contact_id": contactId,
        "linkedin_profile": linkedin,
        "scraped_data": profile_data,
    }
