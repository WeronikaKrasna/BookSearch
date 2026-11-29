import requests
from bs4 import BeautifulSoup
import re
import psycopg2
import traceback

price = {}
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

    cursor=connection.cursor()

    for i in range(1,4):
        if i==1 :
            page = requests.get("https://www.taniaksiazka.pl/literatura-obyczajowa-c-14141_14315.html/sortuj-popularnosc")
        else:
            page = requests.get("https://www.taniaksiazka.pl/literatura-obyczajowa-c-14141_14315.html/sortuj-popularnosc/page-"+str(i))

        print(f"Otrzymałem stronę o adresie (URL): {page.url}")

        soup = BeautifulSoup(page.content, "html.parser")

        #text_zl = soup.find(id="updateable_price-zl").get_text()

        #text_gr = soup.find(id="updateable_price-gr").get_text()

        #links = soup.find_all(a=(re.search(r'*-p-\d+\.html$')| (re.search(r'*/książka/*'))))


       # for a_tag in soup.find_all("a", href=True):
        #    href = a_tag["href"]
         #   if re.search(r"-p-\d+\.html$|/ksiazka/", href):
            #print("Znaleziono pasujący link:", href )
                #print(href)
          #      if href.startswith("http"):
           #         url = href
            #    else:
             #       url = "https://www.taniaksiazka.pl" + href

              #  unikalne_linki.add(url)
        unikalne_linki = set()
        for prod_list in soup.find_all(class_="prod-list"):
            a_tag = prod_list.find("a", href=re.compile(r"-p-\d+\.html$|/ksiazka/"))
            if a_tag:
                href = a_tag["href"]

           
                if(href.startswith("http")):
                    url = href
                    print(url)
                    unikalne_linki.add(url)
                else:
                    url = "https://www.taniaksiazka.pl" + href 
                    print(url)
                    unikalne_linki.add(url)
  

        for url in unikalne_linki:    
            book = requests.get(url)
            
            
            print("pelny url ->"+book.url)
            soup_2 = BeautifulSoup(book.content, "html.parser")
            ceny = soup_2.find(id="ProductsVariants")
            
           # print(ceny)

            tytul = None
            isbn = None
            wariant_ksiazka = None

            details = soup_2.find_all(class_="display-detail")

            for el in details:
                tekst_elementu = el.get_text()
                if "ISBN" in tekst_elementu:
                    strong = el.find("strong")  
                    isbn = strong.get_text()
                if "Oprawa" in tekst_elementu:
                    strong = el.find("strong")
                    wariant_ksiazka = strong.get_text()

            wariant_ksiazka = wariant_ksiazka+" oprawa"

            tytul_surowy = soup_2.find(class_="product-info-title").get_text()
            tytul = tytul_surowy.strip()

            

            if (ceny == None):
                cena_zl = soup_2.find(id="updateable_price-zl").get_text()
                cena_gr = soup_2.find(id='updateable_price-gr').get_text()
                cena_surowa = cena_zl+"."+cena_gr
                cena = float(cena_surowa)
                price["książka"] = cena
                print(tytul, wariant_ksiazka, cena)
    
                cursor.execute(
                sql_query, (tytul, isbn, wariant_ksiazka, "TaniaKsiazka", cena)
                )
                #connection.commit()


            else:
                wyswietlone = soup_2.find_all(class_="pvs-text")
                for ceny in wyswietlone:
                    if(ceny.find('select') != None):
                        continue
                    wariant = ceny.find(class_ = "pvs-title").get_text()
                    cena = ceny.find(class_ = "pvs-price").get_text()
                    cena_surowa = re.findall(r"[\d,\.]+", cena)
                    cena_str = "".join(cena_surowa).replace(",", ".")
                    cena = float(cena_str)
                    price[wariant] = cena
                    print(tytul, wariant, cena)
                    cursor.execute(
                    sql_query, (tytul, isbn, wariant, "TaniaKsiazka", cena)
                    )
                    #connection.commit()

    cursor.close()
    connection.close()
except Exception as error:
    #print("Brak polaczenia z baza")
    print(error)    
    traceback.print_exc()