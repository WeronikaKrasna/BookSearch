import { SafeAreaView } from "react-native-safe-area-context"
import { Text, Image, Button, StyleSheet, FlatList } from "react-native"
import { useBookDataStore, useBookStore } from "@/store/useBookStore"
import { useRouter } from "expo-router"


export default function book_review() {


    const photo = useBookStore((state)=> state.Uri)
    const clear = useBookStore((state)=> state.clear)

    const router = useRouter()

    const powrot = () => {
        clear()
        router.replace('/login')
    }

    const data = useBookDataStore((state) =>state.BookData )
    const wyznaczeni = useBookDataStore((state)=> state.wyznaczone)


    const renderSection = () => {
        if (data?.status === "Blad") {
            return (
            <Text>Napotkano blad</Text>
            )
        }

        if (data?.status === "Brak") {
            return (
                <Text>Nie znaleziono ksiazki w bazie</Text>
            )
        }

        if (data?.status === "Brak ksiazki") {
            return (
                <Text>Nie znaleziono ksiazki na zdjeciu</Text>
            )
        }

        if (data?.status === "ok") {
            return (
            <>
            <Text>Autor: {data?.Author ? String(data.Author) : "Brak"}</Text>
            <Text>Tytul: {data?.Title ? String(data.Title) : "Brak"}</Text>
            </>
            )
        }
        if (data?.status==="Multiple") {
            return (
                <>
                <Text>Znaleziono wiele wynikow pomoz okreslic</Text>
                <FlatList
                data={wyznaczeni}
                

                />

                </>
            )
        }
    }



    return (
        <>
        <SafeAreaView style={styles.contains
        }>
        <Text>wynik dzialania skryptow w pythonie</Text>
        <Image
        source={{uri: photo ?? undefined}}
        style={styles.image}
        />


        {renderSection()}

        <Button
        title="Powrot"
        onPress={powrot}
        />
        
        </SafeAreaView>
        </>
    )
}


const styles = StyleSheet.create({
    contains : {
        flex:1,
        backgroundColor: '#4169E1',
        alignItems: 'center'
    },
    image: {
        resizeMode:"contain",
        width: "80%",
        height: "70%",
        alignItems: "center",
    },
})


