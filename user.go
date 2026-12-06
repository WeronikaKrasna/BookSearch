package main

import (
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"os"
	"time"

	"github.com/alexedwards/argon2id"
	"github.com/golang-jwt/jwt/v5"
)

type User struct {
	Username string
	Userpass string
}

func GenerateToken(userID int) (string, error) {
	secret := []byte(os.Getenv("JWT_SECRET"))

	payload := jwt.MapClaims{
		"sub": userID,
		"exp": time.Now().Add(24 * time.Hour).Unix(),
		"iat": time.Now().Unix(),
	}
	token := jwt.NewWithClaims(jwt.SigningMethodHS256, payload)
	return token.SignedString(secret)
}

func register_user(w http.ResponseWriter, r *http.Request) {

	fmt.Println("wlazl gdzie powiniem")

	query := "INSERT INTO users (name, password) VALUES ($1, $2)"

	db := connect_to_database()

	dekoder := json.NewDecoder(r.Body)

	var nowy_czlowiek User

	dekoder.Decode(&nowy_czlowiek)

	fmt.Println("user: " + nowy_czlowiek.Username)
	fmt.Println("password: " + nowy_czlowiek.Userpass)

	hash, err := argon2id.CreateHash(nowy_czlowiek.Userpass, argon2id.DefaultParams)
	if err != nil {
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]string{
			"status": "Blad hashowanie",
		})
		return
	}

	_, err = db.Exec(query, nowy_czlowiek.Username, hash)

	if err != nil {
		fmt.Println("wystapil blad w bazie ", err)
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]string{
			"status": "Blad w zakladaniu konta",
		})
		return
	} else {
		query := "Select user_id from users where name=$1"

		var userId int
		err := db.QueryRow(query, nowy_czlowiek.Username).Scan((&userId))
		if err != nil {
			w.Header().Set("Content-Type", "application/json")
			_ = json.NewEncoder(w).Encode(map[string]string{
				"status": "Blad w zakladaniu tokena",
			})
			return
		}
		tokenString, err := GenerateToken(userId)
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]string{
			"status": "ok",
			"token":  tokenString,
		})
		return
	}

}

func RegisterHandler(w http.ResponseWriter, r *http.Request) {
	switch r.Method {
	case http.MethodPost:
		register_user(w, r)
	}
}

func login_user(w http.ResponseWriter, r *http.Request) {

	fmt.Println("wlazl gdzie powiniem")

	query := "SELECT user_id, password FROM users where name=$1"

	db := connect_to_database()

	dekoder := json.NewDecoder(r.Body)

	var user_login User

	dekoder.Decode(&user_login)

	var pass_database string
	var userId int

	database_err := db.QueryRow(query, user_login.Username).Scan(&userId, &pass_database)

	if database_err != nil {
		if errors.Is(database_err, sql.ErrNoRows) {
			fmt.Println("Nie znaleziono usera o takiej nazwie")
			w.Header().Set("Content-Type", "application/json")
			_ = json.NewEncoder(w).Encode(map[string]string{
				"status": "Brak_usera",
			})
			return
		}
	}

	match, err := argon2id.ComparePasswordAndHash(user_login.Userpass, pass_database)

	if err != nil {
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]string{
			"status": "Blad_serwera",
		})
		return
	}

	if match {
		w.Header().Set("Content-Type", "application/json")
		tokenstring, err := GenerateToken(userId)
		//fmt.Println("token", tokenstring)
		if err != nil {
			_ = json.NewEncoder(w).Encode(map[string]string{
				"status": "Blad_tokenu",
			})
			return
		}
		_ = json.NewEncoder(w).Encode(map[string]string{
			"status": "ok",
			"token":  tokenstring,
		})
		return
	} else {
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(map[string]string{
			"status": "Bledne_haslo",
		})
		return
	}

}

func LoginHandler(w http.ResponseWriter, r *http.Request) {
	if r.Method == http.MethodPost {
		login_user(w, r)
	}
}
