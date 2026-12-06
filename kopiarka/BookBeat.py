import gzip
import json
import time
import requests
from bs4 import BeautifulSoup
import psycopg2

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept-Language": "pl-PL,pl;q=0.9,en;q=0.8",
}

SITEMAP_INDEX_URL = "https://www.bookbeat.com/sitemaps/book/pl/sitemap-index.xml"


sql_query = '''
            INSERT INTO abonaments ("title", "site", "typ", "ocena")
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (title, site, typ)
            DO UPDATE SET
            ocena=EXCLUDED.ocena
            '''



def pobierz_tekst(url: str):
    """Pobiera treść URL (obsługuje też skompresowane sitemapy .gz)."""
    resp = requests.get(url, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    if url.endswith(".gz"):
        return gzip.decompress(resp.content).decode("utf-8")
    return resp.text


def pobierz_linki_z_sitemapy():
    """Pobiera wszystkie linki do książek z polskiego indeksu sitemap BookBeat."""
    print("1. Pobieram główny indeks polskiej sitemapy książek...")
    soup_index = BeautifulSoup(pobierz_tekst(SITEMAP_INDEX_URL), "xml")
    paczki = [loc.get_text(strip=True) for loc in soup_index.find_all("loc")]
    print(f"   Znaleziono paczek XML: {len(paczki)}")

    wszystkie_ksiazki = []
    for paczka_url in paczki:
        print(f"   -> Przetwarzam paczkę: {paczka_url}")
        soup_paczka = BeautifulSoup(pobierz_tekst(paczka_url), "xml")

        for url_tag in soup_paczka.find_all("url"):
            loc = url_tag.find("loc").get_text(strip=True)
            lastmod_tag = url_tag.find("lastmod")
            lastmod = lastmod_tag.get_text(strip=True) if lastmod_tag else None
            external_id = loc.rstrip("/").split("-")[-1]

            wszystkie_ksiazki.append({
                "external_id": external_id,
                "url": loc,
                "lastmod": lastmod,
            })

    return wszystkie_ksiazki


def parsuj_karte_ksiazki(url: str):
    """Pobiera pojedynczą kartę książki i wyciąga metadane z JSON-LD oraz HTML."""
    html = pobierz_tekst(url)
    soup = BeautifulSoup(html, "html.parser")

    dane = {
        "external_id": url.rstrip("/").split("-")[-1],
        "url": url,
        "tytul": None,
        "autor": None,
        "lektor": None,
        "isbn": None,
        "format": None,
        "jezyk": None,
        "ocena": None,
        "liczba_ocen": None,
        "okladka": None,
        "opis": None,
    }

    # 1. Wyciągamy ustrukturyzowane dane z <script type="application/ld+json">
    for script in soup.find_all("script", type="application/ld+json"):
        if not script.string:
            continue
        try:
            ld = json.loads(script.string)
        except json.JSONDecodeError:
            continue

        # Czasem JSON-LD jest listą obiektów lub posiada @graph
        obiekty = ld if isinstance(ld, list) else ld.get("@graph", [ld])

        for obj in obiekty:
            typ = obj.get("@type", "")
            if typ in ("Book", "Audiobook") or "Book" in str(typ):
                dane["tytul"] = obj.get("name") or dane["tytul"]
                dane["isbn"] = obj.get("isbn") or dane["isbn"]
                dane["format"] = obj.get("bookFormat") or typ
                dane["jezyk"] = obj.get("inLanguage") or dane["jezyk"]
                dane["okladka"] = obj.get("image") or dane["okladka"]
                dane["opis"] = obj.get("description") or dane["opis"]

                # Autor (może być słownikiem lub listą słowników)
                autorzy = obj.get("author")
                if isinstance(autorzy, list):
                    dane["autor"] = ", ".join(a.get("name", "") for a in autorzy if a.get("name"))
                elif isinstance(autorzy, dict):
                    dane["autor"] = autorzy.get("name")

                # Lektor (dla audiobooków)
                lektorzy = obj.get("readBy")
                if isinstance(lektorzy, list):
                    dane["lektor"] = ", ".join(l.get("name", "") for l in lektorzy if l.get("name"))
                elif isinstance(lektorzy, dict):
                    dane["lektor"] = lektorzy.get("name")

                # Ocena ze Schema.org (jeśli występuje)
                rating = obj.get("aggregateRating")
                if isinstance(rating, dict) and rating.get("ratingValue"):
                    try:
                        dane["ocena"] = float(str(rating["ratingValue"]).replace(",", "."))
                        dane["liczba_ocen"] = int(rating.get("ratingCount", 0)) or None
                    except ValueError:
                        pass

    # 2. Fallback na HTML: jeśli brakuje tytułu lub oceny w JSON-LD
    if not dane["tytul"]:
        h1 = soup.find("h1")
        if h1:
            dane["tytul"] = h1.get_text(strip=True)

    if dane["ocena"] is None:
        ocena_el = soup.select_one('[data-icon="starIcon"] + span')
        if ocena_el:
            try:
                dane["ocena"] = float(ocena_el.get_text(strip=True).replace(",", "."))
            except ValueError:
                pass

    return dane



try:

    connection = psycopg2.connect(
        dbname="book_database",
        user="postgres",
        password="secretpassword",
        host="localhost",
        port="5432"
    )

    cursor = connection.cursor()


    katalog = pobierz_linki_z_sitemapy()

    wyniki = []
    for wpis in katalog:
        try:
            szczegoly = parsuj_karte_ksiazki(wpis["url"])
            szczegoly["lastmod"] = wpis["lastmod"]
            wyniki.append(szczegoly)
            typ = None
            if(szczegoly['format'] == "Book"):
                typ = "ebook"
            else:
                typ = szczegoly['format']
            print(f"[OK] {szczegoly['tytul']} — {szczegoly['autor']} (Ocena: {szczegoly['ocena']}, format: {szczegoly['format']})")
            cursor.execute(sql_query, (szczegoly['tytul'], "BookBeat",typ, szczegoly['ocena'] ))
            connection.commit()
        except Exception as e:
            print(f"[BŁĄD] {wpis['url']} -> {e}")

        time.sleep(0.4)  # kulturalna pauza między zapytaniami

except psycopg2.Error as e:
        connection.rollback()
        print(f"[BŁĄD DB] {wpis['url']} -> {e.pgerror or e}")

except:
    print("Blad przy polaczanieniu z baza danych")