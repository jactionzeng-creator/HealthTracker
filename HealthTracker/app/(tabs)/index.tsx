import { useState, useCallback } from 'react';
import { View, Text, ScrollView, StyleSheet, TouchableOpacity, RefreshControl } from 'react-native';
import { useFocusEffect, router } from 'expo-router';
import { getProfile, getLatestMeasurement, getMeasurementCount } from '../../src/db/database';
import type { UserProfile, MeasurementRecord } from '../../src/types';

export default function Dashboard() {
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [latest, setLatest] = useState<MeasurementRecord | null>(null);
  const [count, setCount] = useState(0);
  const [refreshing, setRefreshing] = useState(false);

  const load = async () => {
    try {
      const [p, l, c] = await Promise.all([getProfile(), getLatestMeasurement(), getMeasurementCount()]);
      setProfile(p); setLatest(l); setCount(c);
    } catch {}
  };

  useFocusEffect(useCallback(() => { load(); }, []));

  return (
    <ScrollView style={st.body} refreshControl={<RefreshControl refreshing={refreshing} onRefresh={async()=>{setRefreshing(true);await load();setRefreshing(false)}} />}>
      {!profile ? (
        <View style={st.welcome}>
          <Text style={st.welcomeTitle}>欢迎使用体质测量</Text>
          <Text style={st.welcomeSub}>请先设置个人资料</Text>
          <TouchableOpacity style={st.btn} onPress={()=>router.navigate('/(tabs)/profile')}>
            <Text style={st.btnTxt}>设置资料</Text>
          </TouchableOpacity>
        </View>
      ) : (
        <>
          <View style={st.card}>
            <Text style={st.title}>个人概览</Text>
            <Text style={st.info}>性别: {profile.gender}  身高: {profile.heightCm} cm</Text>
          </View>

          {latest ? (
            <View style={st.card}>
              <Text style={st.title}>最新测量 ({latest.measuredAt})</Text>
              <View style={st.grid}>
                <MetricBox label="BMI" value={latest.bmi.toFixed(1)} color="#3498db" />
                <MetricBox label="BMR" value={latest.bmr.toFixed(0)} unit="千卡" color="#27ae60" />
                <MetricBox label="体脂率" value={latest.bodyFatPct!=null ? `${latest.bodyFatPct.toFixed(1)}%` : '-'} color="#e67e22" />
                <MetricBox label="体重" value={latest.weightKg.toFixed(1)} unit="kg" color="#2c3e50" />
              </View>
              <TouchableOpacity style={st.linkBtn} onPress={()=>router.navigate('/(tabs)/history')}>
                <Text style={st.linkTxt}>查看全部历史 →</Text>
              </TouchableOpacity>
            </View>
          ) : (
            <View style={st.card}>
              <Text style={st.title}>开始记录</Text>
              <Text style={st.empty}>还没有测量记录</Text>
              <TouchableOpacity style={st.btn} onPress={()=>router.navigate('/(tabs)/calculator')}>
                <Text style={st.btnTxt}>去计算器</Text>
              </TouchableOpacity>
            </View>
          )}

          <View style={st.card}>
            <Text style={st.title}>统计</Text>
            <Text style={st.info}>共 {count} 条测量记录</Text>
          </View>
        </>
      )}
    </ScrollView>
  );
}

function MetricBox({label,value,unit,color}:{label:string;value:string;unit?:string;color:string}) {
  return (
    <View style={[mb.box,{backgroundColor:color+'10'}]}>
      <Text style={[mb.val,{color}]}>{value}</Text>
      <Text style={mb.lbl}>{label}</Text>
      {unit ? <Text style={mb.u}>{unit}</Text> : null}
    </View>
  );
}
const mb = StyleSheet.create({
  box: { flex:1, alignItems:'center', paddingVertical:10, borderRadius:8, margin:4, minWidth:70 },
  val: { fontSize:22, fontWeight:'700' },
  lbl: { fontSize:11, color:'#7f8c8d', marginTop:2 },
  u: { fontSize:10, color:'#95a5a6' },
});

const st = StyleSheet.create({
  body: { flex:1, backgroundColor:'#f0f2f5', padding:14 },
  welcome: { backgroundColor:'#fff', borderRadius:12, padding:32, alignItems:'center', marginTop:40 },
  welcomeTitle: { fontSize:22, fontWeight:'700', color:'#2c3e50', marginBottom:8 },
  welcomeSub: { fontSize:15, color:'#7f8c8d', marginBottom:20 },
  btn: { backgroundColor:'#3498db', paddingVertical:12, paddingHorizontal:32, borderRadius:8 },
  btnTxt: { color:'#fff', fontSize:16, fontWeight:'600' },
  card: { backgroundColor:'#fff', borderRadius:12, padding:16, marginBottom:10 },
  title: { fontSize:17, fontWeight:'700', color:'#2c3e50', marginBottom:10 },
  info: { fontSize:15, color:'#34495e' },
  grid: { flexDirection:'row', flexWrap:'wrap', marginBottom:6 },
  empty: { fontSize:14, color:'#95a5a6', marginBottom:12 },
  linkBtn: { marginTop:8 },
  linkTxt: { color:'#3498db', fontSize:14, fontWeight:'500' },
});
