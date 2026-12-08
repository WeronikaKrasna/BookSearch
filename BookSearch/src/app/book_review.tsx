import { SafeAreaView } from "react-native-safe-area-context"
import { Text, Image, StyleSheet, FlatList, Pressable, View, Dimensions } from "react-native"
import { useBookDataStore, useBookStore } from "@/store/useBookStore"
import { useRouter } from "expo-router"
import AppButton from "@/components/AppButton"
import Wallpaper from "@/components/wallpaper"
import * as SecureStore from "expo-secure-store"

   const { width: SCREEN_WIDTH } = Dimensions.get("window");
     const ITEM_WIDTH = SCREEN_WIDTH * 0.8;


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

        const powrot = async () => {
        clear()

       
        const token = await SecureStore.getItemAsync("userToken")
        if(token)
        {
                    router.replace('/(tabs)')
        } else {
                    router.replace('/login')
        }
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
                horizontal
                showsHorizontalScrollIndicator={false}
                keyExtractor={(item, index) => `${item.ISBN}-${index}`}

                renderItem={({item}) => (
                    <View style={styles.kafelek}>
                    <Pressable onPress={()=>wybrana(item)}>
                    <Text> {item.Author}</Text> 
                   <Text>  {item.Title}</Text> 
                   <Text> {item.PublishedData} </Text> 
                   <Text> {item.ISBN}</Text> 
                    </Pressable>
                    </View>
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
                horizontal
                pagingEnabled
                showsHorizontalScrollIndicator={false}
                renderItem={({item}) => (
                    <View style={styles.kafelek}>
                <Text> {item.Title} {item.Ksiegarnia} {item.Typ} {item.Cena}</Text>
                   </View>
                )}
                style={styles.flat_list}/>
            )
        }
    }




    return (
        <>
        <SafeAreaView style={styles.contains}>
        <Wallpaper/>
        <Text>wynik dzialania skryptow w pythonie</Text>
        <Image
        source={{uri: photo ?? undefined}}
        style={styles.image}
        />


        {renderSection()}

        <AppButton
        name="Powrot"
        onPress={powrot}
        />
        
        </SafeAreaView>
        </>
    )
}


const styles = StyleSheet.create({
    contains : {
        flex:1,
        alignItems: 'center'
    },
    image: {
        resizeMode:"contain",
        width: "80%",
        aspectRatio: 3/4,
        marginTop:"20%",
        alignItems: "center",
        borderStyle: "solid",
        borderColor: "#6e3b23",
        borderWidth:5,
    },
    flat_list: {
        width:'80%',
        backgroundColor: '#f0d9b5',
//paddingHorizontal: 16,
    flex:1,
    },
    kafelek: {
justifyContent: "center",
      width: ITEM_WIDTH,
    backgroundColor: "#f0d9b5",
    padding: 16,
    borderRadius: 12,
    alignItems:"center",
    },
})


