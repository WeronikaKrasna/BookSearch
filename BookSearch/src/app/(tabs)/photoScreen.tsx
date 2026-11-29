import { StyleSheet, Text, View } from "react-native"
import { SafeAreaView } from "react-native-safe-area-context"


export default function PhotoScreen() {



    return(
        <>
        <SafeAreaView>
        <View> 
            <Text> Miejsce na wybranie photo lub zrobienie go</Text>
        </View>
        </SafeAreaView>
        </>
    )
}



const styles = StyleSheet.create({
    container: {
        backgroundColor: 'black',
        color: 'white',
        
    }
})