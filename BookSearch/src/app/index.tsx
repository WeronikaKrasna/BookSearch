import { Redirect } from 'expo-router';
import { Header } from 'expo-router/build/react-navigation/index.js';
import * as SecureStore from "expo-secure-store"
import { useState, useEffect } from 'react';

export default function Index() {
  // Przekierowuje od razu na ekran logowania

  const [isLogged, setIsLogged] = useState<string|null>(null)

     useEffect(()=> {
         const checkToken = async () => {
            const token = await SecureStore.getItemAsync("userToken")
            setIsLogged(token)
            if(token){
               const headers:Record<string, string> ={
                  "Content-Type": "application/json",               
               }

               headers.Authorization = "Bearer "+token

               const response = fetch("http://192.168.1.230:8090/check_token", {
                  method:"GET",
                  headers,
               })

               if((await response).status === 401){
                  await SecureStore.deleteItemAsync("userToken")
               }
            }
         }
         checkToken()
     }, [])

     

     if(isLogged === null){
  return <Redirect href="/login" />;
     } 
     else {
      return <Redirect href="/(tabs)"/>
     }
}