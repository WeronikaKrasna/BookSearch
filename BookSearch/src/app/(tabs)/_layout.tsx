import { Ionicons } from '@expo/vector-icons';
import { Tabs } from 'expo-router';
import AntDesign from '@expo/vector-icons/AntDesign';


export default function MyTabs() {
  return (
    <Tabs screenOptions={{ headerShown: false, tabBarActiveTintColor: '#4F46E5' }}>
      <Tabs.Screen 
        name="profile" 
        options={{ 
          title: 'profile',
          tabBarIcon: ({ color, size }) => (
            <Ionicons name="person-outline" size={size} color={color as string} />
          ),
        }} 
      />
            <Tabs.Screen 
        name="index" 
        options={{ 
          title: 'Home',
          tabBarIcon: ({ color, size }) => (
            <Ionicons name="home-outline" size={size} color={color as string}/>
          ),
        }} 
      />
      <Tabs.Screen
      name="photoScreen"
      options={{
        title:"photoScreen",
        tabBarIcon: ({size, color  }) => (
        <AntDesign name="scan" size={size} color={color as string} />
        ),
      }}
         />
    </Tabs>
  );
}