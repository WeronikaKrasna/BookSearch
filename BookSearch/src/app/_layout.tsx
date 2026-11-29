import { Stack } from 'expo-router';


export default function RootLayout() {
  return (
    <Stack>
      {}
      <Stack.Screen 
       name="login" 
       options={{headerShown: false}}
         
      />
      {}
      <Stack.Screen 
        name="index" 
        options={{ title: 'Strona glowna', headerShown: false }} 
      />
      {}
      <Stack.Screen
      name="register"
      options={{headerShown: true}}
      />
      <Stack.Screen
      name='(tabs)'
      options={{headerShown:false}}
      />
      {}
      <Stack.Screen
      name='photoScreen_noLogin'
      options={{headerShown:false}}
      />
      {}
      <Stack.Screen
      name='book_check'
      options={{headerShown:false}}
      />
      {}
      <Stack.Screen
      name='book_review'
      options={{headerShown:false}}
      />
      {}
    </Stack>
  );
}