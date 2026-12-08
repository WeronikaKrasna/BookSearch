import InfoInput from "@/components/InfoInput";
import { useUserStore } from "@/store/useBookStore";
import { MaterialCommunityIcons } from "@expo/vector-icons";
import { useRouter } from "expo-router";
import { useState } from "react";
import { Alert, Button, StyleSheet, TextInput, View, Pressable } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import * as SecureStore from "expo-secure-store"
import Wallpaper from "@/components/wallpaper";
import AppButton from "@/components/AppButton";

export default function register() {

    const router = useRouter();


    const [username, setusername] = useState('');
    const [userpass, setuserpass] = useState('');
    const [repeatpass, setRepeatPass] = useState('');
    

    const [showPassword, setShowPassword] = useState(false);
    const [showRepeatPassword, setShowRepeatPassword] = useState(false);

    const setUserName = useUserStore((state)=>state.give_name)

    const rejestracja = async () => {

        console.log(userpass)
        console.log(repeatpass)

        if(userpass != repeatpass) {
            Alert.alert("Hasla nie zgadzaja sie")
            return
       }

        const response = await fetch("http://192.168.1.230:8090/register", {
        method: "POST",
        headers: {"Content-Type": "application/json",},
        body:JSON.stringify({username, userpass}),
        })

        const text = await response.json()

        if (text.status === "ok") {
            setUserName(username)
            await SecureStore.setItemAsync("userToken", text.token)
            await SecureStore.setItemAsync("userName", username)
            router.replace('/(tabs)')
        }

        else if (text.status === "Blad w zakladaniu konta") {
            Alert.alert("Blad w zakladaniu konta")
        }

        else if (text.status === "Blad hashowanie") {
            Alert.alert("Wystapil blad")
        }

        else if(text.status === "Duplikat_usera") {
            Alert.alert("Uzytkownik o takiej nazwie istnieje")
        }
        else {
             Alert.alert("Nastapil blad. Przepraszamy")
        }

    }

    return(
        <>

        <SafeAreaView style={styles.container}>
            <Wallpaper/>
            <InfoInput
             placeholder='Nazwa Uzytkownika'
             onChangeText={setusername}
            secureTextEntry={false}
            keyboardType="default"
            />

           <View style={styles.passInput}>
            <TextInput
            id={'passInput'}
            placeholder="Haslo"
            onChangeText={setuserpass}
            secureTextEntry={!showPassword}/>

             <Pressable onPress={() => setShowPassword(!showPassword)}>
            <MaterialCommunityIcons
            name={showPassword ? 'eye-off' : 'eye'}
            style={{marginRight: '5%'}}
            /> 
            </Pressable>
            </View>

        
           <View style={styles.passInput}>
            <TextInput
            placeholder="Powtorz haslo"
            onChangeText={setRepeatPass}
            secureTextEntry={!showRepeatPassword}/>


            <Pressable onPress={() => setShowRepeatPassword(!showRepeatPassword)}>
            <MaterialCommunityIcons
            name={showRepeatPassword ? 'eye-off' : 'eye'}
            style={{marginRight: '5%'}}
            /> 
            </Pressable>
            </View>

            <AppButton
            name={'Zarejestruj sie'}
            onPress={rejestracja}/>  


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
    passInput: {
        backgroundColor: 'white',
        flexDirection: 'row',
        display: 'flex',
        justifyContent: 'space-between',
        borderRadius: 10,
        width: '90%',
        height: '10%',
        alignItems: 'center',
        margin: '2%'
    },
    inputs: {
        backgroundColor: 'white',
        width: '90%',
        height: '10%',
        margin: '2%',
        borderRadius: 10
    }
    
})