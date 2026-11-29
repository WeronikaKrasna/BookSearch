from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import time

url = "https://www.swiatksiazki.pl/obca-7651664-ksiazka.html" 

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto(url)
    page.screenshot(path="co_widzi_playwright.png", full_page=True)

    try:
        page.wait_for_selector(".ProductActions-Title", timeout=10000)
        print("Elementy załadowane pomyślnie!")
    except:
        print("Minął czas oczekiwania, element nie pojawił się na stronie.")


#nastepna strona html?p=n   n-numer strony
    html_content = page.content()
    soup_2 = BeautifulSoup(html_content, "html.parser")

    price = soup_2.find("span", class_="ProductPrice-PriceValue", content=True).get_text()

    #price = price_surowa.get("content")

    tytul = soup_2.find("h1", class_="ProductActions-Title").get_text()

    isbn = soup_2.find("span", class_="ProductActions-AttributeValue AttributeValueEan").get_text()

    typ_w = None
    wariant_ostateczny = None
    price_w = None
    cena = None
    

    inne_wydania = soup_2.find("div", class_="Collapse")

    if(inne_wydania != []):
        warianty = inne_wydania.find_all("article", class_="ExpandableContent")
        

        for w in warianty:
            wydania = w.find_all("div", class_="Collapse-CollapseContentContainer")          
            if wydania != []:              
                for wyd in wydania:
                    i=0
                    wariant = w.find("div", class_="ExpandableContent-Heading").get_text()+" "+wyd.find_all("span", class_="Collapse-CollapseText")[i].get_text()
                    cena = wyd.find_all("span", class_="Collapse-CollapseText")[i+1].get_text()
                    print(tytul, cena, isbn, wariant)
            else:
                wariant = w.find("div", class_="ExpandableContent-Heading").get_text()
                cena = w.find("span", class_="ExpandableContent-HeadingValue").get_text()
                print(tytul, cena, isbn, wariant)
                
           
        

    wariant = "Ksiazka Twarda okladka"
    print(tytul, price, isbn, wariant)












    browser.close()