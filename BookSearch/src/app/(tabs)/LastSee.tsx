import { Text, StyleSheet } from "react-native"
import { SafeAreaView } from "react-native-safe-area-context"
import * as SecureStore from "expo-secure-store"
import { useRouter } from "expo-router"
import { useEffect, useState } from "react"
import Wallpaper from "@/components/wallpaper"
import AppButton from "@/components/AppButton"
import PermissionGate from "@/components/PermissionGate"



export default function LastSee() {

   
    const router = useRouter()
    const [isLogged, setIsLogged] = useState<string|null>(null)

    useEffect(()=> {
        const checkToken = async () => {
            const token = await SecureStore.getItemAsync("userToken")
            setIsLogged(token)
        }
        checkToken()
    }, [])

    const do_logowania = () => {
        router.replace('/login')
    }



    if( isLogged === null) {
        return(
        <PermissionGate
        value={"Aby zobaczyc ostatnie wyszukiwania nalezy sie zalogowac"}
        onPress={do_logowania}
        name={"Zaloguj sie"}/>
        )
    }


    return(
    <>
    <SafeAreaView style={styles.container}>
    <Wallpaper/>
    </SafeAreaView>
    </>
    )
}

const styles = StyleSheet.create({
    container: {
        flex:1
    }
})
