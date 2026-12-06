import { SafeAreaView } from "react-native-safe-area-context"
import { Text, Image, Button, StyleSheet, FlatList, Pressable } from "react-native"
import { useBookDataStore, useBookStore } from "@/store/useBookStore"
import { useRouter } from "expo-router"


export default function book_review() {

    const data = useBookDataStore((state) =>state.BookData )
    const wyznaczeni = useBookDataStore((state)=> state.wyznaczone)
    const photo = useBookStore((state)=> state.Uri)
    const clear = useBookStore((state)=> state.clear)

    const router = useRouter()


      
 
    const clear_data = useBookDataStore((state)=> state.clear)
    const clear_books = useBookDataStore((state)=>state.clear_books)
    const add_status = useBookDataStore((state)=> state.add)
    const add_books = useBookDataStore((state)=>state.add_book)

    const wybrana = async (item: any) => {
        clear_data()
        clear_books()
        
        const isbn = item.ISBN

        console.log("isbn w react---------> "+isbn)

        const response = await fetch("http://192.168.1.230:8090/price", {
        method: "POST",
        headers: {"Content-Type": "application/json",},
        body:JSON.stringify({isbn}),
        })

        if(!response.ok) {
            throw new Error('Blad: '+response.status)
        }
        const text = await response.json()

        add_status(text)
        add_books(text.Oferty)        

    }

        const powrot = () => {
        clear()

        //trzeba zrobic if zaleznego od tehoeny logowania
        router.replace('/login')
    }


  

    const renderSection = () => {
        if (data?.status === "Blad") {
            return (
            <Text>Napotkano blad</Text>
            )
        }

        if (data?.status === "Brak_w_bazie") {
            return (
                <Text>Nie znaleziono ksiazki w bazie</Text>
            )
        }

        if (data?.status === "Brak_ksiazki") {
            return (
                <Text>Nie znaleziono ksiazki na zdjeciu</Text>
            )
        }

        if (data?.status === "ok") {
            return (
            <>
            <Text>Autor: {data?.Author ? String(data.Author) : "Brak"}</Text>
            <Text>Tytul: {data?.Title ? String(data.Title) : "Brak"}</Text>
            <Text>Cena: {data?.cena ? String(data.cena) : "Brak"}</Text>
            </>
            )
        }
        if (data?.status ==="multiple") {
            return (
                <>
                <Text>Znaleziono wiele wynikow pomoz okreslic</Text>
                
                <FlatList
                data={wyznaczeni}
                keyExtractor={(item, index) => `${item.ISBN}-${index}`}

                renderItem={({item}) => (
                    <Pressable onPress={()=>wybrana(item)}>


                    <Text> {item.Author}  {item.Title} {item.PublishedData} {item.ISBN}</Text>
                    </Pressable>
                )}
                style={styles.flat_list}/>
                
                

                

                </>
            )
        }

        if(data?.status === "ok_z_cenami"){
            return (
                 <FlatList
                data={wyznaczeni}
                keyExtractor={(item, index) => `${item.ISBN}-${index}`}

                renderItem={({item}) => (
                <Text> {item.Title} {item.Ksiegarnia} {item.Typ} {item.Cena}</Text>
                   
                )}
                style={styles.flat_list}/>
            )
        }
    }

    console.log("AKTUALNY RENDER - STATUS:", data?.status, "OFERTY:", wyznaczeni?.length);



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
    flat_list: {
        width:'80%',
        backgroundColor: 'red',
        textAlign:'center',
        //fontSize:50,
        margin: '5%'
    }
})


