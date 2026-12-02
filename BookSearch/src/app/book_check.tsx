import { useBookDataStore, useBookStore } from "@/store/useBookStore"
import { Button, Image, StyleSheet, Modal, View} from "react-native"
import { SafeAreaView } from "react-native-safe-area-context"
import { useRouter } from "expo-router"
import {File} from "expo-file-system"
import { useState } from "react"
import LottieView from 'lottie-react-native'


export default function book_check() {


    const router = useRouter()

    const photoUri = useBookStore((state)=> state.Uri)

    const clear = useBookStore((state)=> state.clear)

    const [isLoading, setIsLoanding] = useState(false)

    const Go_Response = useBookDataStore((state)=> state.add)
    const wyznaczone = useBookDataStore((state)=>state.add_book)

    const  Przetwarzanie = async () => {

        if (!photoUri) return;

        setIsLoanding(true)

        const file = new File(photoUri)
        const bytes = await file.bytes()


        const formData = new FormData()

        formData.append("image", file, "photo.jpg")

        const response = await fetch("http://192.168.1.230:8090/book", {
            method: "POST",
            body:formData,
        })

        if(!response.ok) {
            throw new Error('Blad: ${response.status}')
        }

         const text = await response.json();
        Go_Response(text)
        wyznaczone(text.warianty)

        //console.log("1. ILE PRZYSZŁO Z GO:", text.warianty?.length, text.warianty);

        setIsLoanding(false)

        router.replace('/book_review')

    }

    const Powtorzenie = () => {
        clear()
        router.replace('/photoScreen_noLogin')
    }



    return(
        <>
        <SafeAreaView style={styles.container}>
        <Modal
            visible={isLoading}
            transparent={true}
            animationType="fade">
            <View style={styles.loading_screen}>
            <LottieView
            autoPlay
            loop
            source={require('C:/Users/P50/Desktop/inzynierka/BookSearch/assets/expo.icon/Assets/Book-Loader.json')}
            style={{ width: 150, height: 150 }}
            />
            </View>
        </Modal>
            <Image 
            source={{uri: photoUri ?? undefined}}
            style={styles.image}
            />

            <Button 
            title="Szukamy"
            onPress={Przetwarzanie}/>

            <Button 
            title="Powtarzamy"
            onPress={Powtorzenie}/>



        </SafeAreaView>

        </>
    )
}


const styles = StyleSheet.create({
        container: {
        flex: 1,
        backgroundColor: '#4169E1',
        alignItems: 'center'
    },
    image: {
        resizeMode:"contain",
        width: "80%",
        height: "70%",
        alignItems: "center",


    },

    loading_screen: {
        alignItems: 'center',
        flex:1,
        justifyContent:'center'
    }
})