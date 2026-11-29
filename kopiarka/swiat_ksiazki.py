from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import time
import psycopg2
import re
import traceback


sql_query ='''INSERT INTO books("title", "isbn", "typ" ,"ksiegarnia","cena")
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (title, isbn, typ, ksiegarnia)
                DO UPDATE SET
                cena=EXCLUDED.cena
                '''

try:
    connection = psycopg2.connect(
        dbname="book_database",
        user="postgres",
        password="secretpassword",
        host="localhost",
        port="5432",
    )

    cursor = connection.cursor()
    with sync_playwright() as p:

        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for i in range(1,5):

            if(i==1):
                url = "https://www.swiatksiazki.pl/ksiazki/fantastyka-fantasy-87.html"
            else:
                url = "https://www.swiatksiazki.pl/ksiazki/fantastyka-fantasy-87.html?p="+str(i)

                
              
                page.goto(url)
                page.screenshot(path="co_widzi_playwright.png", full_page=True)

                try:
                    page.wait_for_selector(".CategoryPage-ProductListWrapper", timeout=10000)
                    print("Elementy załadowane pomyślnie!")
                except:
                    print("Minął czas oczekiwania, element nie pojawił się na stronie.")


            #nastepna strona html?p=n   n-numer strony
                html_content = page.content()
                soup = BeautifulSoup(html_content, "html.parser")

                #print(soup)


                links = soup.find_all("a", class_="ProductCard-Link", href=re.compile(r'-ksiazka.html$'))

                print(len(links))
                unikalne_linki = set()

                for link in links:
                    href = link["href"]
                    book_url = None

                    if href:
                        if(href.startswith('http')):
                            book_url = href
                        else:
                            book_url = "https://www.swiatksiazki.pl/"+href

                        unikalne_linki.add(book_url)

                for book in unikalne_linki:
                    page.goto(book)

                    time.sleep(2)
                    soup_2 = BeautifulSoup(page.content(), "html.parser")

                    price = soup_2.find("span", class_="ProductPrice-PriceValue", content=True).get_text()
                    cena_surowa = re.findall(r"[\d,\.]+", price)
                    price_str = "".join(cena_surowa).replace(",", ".")
                    price = float(price_str)

                #price = price_surowa.get("content")

                    tytul = soup_2.find("h1", class_="ProductActions-Title").get_text()

                    isbn = soup_2.find("span", class_="ProductActions-AttributeValue AttributeValueEan").get_text()

                    typ_w = None
                    wariant_ostateczny = None
                    price_w = None
                    cena = None
                

                    inne_wydania = soup_2.find("div", class_="Collapse")

                    if(inne_wydania != None):
                        warianty = inne_wydania.find_all("article", class_="ExpandableContent")
                    

                        for w in warianty:
                            wydania = w.find_all("div", class_="Collapse-CollapseContentContainer")          
                            if wydania != []:              
                                for wyd in wydania:
                                    i=0
                                    wariant = w.find("div", class_="ExpandableContent-Heading").get_text()+" "+wyd.find_all("span", class_="Collapse-CollapseText")[i].get_text()
                                    cena = wyd.find_all("span", class_="Collapse-CollapseText")[i+1].get_text()
                                    cena_surowa = re.findall(r"[\d,\.]+", cena)
                                    cena_str = "".join(cena_surowa).replace(",", ".")
                                    cena = float(cena_str)
                                    print(tytul, cena, isbn, wariant)
                                    cursor.execute(sql_query, (tytul, isbn, wariant, "SwiatKsiazki", cena))
                                    connection.commit()
                            else:
                                wariant = w.find("div", class_="ExpandableContent-Heading").get_text()
                                cena = w.find("span", class_="ExpandableContent-HeadingValue").get_text()
                                cena_surowa = re.findall(r"[\d,\.]+", cena)
                                cena_str = "".join(cena_surowa).replace(",", ".")
                                cena = float(cena_str)
                                print(tytul, cena, isbn, wariant)
                                cursor.execute(sql_query, (tytul, isbn, wariant, "SwiatKsiazki", cena))
                                connection.commit()
                    
                    

                    wariant = None
                    info = soup_2.find("div", class_="ProductActionsOne-AttrubitesWrapper")

                    kafelek = info.find_all("div", class_="ProductActions-AttributeWrapper")

                    for kaf in kafelek:
                        typ = kaf.find("span", class_="ProductActions-AttributeLabel").get_text()
                        if typ == "Typ okładki:":
                            wariant = kaf.find("span", class_="ProductActions-AttributeValue").get_text().capitalize()

                    
                    print(tytul, price, isbn, wariant)
                    cursor.execute(sql_query, (tytul, isbn, wariant, "SwiatKsiazki", price))
                    connection.commit()

        browser.close()
        cursor.close()
        connection.close()        
except Exception as error:
    print("Brak polaczenia z baza danych")
    print(error)
    traceback.print_exc()