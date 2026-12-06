import gzip
import json
import re
import time
import xml.etree.ElementTree as ET
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "pl-PL,pl;q=0.9,en;q=0.8",
}

STORYTEL_SITEMAP_URL = "https://www.storytel.com/sitemaps/sitemaps_full_poland.xml"


def pobierz_tekst(url: str) -> str:
    resp = requests.get(url, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    if url.endswith(".gz"):
        return gzip.decompress(resp.content).decode("utf-8")
    return resp.text


def wyciagnij_id_z_url(url: str) -> str:
    czysty = url.split("?")[0].rstrip("/")
    match = re.search(r"-(\d+)$", czysty)
    return match.group(1) if match else czysty.split("-")[-1]


def pobierz_url_z_xml(xml_text: str) -> tuple[list[str], list[dict]]:
    """Zwraca (lista_podsitemap, lista_wpisow_url)."""
    root = ET.fromstring(xml_text)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}

    pod_sitemapy = [
        loc.text.strip()
        for loc in root.findall(".//sm:sitemap/sm:loc", ns)
        if loc.text
    ]

    wpisy = []
    for url_el in root.findall(".//sm:url", ns):
        loc_el = url_el.find("sm:loc", ns)
        if loc_el is None or not loc_el.text:
            continue
        loc = loc_el.text.strip()
        lastmod_el = url_el.find("sm:lastmod", ns)
        lastmod = (
            lastmod_el.text.strip()
            if (lastmod_el is not None and lastmod_el.text)
            else None
        )
        wpisy.append({"url": loc, "lastmod": lastmod})

    return pod_sitemapy, wpisy


def pobierz_katalog_storytel() -> list[dict]:
    """Pobiera listę książek (/pl/books/) ze sitemapy Storytel."""
    print("[Storytel] Pobieram sitemapę...")
    xml_glowny = pobierz_tekst(STORYTEL_SITEMAP_URL)
    pod_sitemapy, wpisy_glowne = pobierz_url_z_xml(xml_glowny)

    wszystkie_wpisy = list(wpisy_glowne)
    for sub_url in pod_sitemapy:
        _, wpisy_sub = pobierz_url_z_xml(pobierz_tekst(sub_url))
        wszystkie_wpisy.extend(wpisy_sub)

    katalog = []
    for w in wszystkie_wpisy:
        if "/pl/books/" not in w["url"]:
            continue
        katalog.append({
            "platforma": "storytel",
            "external_id": wyciagnij_id_z_url(w["url"]),
            "url": w["url"],
            "lastmod": w["lastmod"],
        })
    return katalog


def znajdz_klucze(obj, szukany_klucz: str):
    if isinstance(obj, dict):
        if szukany_klucz in obj:
            yield obj[szukany_klucz]
        for v in obj.values():
            yield from znajdz_klucze(v, szukany_klucz)
    elif isinstance(obj, list):
        for item in obj:
            yield from znajdz_klucze(item, szukany_klucz)


def wyciagnij_ocene_z_tekstu(soup: BeautifulSoup) -> float | None:
    tekst = soup.get_text(" ", strip=True)
    match = re.search(r"\bocena\b[^0-9]{0,15}([1-5][.,]\d{1,2})", tekst, re.IGNORECASE)
    if match:
        try:
            return float(match.group(1).replace(",", "."))
        except ValueError:
            return None

    match_slash = re.search(r"\b([1-5][.,]\d{1,2})\s*/\s*5\b", tekst)
    if match_slash:
        try:
            return float(match_slash.group(1).replace(",", "."))
        except ValueError:
            return None
    return None


def parsuj_karte_storytel(wpis: dict) -> dict:
    """Wyciąga metadane książki ze strony Storytel."""
    html = pobierz_tekst(wpis["url"])
    soup = BeautifulSoup(html, "html.parser")

    dane = {
        "platforma": "storytel",
        "external_id": wpis["external_id"],
        "url": wpis["url"],
        "lastmod": wpis.get("lastmod"),
        "tytul": None,
        "autor": None,
        "lektor": None,
        "isbn": None,
        "format": None,
        "jezyk": None,
        "ocena": None,
        "opis": None,
    }

    # 1. __NEXT_DATA__
    next_script = soup.find("script", id="__NEXT_DATA__")
    if next_script and next_script.string:
        try:
            next_json = json.loads(next_script.string)
            page_props = next_json.get("props", {}).get("pageProps", {})

            for kandydat in znajdz_klucze(page_props, "book"):
                if isinstance(kandydat, dict) and ("title" in kandydat or "name" in kandydat):
                    dane["tytul"] = kandydat.get("title") or kandydat.get("name")
                    dane["opis"] = kandydat.get("description")

                    lang = kandydat.get("language")
                    if isinstance(lang, dict):
                        dane["jezyk"] = lang.get("isoValue") or lang.get("name")
                    elif isinstance(lang, str):
                        dane["jezyk"] = lang

                    if isinstance(kandydat.get("authors"), list):
                        autorzy = [
                            a.get("name", "").strip()
                            for a in kandydat["authors"]
                            if isinstance(a, dict) and a.get("name")
                        ]
                        if autorzy:
                            dane["autor"] = ", ".join(autorzy)

                    if isinstance(kandydat.get("narrators"), list):
                        lektorzy = [
                            n.get("name", "").strip()
                            for n in kandydat["narrators"]
                            if isinstance(n, dict) and n.get("name")
                        ]
                        if lektorzy:
                            dane["lektor"] = ", ".join(lektorzy)

                    rating = kandydat.get("rating") or kandydat.get("averageRating")
                    if isinstance(rating, dict):
                        val = rating.get("average") or rating.get("value")
                        if val is not None:
                            dane["ocena"] = float(str(val).replace(",", "."))
                    elif isinstance(rating, (int, float)):
                        dane["ocena"] = float(rating)

                    formats = kandydat.get("formats") or []
                    if isinstance(formats, list) and formats:
                        typy = []
                        for f in formats:
                            if isinstance(f, dict):
                                t = f.get("type") or f.get("formatType")
                                if t:
                                    typy.append(str(t))
                                if not dane["isbn"] and f.get("isbn"):
                                    dane["isbn"] = f.get("isbn")
                        if typy:
                            dane["format"] = ", ".join(dict.fromkeys(typy))
                    break
        except Exception:
            pass

    # 2. Fallback na JSON-LD
    for script in soup.find_all("script", type="application/ld+json"):
        if not script.string:
            continue
        try:
            ld = json.loads(script.string)
        except json.JSONDecodeError:
            continue

        obiekty = ld if isinstance(ld, list) else ld.get("@graph", [ld])
        for obj in obiekty:
            if not isinstance(obj, dict):
                continue
            if not dane["tytul"] and obj.get("name"):
                dane["tytul"] = obj.get("name")
            if not dane["isbn"] and obj.get("isbn"):
                dane["isbn"] = obj.get("isbn")
            if not dane["jezyk"] and obj.get("inLanguage"):
                dane["jezyk"] = obj.get("inLanguage")
            if not dane["opis"] and obj.get("description"):
                dane["opis"] = obj.get("description")
            if not dane["autor"]:
                autor = obj.get("author")
                if isinstance(autor, list):
                    dane["autor"] = ", ".join(
                        a.get("name", "").strip()
                        for a in autor
                        if isinstance(a, dict) and a.get("name")
                    ) or None
                elif isinstance(autor, dict):
                    dane["autor"] = autor.get("name")
            if not dane["lektor"]:
                lektor = obj.get("readBy")
                if isinstance(lektor, list):
                    dane["lektor"] = ", ".join(
                        l.get("name", "").strip()
                        for l in lektor
                        if isinstance(l, dict) and l.get("name")
                    ) or None
                elif isinstance(lektor, dict):
                    dane["lektor"] = lektor.get("name")

    # 3. Fallback na H1 oraz tekst "ocena ..."
    if not dane["tytul"] and soup.find("h1"):
        dane["tytul"] = soup.find("h1").get_text(strip=True)

    if dane["ocena"] is None:
        dane["ocena"] = wyciagnij_ocene_z_tekstu(soup)

    return dane


if __name__ == "__main__":
    LIMIT = 3
    PAUZA_SEKUNDY = 2.0  # Crawl-delay: 2 z robots.txt Storytel

    katalog = pobierz_katalog_storytel()
    print(f"[Storytel] Znaleziono książek: {len(katalog)}")

    wyniki = []
    for wpis in katalog[:LIMIT]:
        try:
            rekord = parsuj_karte_storytel(wpis)
            wyniki.append(rekord)
            print(
                f"  [OK] {rekord['tytul']} | Autor: {rekord['autor']} | "
                f"Format: {rekord['format']} | Ocena: {rekord['ocena']}"
            )
        except Exception as e:
            print(f"  [BŁĄD] {wpis['url']} -> {e}")
        time.sleep(PAUZA_SEKUNDY)

    print("\n=== WYNIK JSON ===")
    print(json.dumps(wyniki, indent=2, ensure_ascii=False))