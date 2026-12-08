import { Image, StyleSheet, Text, View , Button} from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import { useUserStore } from "@/store/useBookStore";
import * as SecureStore from "expo-secure-store"
import {useRouter} from "expo-router"
import { useEffect, useState } from "react";
import AppButton from "@/components/AppButton";
import Wallpaper from "@/components/wallpaper";
import PermissionGate from "@/components/PermissionGate"


const app = () => {

  const [name, setName] = useState<string|null>(null)
  const router = useRouter()
  const clear_name = useUserStore((state)=>state.clear_name)
  const [isLogged, setIsLogged] = useState<boolean>(false)

  useEffect(() => {
  const sprawdz = async () => {
    const zapisany = await SecureStore.getItemAsync("userToken");
    console.log("token w pamieci:", zapisany);
    if(zapisany) {
      setIsLogged(true)
    }
    const nazwa = await SecureStore.getItemAsync("userName")
    setName(nazwa)
}
sprawdz()
}, [])

  const wylogowanie = async () => {
      await SecureStore.deleteItemAsync("userToken")
      await SecureStore.deleteItemAsync("userName")
      router.replace("/login")
  }
  const zaloguj = () => {
    router.replace('/login')
  }

  if(isLogged === false) {
    return(
      <PermissionGate
      value={"Aby zobaczyc ekran glowny nalezy sie zalogowac"}
      onPress={zaloguj}
      name={"Zaloguj sie"}/>
    )
  }
  

  
  return(
    <SafeAreaView style={styles.container}>
      <Wallpaper/>

         <View style={styles.Box}>
          <Text style={styles.text}>Witaj {name}!</Text>

        </View>
          <AppButton
          name="Wyloguj"
          onPress={wylogowanie}/>
    </SafeAreaView>

  )
}

export default app;


const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  text: {
    color: 'black',
    fontSize: 42,
    fontWeight: 'bold',
    textAlign: 'center'
  },
  button: {
    color: 'red',
    textAlign: 'center',
    borderRadius: 6,
    fontSize: 16,
    padding: 20,
    fontWeight: 'bold',
  },
      BackgroundImage: {
        width:'100%',
        height:'100%',
        flex:1,
        resizeMode: 'cover',
    //    justifyContent: 'flex-end',
        alignItems: 'center',

    },
    Box: {
       width: '90%',
       height: '20%',
       backgroundColor: 'white',
       opacity:0.5, 
       marginTop: '5%',
    }
})