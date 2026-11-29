from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import time


url = "https://www.empik.com/krew-jak-blask-ksiezyca-morstabilini-andrea,p1792410194,ksiazka-p#DetailedData"


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    page = browser.new_page()

    page.goto(url)

    try:
        page.wait_for_selector("._icon_ig3b9_9", timeout=10000)
        print("zaladowano strone")
    except:
        print("Nie udalo sie zaladowac strony")


    time.sleep(5)
    html_content = page.content()

    

    soup = BeautifulSoup(html_content, "html.parser")
   

    tytul = soup.select_one('h1[data-ta="title"]').get_text()

    warianty = soup.select('[data-ta="variant-tile"]')

    th_EAN = soup.find("th", attrs={"data-ta": "attribute-name"},
                             string = lambda t: t and "EAN" in t)

    Ean = (th_EAN.find_next_sibling("td").get_text(strip=True) if th_EAN else None )

    print(len(warianty))
    if(len(warianty)==0):
            th_forma = soup.find(
            "th",
             attrs={"data-ta": "attribute-name"},
            string=lambda t: t and "Forma" in t,
            )
            war = (
            th_forma.find_next_sibling("td").get_text(strip=True) if th_forma else None
            )

            cena = soup.select_one('span[data-ta="price"]').get_text()

    else:
            for wariant in warianty:
                war = wariant.select_one('[data-ta="variant-tile-name"]').get_text()
                cena = wariant.select_one('[data-ta="variant-tile-price"]').get_text()

    print(tytul,Ean, war, cena)




    
    browser.close()