package main

import (
	"net/http"
)

func router() {
	mux := http.NewServeMux()

	mux.HandleFunc("/book", BookHandler)

	http.ListenAndServe(":8090", mux)
}
