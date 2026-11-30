package main

import (
	"fmt"
)

func main() {

	fmt.Println("Ruszyla maszyna")

	db := connect_to_database()

	//isbn := "9788383750347"

	//var dane_z_bazy []DataBase_Response

	//dane_z_bazy = select_book(db, isbn)

	router()

	close_database(db)
}
