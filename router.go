package main

import (
	"net/http"
)

func router() {
	mux := http.NewServeMux()

	mux.HandleFunc("/book", BookHandler)
	mux.HandleFunc("/price", select_price)

	mux.HandleFunc("/register", RegisterHandler)
	mux.HandleFunc("/login", LoginHandler)

	http.ListenAndServe(":8090", mux)
}
