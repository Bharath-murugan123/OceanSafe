// ─────────────────────────────────────────────
// OCEANSAFE FISHERMEN APP - MAIN ENTRY POINT
// ─────────────────────────────────────────────

import React from 'react';
import { StatusBar } from 'expo-status-bar';
import { NavigationContainer } from '@react-navigation/native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { Text, View } from 'react-native';

import HomeScreen    from './src/screens/HomeScreen';
import ZonesScreen   from './src/screens/ZonesScreen';
import SpeciesScreen from './src/screens/SpeciesScreen';

const Tab = createBottomTabNavigator();

function TabIcon({ label, focused }) {
  const icons = {
    'Home':    focused ? '🏠' : '🏡',
    'Zones':   focused ? '🗺️' : '🗺',
    'Species': focused ? '🐢' : '🐠',
  };
  return <Text style={{ fontSize: 22 }}>{icons[label] || '📍'}</Text>;
}

export default function App() {
  return (
    <NavigationContainer>
      <StatusBar style="light" backgroundColor="#0a3d6b" />
      <Tab.Navigator
        screenOptions={({ route }) => ({
          tabBarIcon: ({ focused }) => (
            <TabIcon label={route.name} focused={focused} />
          ),
          tabBarActiveTintColor:   '#0a3d6b',
          tabBarInactiveTintColor: '#999',
          tabBarStyle: {
            backgroundColor: '#fff',
            borderTopWidth: 1,
            borderTopColor: '#e0e0e0',
            height: 65,
            paddingBottom: 8,
          },
          tabBarLabelStyle: { fontSize: 12, fontWeight: '600' },
          headerStyle:      { backgroundColor: '#0a3d6b' },
          headerTintColor:  '#fff',
          headerTitleStyle: { fontWeight: 'bold', fontSize: 18 },
        })}
      >
        <Tab.Screen
          name="Home"
          component={HomeScreen}
          options={{ title: '🌊 OceanSafe' }}
        />
        <Tab.Screen
          name="Zones"
          component={ZonesScreen}
          options={{ title: 'Zone Status' }}
        />
        <Tab.Screen
          name="Species"
          component={SpeciesScreen}
          options={{ title: 'Species Advisory' }}
        />
      </Tab.Navigator>
    </NavigationContainer>
  );
}
