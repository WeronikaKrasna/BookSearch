package main

import (
	"bytes"
	"database/sql"
	"encoding/json"
	"fmt"
	"io"
	"mime/multipart"
	"net/http"
	"net/url"
	"os"
	"regexp"
	"strings"

	_ "github.com/lib/pq"
)

//do przemyslenia uzycie gjson zamiast tych struktur

type Book struct {
	Title  string
	Author string
	Text   string
}

type BookResponse struct {
	Books     []ksiazkaAPI `json:"books"`
	Total     int          `json:"total"`
	Page_size int          `json:"page_size"`
}

type ksiazkaAPI struct {
	Title          string   `json:"title"`
	ISBN13         string   `josn:"isbn13"`
	Date_published string   `json:"date_published"`
	Authors        []string `json:"authors"`
}

type DataBase_Response struct {
	id         int
	Title      string  `json:"Title"`
	Isbn       string  `json:"ISBN"`
	Typ        string  `json:"Ksiegarnia"`
	Ksiegarnia string  `json:"Typ"`
	Cena       float32 `json:"Cena"`
}

type kandydaci struct {
	Author        []string
	Title         string
	PublishedData string
	ISBN          string
}

type res struct {
	Isbn string `json:"isbn"`
}

func obsluga_ksiazki(file_przeslany multipart.File, odebrana_ksiazka *BookResponse) (Status string, candidates []kandydaci) {

	var body bytes.Buffer
	writer := multipart.NewWriter(&body)

	part, err := writer.CreateFormFile("image", "book.jpg")

	if err != nil {
		fmt.Println("Blad", err)
		return "Blad", nil
	}

	if _, err := io.Copy(part, file_przeslany); err != nil {
		fmt.Println("Blad", err)
		return "Blad", nil
	}

	if err := writer.Close(); err != nil {
		fmt.Println("Blad", err)
		return "Blad", nil
	}

	req, err := http.NewRequest(http.MethodPost, "http://127.0.0.1:8000/title_recognise", &body)
	if err != nil {
		fmt.Printf("cos nie pyklo: %v", err)
		return "Blad", nil
	}
	req.Header.Set("Content-Type", writer.FormDataContentType())

	res1, err := http.DefaultClient.Do(req)
	if err != nil {
		fmt.Printf("cos nie pyklo przy wysylaniu do pythona: %v\n", err)
		return "Blad", nil
	} else {
		//fmt.Printf("zadzialalo: %v", res)

		defer res1.Body.Close()
		test := json.NewDecoder(res1.Body)

		var pierwsza_ksiazka Book

		test.Decode(&pierwsza_ksiazka)
		fmt.Println("co zwrocil piewsza ksiazka text :")

		fmt.Println(pierwsza_ksiazka.Text)

		if pierwsza_ksiazka.Text == "Nic nie znaleziono" {
			return "Nie wykryto ksiazki", nil
		}

		defer res1.Body.Close()

		//title_url := strings.ReplaceAll(pierwsza_ksiazka.Title, " ", "+")

		//author_url := strings.ReplaceAll(pierwsza_ksiazka.Author, " ", "+")

		reg := regexp.MustCompile(`[^\p{L}\p{N}\s]+`)
		pierwsza_ksiazka.Title = reg.ReplaceAllString(pierwsza_ksiazka.Title, "")

		pierwsza_ksiazka.Title = strings.TrimSpace(pierwsza_ksiazka.Title)

		title_url := url.QueryEscape(pierwsza_ksiazka.Title)
		author_url := url.QueryEscape(pierwsza_ksiazka.Author)
		//var res *http.Request
		//var err error

		// if title_url != " " && author_url != " " {
		// 	res, err = http.NewRequest("GET", "https://www.googleapis.com/books/v1/volumes?q=intitle:"+title_url+"+inauthor:"+author_url+"&key=AIzaSyCrxFc3GVh1nm2XC5qrZ2dRZ78yPGkvyjY", nil)
		// } else if title_url == " " && author_url != " " {
		// 	res, err = http.NewRequest("GET", "https://www.googleapis.com/books/v1/volumes?q=inauthor:"+author_url+"&key=AIzaSyCrxFc3GVh1nm2XC5qrZ2dRZ78yPGkvyjY", nil)
		// } else if title_url != " " && author_url == " " {
		// 	res, err = http.NewRequest("GET", "https://www.googleapis.com/books/v1/volumes?q=intitle:"+title_url+"&key=AIzaSyCrxFc3GVh1nm2XC5qrZ2dRZ78yPGkvyjY", nil)
		// }

		//api_key := os.Getenv("GOOGLE_API_KEY")

		author_url = author_url + "+"

		request_url := "https://api2.isbndb.com/books/" + author_url + title_url
		res, err := http.NewRequest("GET", request_url, nil)

		klucz_API := os.Getenv("ISBN_API_KEY")

		res.Header.Add("Authorization", klucz_API)

		//res, err := http.NewRequest("GET", "https://www.googleapis.com/books/v1/volumes?q=isbn:9788368069198&key=AIzaSyCrxFc3GVh1nm2XC5qrZ2dRZ78yPGkvyjY", nil)

		if err != nil {
			fmt.Printf("Blad wczytywania API %v", err)
			return "Blad", nil
		}

		resp, err := http.DefaultClient.Do(res)
		if err != nil {
			fmt.Printf("Błąd wczytywania API %v\n", err)
			return "Blad", nil
		}

		dane := json.NewDecoder(resp.Body)

		dane.Decode(&odebrana_ksiazka)

		//fmt.Println("Status HTTP od Google:", resp.StatusCode)

		fmt.Println("totalItems", odebrana_ksiazka.Total)

		fmt.Println("Wysyłany URL:", res.URL.String())
		if odebrana_ksiazka.Total == 0 {
			fmt.Printf("Nie znaleziono ksiazki")
			return "Brak w bazie", nil
		}

		var candidates []kandydaci

		if odebrana_ksiazka.Total == 1 {
			fmt.Printf("Published year = %v\n", odebrana_ksiazka.Books[0].Date_published)

			autorzy := append([]string(nil), odebrana_ksiazka.Books[0].Authors...)

			candidates = append(candidates, kandydaci{
				Author:        autorzy,
				Title:         odebrana_ksiazka.Books[0].Title,
				PublishedData: odebrana_ksiazka.Books[0].Date_published,
				ISBN:          odebrana_ksiazka.Books[0].ISBN13,
			})
			defer resp.Body.Close()
			return "OK", candidates
		} else {
			for i := 0; i < odebrana_ksiazka.Total; i++ { //tutaj musisz jeszcze pomyslec jak to lepiej rozwizac zebu wszytskie odpowiedzi dalo
				autorzy := append([]string(nil), odebrana_ksiazka.Books[i].Authors...)

				candidates = append(candidates, kandydaci{
					Author:        autorzy,
					Title:         odebrana_ksiazka.Books[i].Title,
					PublishedData: odebrana_ksiazka.Books[i].Date_published,
					ISBN:          odebrana_ksiazka.Books[i].ISBN13,
				})

			}

			fmt.Println("ilosc koandydatow: ", len(candidates))
			defer resp.Body.Close()
			return "Multiple", candidates
		}
	}
}

func connect_to_database() *sql.DB {

	sql_pass := os.Getenv("DATABASE_PASSWORD")
	sql_port := os.Getenv("DATABASE_PORT")

	con_string := "postgres://postgres:" + sql_pass + "@localhost:" + sql_port + "/book_database?sslmode=disable"

	db, err := sql.Open("postgres", con_string)

	if err != nil {
		fmt.Printf("Problem przy polaczeniu z baza danych")
		fmt.Print(err)
		return nil
	} else {
		return db
	}

}

func close_database(db *sql.DB) {
	db.Close()
}

func select_book_by_ISBN(db *sql.DB, value string) []DataBase_Response {
	query := "SELECT * FROM books where isbn='" + value + "'"

	var odpowiedz []DataBase_Response

	rows, err := db.Query(query)

	for rows.Next() {
		var book DataBase_Response
		err = rows.Scan(&book.id, &book.Title, &book.Isbn, &book.Typ, &book.Ksiegarnia, &book.Cena)
		if err != nil {
			fmt.Printf("Blad: %v", err)
			return nil
		}

		odpowiedz = append(odpowiedz, book)
	}

	return odpowiedz

	//fmt.Print(result)

}

func get_book(w http.ResponseWriter, r *http.Request) {
	//r-> response
	//w -> answer

	file, header, err := r.FormFile("image")
	if err != nil {
		http.Error(w, "Brak pliku image", http.StatusBadRequest)
		return
	}

	defer file.Close()

	fmt.Println("Odebrano plik:", header.Filename, "rozmiar:", header.Size)
	var odebrana_ksiazka BookResponse

	var candidates []kandydaci

	Status, candidates := obsluga_ksiazki(file, &odebrana_ksiazka)
	// data, err := io.ReadAll(file)
	// if err != nil {
	// 	http.Error(w, "Błąd odczytu pliku", http.StatusInternalServerError)
	// 	return
	// }

	// if err := os.WriteFile("debug_upload.jpg", data, 0644); err != nil {
	// 	http.Error(w, "Nie udało się zapisać pliku", http.StatusInternalServerError)
	// 	return
	// }
	switch Status {
	case "Blad":
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]string{
			"status": "Blad",
			"More":   "Napotkano blad"})

	case "OK":
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]any{
			"status": "ok",
			"Dane":   candidates,
		})
	case "Brak w bazie":
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]string{
			"status": "Brak_w_bazie",
			"More":   "Nie znaleziono ksiazki w bazie",
		})
	case "Nie wykryto ksiazki":
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]string{
			"status": "Brak_ksiazki",
			"More":   "Nie znaleziono ksiazki na zdjeciu",
		})

	case "Multiple":
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]any{
			"status":   "multiple",
			"More":     "Wiele wariantow trzeba wybrac",
			"warianty": candidates,
		})

	}
}

// handel do wywylania w endpoincie
func BookHandler(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Content-Type", "application/json")
	switch r.Method {
	case http.MethodPost:
		w.WriteHeader(http.StatusOK)
		get_book(w, r)
	}

}

func select_price(w http.ResponseWriter, r *http.Request) {
	var info []DataBase_Response

	dekoder := json.NewDecoder(r.Body)

	var response res

	dekoder.Decode(&response)

	db := connect_to_database()

	info = select_book_by_ISBN(db, response.Isbn)

	if info == nil {
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]string{
			"status": "Brak",
		})
	} else {
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]any{
			"status": "ok_z_cenami",
			"Oferty": info,
		})
	}

}

func PriceHandler(w http.ResponseWriter, r *http.Request) {
	switch r.Method {
	case http.MethodPost:
		w.WriteHeader(http.StatusOK)
		select_price(w, r)
	}
}
