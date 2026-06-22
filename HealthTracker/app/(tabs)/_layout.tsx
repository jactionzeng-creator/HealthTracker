import { Tabs } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { View, Text, StyleSheet } from 'react-native';

function TabIcon({ name, label, focused }: { name: keyof typeof Ionicons.glyphMap; label: string; focused: boolean }) {
  return (
    <View style={styles.tabItem}>
      <Ionicons name={name} size={22} color={focused ? '#3498db' : '#95a5a6'} />
      <Text style={[styles.tabLabel, focused && styles.tabLabelActive]}>{label}</Text>
    </View>
  );
}

export default function TabLayout() {
  return (
    <Tabs
      screenOptions={{
        headerStyle: { backgroundColor: '#f0f2f5' },
        headerTitleStyle: { fontWeight: '700', fontSize: 18, color: '#2c3e50' },
        tabBarStyle: { backgroundColor: '#fff', borderTopColor: '#ecf0f1', height: 60, paddingBottom: 8 },
        tabBarShowLabel: false,
        tabBarActiveTintColor: '#3498db',
        tabBarInactiveTintColor: '#95a5a6',
      }}
    >
      <Tabs.Screen
        name="index"
        options={{
          title: '仪表盘',
          tabBarIcon: ({ focused }) => <TabIcon name="home" label="仪表盘" focused={focused} />,
        }}
      />
      <Tabs.Screen
        name="calculator"
        options={{
          title: '计算器',
          tabBarIcon: ({ focused }) => <TabIcon name="calculator" label="计算器" focused={focused} />,
        }}
      />
      <Tabs.Screen
        name="history"
        options={{
          title: '历史记录',
          tabBarIcon: ({ focused }) => <TabIcon name="time" label="历史" focused={focused} />,
        }}
      />
      <Tabs.Screen
        name="profile"
        options={{
          title: '个人资料',
          tabBarIcon: ({ focused }) => <TabIcon name="person" label="我的" focused={focused} />,
        }}
      />
    </Tabs>
  );
}

const styles = StyleSheet.create({
  tabItem: { alignItems: 'center', justifyContent: 'center', paddingTop: 4 },
  tabLabel: { fontSize: 10, color: '#95a5a6', marginTop: 2 },
  tabLabelActive: { color: '#3498db', fontWeight: '600' },
});
