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
	"regexp"
	"strings"

	_ "github.com/lib/pq"
)

//do przemyslenia uzycie gjson zamiast tych struktur

type Book struct {
	Title  string
	Author string
}

type BookResponse struct {
	TotalItems int           `json:"totalItems"`
	Items      []itemElement `json:"items"`
}

type itemElement struct {
	VolumeInfo VolumeInfoElement `json:"volumeInfo"`
}

type VolumeInfoElement struct {
	PublishedDate string `json:"publishedDate"`
	Language      string `json:"language"`
	Publisher     string `json:"publisher"`
}

type DataBase_Response struct {
	id         int
	title      string
	isbn       string
	typ        string
	ksiegarnia string
	cena       float32
}

var file_przeslany multipart.File

func obsluga_ksiazki() {

	var body bytes.Buffer
	writer := multipart.NewWriter(&body)

	part, err := writer.CreateFormFile("image", "book.jpg")

	if err != nil {
		fmt.Println("Blad", err)
		return
	}

	if _, err := io.Copy(part, file_przeslany); err != nil {
		fmt.Println("Blad", err)
		return
	}

	if err := writer.Close(); err != nil {
		fmt.Println("Blad", err)
		return
	}

	req, err := http.NewRequest(http.MethodPost, "http://127.0.0.1:8000/title_recognise", &body)
	if err != nil {
		fmt.Printf("cos nie pyklo: %v", err)
		return
	}
	req.Header.Set("Content-Type", writer.FormDataContentType())

	res1, err := http.DefaultClient.Do(req)
	if err != nil {
		fmt.Printf("cos nie pyklo przy wysylaniu do pythona: %v\n", err)
		return
	} else {
		//fmt.Printf("zadzialalo: %v", res)

		defer res1.Body.Close()
		test := json.NewDecoder(res1.Body)
		var pierwsza_ksiazka Book

		test.Decode(&pierwsza_ksiazka)

		fmt.Printf("Author = " + pierwsza_ksiazka.Author)
		fmt.Printf("\n")
		fmt.Printf("Title = " + pierwsza_ksiazka.Title)
		fmt.Printf("\n")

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

		res, err := http.NewRequest("GET", "https://www.googleapis.com/books/v1/volumes?q="+title_url+"+"+author_url+"&key=AIzaSyCrxFc3GVh1nm2XC5qrZ2dRZ78yPGkvyjY", nil)

		//res, err := http.NewRequest("GET", "https://www.googleapis.com/books/v1/volumes?q=isbn:9788368069198&key=AIzaSyCrxFc3GVh1nm2XC5qrZ2dRZ78yPGkvyjY", nil)

		if err != nil {
			fmt.Printf("Blad wczytywania API %v", err)
			return
		}

		resp, err := http.DefaultClient.Do(res)
		if err != nil {
			fmt.Printf("Błąd wczytywania API %v\n", err)
			return
		}

		dane := json.NewDecoder(resp.Body)

		var odebrana_ksiazka BookResponse

		dane.Decode(&odebrana_ksiazka)

		//fmt.Println("Status HTTP od Google:", resp.StatusCode)

		fmt.Println("totalItems", odebrana_ksiazka.TotalItems)

		fmt.Println("Wysyłany URL:", res.URL.String())
		if odebrana_ksiazka.TotalItems == 0 {
			fmt.Printf("Nie znaleziono ksiazki")
			return
		}

		fmt.Printf("Published year = %v\n", odebrana_ksiazka.Items[0].VolumeInfo.PublishedDate)
		fmt.Printf("Publisher = %v\n", odebrana_ksiazka.Items[0].VolumeInfo.Publisher)
		defer resp.Body.Close()

	}
}

func connect_to_database() *sql.DB {

	con_string := "postgres://postgres:secretpassword@localhost:5432/book_database?sslmode=disable"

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

func select_book(db *sql.DB, value string) []DataBase_Response {
	query := "SELECT * FROM books where isbn='" + value + "'"

	var odpowiedz []DataBase_Response

	rows, err := db.Query(query)

	for rows.Next() {
		var book DataBase_Response
		err = rows.Scan(&book.id, &book.title, &book.isbn, &book.typ, &book.ksiegarnia, &book.cena)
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
	file_przeslany = file
	defer file.Close()

	fmt.Println("Odebrano plik:", header.Filename, "rozmiar:", header.Size)

	obsluga_ksiazki()
	// data, err := io.ReadAll(file)
	// if err != nil {
	// 	http.Error(w, "Błąd odczytu pliku", http.StatusInternalServerError)
	// 	return
	// }

	// if err := os.WriteFile("debug_upload.jpg", data, 0644); err != nil {
	// 	http.Error(w, "Nie udało się zapisać pliku", http.StatusInternalServerError)
	// 	return
	// }

	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusOK)
	_ = json.NewEncoder(w).Encode(map[string]string{
		"status": "ok",
		"file":   header.Filename,
	})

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
