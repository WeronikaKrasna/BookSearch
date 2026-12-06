
import InfoInput from "@/components/InfoInput";
import { useRouter } from "expo-router";
import { useState } from "react";
import { Button, Image, StyleSheet, Text, View, Alert } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import BookImp from "../../assets/images/Book.png";
import { useUserStore } from "@/store/useBookStore";
import * as SecureStore from "expo-secure-store"

const loginScreen = () => {

    //useParams -> hook, ktorym przekazesz nazwe uzytkownik ado innego okna (dokladniej do main ekranu)


    const [userName, setuserName] = useState('');
    const [userpass, setuserPass] = useState('');
    const router = useRouter();
    const setUserName = useUserStore((state)=>state.give_name)

    

    const logowanie = async () => {

        const response = await fetch("http://192.168.1.230:8090/login", {
        method: "POST",
        headers: {"Content-Type": "application/json",},
        body:JSON.stringify({userName, userpass}),
        
    })

        const text = await response.json()

        console.log("odpowiedz: staus  "+text.status)
        console.log("odpowiedz: token  "+text.token)
        if (text.status === "ok"){
            setUserName(userName)
            await SecureStore.setItemAsync("userToken",text.token )

            router.replace('/(tabs)');
        }

        if (text.status ==="Bledne_haslo") {
            Alert.alert("Podano bledne haslo")
            return
        }

        if (text.status === "Brak_usera") {
            Alert.alert("Brak uzytkownika")
            return
        }



        
}

    const rejestracja = () => {
        router.push('/register')
    }

    const SkipLogowania = () => {
        router.replace('/(tabs)/photoScreen')
    }


    return(
        <>
       
        <SafeAreaView style={styles.container}>
             <View style={StyleSheet.absoluteFill}>
                <Image
                source={BookImp}
                resizeMode="cover"
                style={styles.BackgroundImage}/>
             </View>
            
            <InfoInput
            placeholder='Nazwa Uzytkownika'
            onChangeText={setuserName}
            secureTextEntry={false}
            keyboardType="default"
            />
            <InfoInput
            placeholder='Haslo'
            onChangeText={setuserPass}
            secureTextEntry={true}
            keyboardType="default"
            
            />

            <View style={styles.LoginButton}>
            
           <Button title="Zaloguj"
           onPress={logowanie} />

           <Text style={styles.text}>Lub</Text>

           <Button title='Zarejestruj sie'
           onPress={rejestracja}/>


           <Button
           title='Bez Logowania' 
           onPress={SkipLogowania}
           />

            
            </View>


        </SafeAreaView>
           
        </>
    )
}

export default loginScreen;


const styles = StyleSheet.create({
    container: {
        
        backgroundColor: 'black',
        justifyContent: 'center',
        flex:1,
        alignItems: 'center',
    },
    BackgroundImage: {
        width:'100%',
        height:'100%',
        flex:1,
        resizeMode: 'cover',
        justifyContent: 'flex-end',
        alignItems: 'center',

    }, 
    LoginButton: {
        marginTop: 40,
        height: '15%',
        width: '90%',
        borderRadius: 10
    },
    text: {
        color:'white',
        textAlign:'center',
    },

})