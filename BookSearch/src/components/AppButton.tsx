import { View, Text, Pressable, StyleSheet } from "react-native";


type Props = {
    name: string
    onPress: ()=> void
}


export default function AppButton(props:Props) {




    return(
        <>
        <Pressable
        onPress={props.onPress}
        style={styles.Button}>
        <View>
            <Text style={styles.text}>{props.name}</Text>
        </View>
        </Pressable>
        </>
    )
}


const styles = StyleSheet.create({
    Button: {
    backgroundColor: "#f0d9b5",
    paddingVertical: 12,
    paddingHorizontal: 24,
    borderRadius: 12,
    alignItems: "center",
    borderStyle: "solid",
    borderColor: "#6e3b23",
    borderWidth:5,
    
    },
    text: {
        color: "#1c1917",
    fontSize: 16,
    fontWeight: "600",
    }
})