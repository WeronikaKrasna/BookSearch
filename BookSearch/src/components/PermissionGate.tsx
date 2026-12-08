import {View, StyleSheet, Button, Text } from "react-native"

type Props =  {
    value:string,
    onPress: () => void
    name:string
}


export default function NoLogged_View(props: Props) {





    return (
        <View style={styles.Container}>
        <Text style={styles.message}>
          {props.value}
        </Text>
        <Button onPress={props.onPress} title={props.name} />
      </View>
    );
}

const styles = StyleSheet.create({
    Container: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 24,
    backgroundColor: '#fff',
    },
    message: {
    textAlign: 'center', 
    marginBottom: 16, 
    fontSize: 16 
},
    
})