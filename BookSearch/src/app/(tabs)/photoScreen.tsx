import { use, useRef, useState} from "react"
import { Text, StyleSheet, Button, View, Image } from "react-native"
import { SafeAreaView } from "react-native-safe-area-context"
import {CameraView, useCameraPermissions} from "expo-camera"
import { useBookStore } from "@/store/useBookStore"
import { useRouter } from "expo-router"
import * as ImagePicker from "expo-image-picker"
import AppButton from "@/components/AppButton"
import Wallpaper from "@/components/wallpaper"
import { useIsFocused } from "expo-router"

export default function photoScreen() {

    const [permission, requestPermission] = useCameraPermissions(false)
    const [selectedImage, setSelectedImage] = useState<string | undefined>(undefined)
    
    const useCam = useRef<CameraView>(null)

    const add_uri = useBookStore((state)=> state.add)

    const router = useRouter()
    const isFocused = useIsFocused()
    

    if(!permission?.granted) {
        return (
        <View style={styles.permissionContainer}>
        <Text style={styles.message}>
          Potrzebujemy dostępu do aparatu, aby zrobić zdjęcie okładki książki.
        </Text>
        <Button onPress={requestPermission} title="Przyznaj dostęp" />
      </View>
    );
    }

    const make_photo = async () => {

        if(!useCam.current) return;

     const photo = await useCam.current.takePictureAsync({
      quality: 0.7,
    })
      if (photo?.uri) {
        add_uri(photo.uri); 
        router.replace('/book_check')
       }
    }
    
 
    const select_photo = async () => {
      const result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ['images'],
      allowsEditing: false,
      quality: 1,
      allowsMultipleSelection: false,
    });

    if (!result.canceled && result.assets.length > 0) {
      console.log(result)
        setSelectedImage(result.assets[0].uri)
          add_uri(result.assets[0].uri)
          router.replace('/book_check')
    } else {
      alert('Zdjecie nie zostalo wybrane');
    }
    }
  
  

   return(
    <>
    <SafeAreaView style={styles.container}>
    <Wallpaper/>
    <Text>Skanowanie okładki ksiazki</Text>
    <CameraView ref={useCam} style={{ flex: 1, width: '100%' }} facing="back"  active={isFocused}/>
    <View style={styles.buttons}>
    <AppButton
    name="Zrob zdjecie"
    onPress={make_photo}/>

    <AppButton
    name="Wybierz zdjecie"
    onPress={select_photo}/>
    </View>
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
    permissionContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 24,
    backgroundColor: '#fff',
  },
  message: { textAlign: 'center', marginBottom: 16, fontSize: 16 },
  camera: { flex: 1 },
  captureContainer: {
    flex: 1,
    justifyContent: 'flex-end',
    alignItems: 'center',
  },
  buttons: {
    flexDirection:"row",
    justifyContent:"space-between",
    alignItems:"center",
    width:"90%",
    marginTop:"5%"
  }

})