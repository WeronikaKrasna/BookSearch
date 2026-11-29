import requests
from bs4 import BeautifulSoup


page = requests.get("https://www.taniaksiazka.pl/dom-z-lodu-p-2547779.html")



soup = BeautifulSoup(page.content, "html.parser")
ceny = soup.find(id="ProductsVariants")
price = {}

wyswietlone = soup.find_all(class_="pvs-text")

print(wyswietlone)

if (wyswietlone == []):
    cena_zl = soup.find(id="updateable_price-zl").get_text()
    cena_gr = soup.find(id='updateable_price-gr').get_text()
    cena = cena_zl+","+cena_gr
    price["książka"] = cena


else:
    for ceny in wyswietlone:
        wariant = ceny.find(class_ = "pvs-title").get_text()
        cena = ceny.find(class_ = "pvs-price").get_text()
        price[wariant] = cena


for wariant in price:
    cena = price[wariant]
    print(wariant +"->"+cena)

