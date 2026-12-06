from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import time




with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

    
        url = "https://www.empik.com/krol-smutek-hill-joe,p1710005367,ksiazka-p#DetailedData"

        page = browser.new_page()

        page.goto(url)

        try:
            page.wait_for_selector("._icon_ig3b9_9", timeout=10000)
            print("zaladowano strone")
        except:
            print("Nie udalo sie zaladowac strony")


        time.sleep(2)

        html_content = page.content()

        page.screenshot(path="co_widzi_empik_go.png", full_page=True)

        soup = BeautifulSoup(html_content, "html.parser")


        Empik_go = soup.select_one('[tabindex="0"]')

        print(len(Empik_go))

        if(Empik_go != None):
            el = soup.find(class_="Ego-module__tileTitle--WGrZA").get_text(strip=True)
            print(el)
        else:
             print("nie znaleziono elementu")



        browser.close()