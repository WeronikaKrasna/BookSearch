import { View, Image, StyleSheet } from "react-native"
import WallpaperImg from "@/assets/images/wallpaper_2.jpg"


export default function Wallpaper() {







    return (
        <>
            <View style={StyleSheet.absoluteFill}>
                <Image
                source={WallpaperImg}
                       resizeMode="cover"
                       style={styles.BackgroundImage}/>
                   </View>
            </>
    )

}

const styles = StyleSheet.create({
    BackgroundImage: {
        width:'100%',
        height:'100%',
        flex:1,
        resizeMode: 'cover',
    //  justifyContent: 'flex-end',
        alignItems: 'center',

    },
})