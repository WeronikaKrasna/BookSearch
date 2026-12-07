import { Text, Button } from "react-native"
import { SafeAreaView } from "react-native-safe-area-context"
import * as SecureStore from "expo-secure-store"
import { useRouter } from "expo-router"
import { useEffect, useState } from "react"
import Wallpaper from "@/components/wallpaper"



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
            <>
            <SafeAreaView>
                <Text>
                    Wymagane zalogowanie, aby zobaczyc ostatnie wyszukiwania
                </Text>
                <Button
                title="Zaloguj"
                onPress={do_logowania}
                />
            </SafeAreaView>
            </>
        )
    }


    return(
    <>
    <SafeAreaView>
    <Wallpaper/>
    <Text>Ostatnie wyszukiwania</Text>
    </SafeAreaView>
    </>
    )
}
