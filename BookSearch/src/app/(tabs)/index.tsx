import { Image, StyleSheet, Text, View , Button} from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import BookImg from "../../../assets/images/Book.png";
import { useUserStore } from "@/store/useBookStore";
import * as SecureStore from "expo-secure-store"
import {useRouter} from "expo-router"
import { useEffect } from "react";


const app = () => {

  const userName = useUserStore((state)=> state.name)
  const router = useRouter()
  const clear_name = useUserStore((state)=>state.clear_name)

  useEffect(() => {
  const sprawdz = async () => {
    const zapisany = await SecureStore.getItemAsync("userToken");
    console.log("AKTUALNY TOKEN W PAMIĘCI:", zapisany);
}
sprawdz()
}, [])

  const wylogowanie = async () => {
      await SecureStore.deleteItemAsync("userToken")
      clear_name()
      router.replace("/login")
  }
  

  
  return(
    <SafeAreaView style={styles.container}>
      <View style={StyleSheet.absoluteFill}>
           <Image
           source={BookImg}
           resizeMode="cover"
           style={styles.BackgroundImage}/>
       </View>

         <View style={styles.Box}>
          <Text style={styles.text}>Witaj {userName}!</Text>

        </View>
                  <Button
          title="Wyloguj"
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