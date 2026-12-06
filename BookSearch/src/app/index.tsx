import { Redirect } from 'expo-router';
import * as SecureStore from "expo-secure-store"
import { useState, useEffect } from 'react';

export default function Index() {
  // Przekierowuje od razu na ekran logowania

  const [isLogged, setIsLogged] = useState<string|null>(null)

     useEffect(()=> {
         const checkToken = async () => {
            const token = await SecureStore.getItemAsync("userToken")
            setIsLogged(token)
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