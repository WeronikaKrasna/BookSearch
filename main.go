package main

import (
	"fmt"
	"log"

	"github.com/joho/godotenv"
)

func main() {

	fmt.Println("Ruszyla maszyna")

	if err := godotenv.Load(".env"); err != nil {
		log.Println("Brak pliku .env lub błąd ładowania:", err)
	}

	db := connect_to_database()

	//isbn := "9788383750347"

	//var dane_z_bazy []DataBase_Response

	//dane_z_bazy = select_book(db, isbn)

	router()

	close_database(db)
}
