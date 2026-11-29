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
        port="5432"
    )

    cursor = connection.cursor()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        for i in range(1,5):
                if i==0:
                    url = "https://www.empik.com/ksiazki/fantasy?searchCategory=317101&hideUnavailable=true&resultsPP=60&sort=popularityDesc"
                else:
                    licznik = (60*i)+1
                    url ="https://www.empik.com/ksiazki/fantasy?searchCategory=317101&hideUnavailable=true&start="+str(licznik)+"&resultsPP=60&sort=popularityDesc"



                    page = browser.new_page()

                    page.goto(url)

                    try:
                        page.wait_for_selector("._icon_ig3b9_9", timeout=10000)
                        print("zaladowano strone")
                    except:
                        print("Nie udalo sie zaladowac strony")

                    html_content = page.content()

                    soup = BeautifulSoup(html_content, "html.parser")

                    unikalne_linki = set()

                    products = soup.find_all("div", class_="search-list-item-hover")
                    book_url = None

                    
                    for prod in products:
                        link = prod.find("a", class_="boxLink ta-product-box-link", href=re.compile(r',ksiazka-p$'))
                        if link:
                            href = link.get("href")

                            if (href.startswith('http')):
                                book_url = href+"#DetailedData"
                            else:
                                book_url = "https://www.empik.com"+href+"#DetailedData"
                        unikalne_linki.add(book_url)

                    for link in unikalne_linki:
                        page.goto(link)
                        
                        #print(page.url)
                    
                        time.sleep(5)

                        war = None
                        cena = None
                        
                        html_content_2 = page.content()

                        soup_2 = BeautifulSoup(html_content_2, "html.parser")

                        tytul = soup_2.select_one('h1[data-ta="title"]').get_text()

                        warianty = soup_2.select('[data-ta="variant-tile"]')
                        
                        th_EAN = soup_2.find("th", attrs={"data-ta": "attribute-name"},
                                            string = lambda t: t and "EAN" in t)

                        Ean_surowy = (th_EAN.find_next_sibling("td").get_text(strip=True) if th_EAN else None )

                        Ean = [e.strip() for e in Ean_surowy.split(",") if e.strip()]

                        ean = Ean[0] if Ean else None
                        
                        if(len(warianty)==0):
                            th_forma = soup_2.find(
                            "th",
                            attrs={"data-ta": "attribute-name"},
                            string=lambda t: t and "Forma" in t,
                            )
                            war = (
                            th_forma.find_next_sibling("td").get_text(strip=True) if th_forma else None
                            )

                            cena = soup_2.select_one('span[data-ta="price"]').get_text()
                            cena_surowa = re.findall(r"[\d,\.]+", cena)
                            cena_str = "".join(cena_surowa).replace(",", ".")
                            if cena_str == "":
                                cena = None
                            else:
                                cena = float(cena_str)
                            cursor.execute(sql_query, (tytul, ean, war, "Empik", cena))
                            connection.commit()

                        else:
                            for wariant in warianty:
                                war = wariant.select_one('[data-ta="variant-tile-name"]').get_text()
                                cena = wariant.select_one('[data-ta="variant-tile-price"]').get_text()
                                print(cena)
                                cena_surowa = re.findall(r"[\d,\.]+", cena)
                                cena_str = "".join(cena_surowa).replace(",", ".")
                                if cena_str == "":
                                    cena = None
                                else:
                                    cena = float(cena_str)
                                print(tytul,Ean, war, cena)
                                cursor.execute(sql_query, (tytul, ean, war, "Empik", cena))
                                connection.commit()   
                        print(tytul,Ean, war, cena)

                    

                
   
    cursor.close()
    connection.close()
except Exception as error:
    print("Brak polaczenia z baza danych")
    print(error)
    traceback.print_exc()