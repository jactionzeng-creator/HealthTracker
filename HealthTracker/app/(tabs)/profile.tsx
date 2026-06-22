import { useState, useCallback } from 'react';
import { View, Text, TextInput, ScrollView, StyleSheet, Alert, TouchableOpacity } from 'react-native';
import { useFocusEffect } from 'expo-router';
import { getProfile, saveProfile, getAllMeasurements } from '../../src/db/database';
import { exportToCsv } from '../../src/services/export';
import type { UserProfile } from '../../src/types';

export default function ProfileScreen() {
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [gender, setGender] = useState<'男'|'女'>('男');
  const [birthY, setBirthY] = useState('1990');
  const [birthM, setBirthM] = useState('6');
  const [birthD, setBirthD] = useState('15');
  const [height, setHeight] = useState('170');
  const [unit, setUnit] = useState<'metric'|'imperial'>('metric');
  const [msg, setMsg] = useState('');

  useFocusEffect(useCallback(() => {
    getProfile().then(p => {
      if (p) {
        setProfile(p); setGender(p.gender as any); setUnit((p as any).unitPref || 'metric');
        const d = new Date(p.dateOfBirth);
        setBirthY(String(d.getFullYear())); setBirthM(String(d.getMonth()+1)); setBirthD(String(d.getDate()));
        setHeight(String(p.heightCm));
      }
    }).catch(() => {});
  }, []));

  const handleSave = async () => {
    const h = parseFloat(height);
    if (isNaN(h) || h<=0 || h>300) { Alert.alert('错误','身高需1-300'); return; }
    const dob = `${parseInt(birthY)}-${String(parseInt(birthM)).padStart(2,'0')}-${String(parseInt(birthD)).padStart(2,'0')}`;
    try {
      await saveProfile(gender, dob, h, unit);
      setMsg('已保存'); Alert.alert('成功','个人资料已保存');
    } catch (e: any) { Alert.alert('失败', e?.message||String(e)); }
  };

  const handleExport = async () => {
    try {
      const records = await getAllMeasurements(10000);
      if (records.length===0) { Alert.alert('','无数据'); return; }
      await exportToCsv(records);
    } catch (e: any) { Alert.alert('失败', e?.message||String(e)); }
  };

  return (
    <ScrollView style={st.container} keyboardShouldPersistTaps="handled">
      <View style={st.card}>
        <Text style={st.title}>基本信息</Text>

        <Text style={st.lbl}>性别</Text>
        <View style={st.togRow}>
          <Tog label="男" active={gender==='男'} onPress={()=>setGender('男')} />
          <Tog label="女" active={gender==='女'} onPress={()=>setGender('女')} />
        </View>

        <Text style={[st.lbl,{marginTop:12}]}>出生日期</Text>
        <View style={st.dobRow}>
          <TextInput style={st.dobInp} value={birthY} onChangeText={setBirthY} keyboardType="number-pad" maxLength={4} />
          <Text style={st.dobSep}>年</Text>
          <TextInput style={[st.dobInp,{width:38}]} value={birthM} onChangeText={setBirthM} keyboardType="number-pad" maxLength={2} />
          <Text style={st.dobSep}>月</Text>
          <TextInput style={[st.dobInp,{width:38}]} value={birthD} onChangeText={setBirthD} keyboardType="number-pad" maxLength={2} />
          <Text style={st.dobSep}>日</Text>
        </View>

        <Text style={[st.lbl,{marginTop:12}]}>身高 (cm)</Text>
        <TextInput style={st.inp} value={height} onChangeText={setHeight} keyboardType="decimal-pad" />
      </View>

      <View style={st.card}>
        <Text style={st.title}>单位偏好</Text>
        <View style={st.togRow}>
          <Tog label="公制 cm/kg" active={unit==='metric'} onPress={()=>setUnit('metric')} />
          <Tog label="英制 in/lbs" active={unit==='imperial'} onPress={()=>setUnit('imperial')} />
        </View>
      </View>

      <TouchableOpacity style={st.saveBtn} onPress={handleSave}>
        <Text style={st.saveBtnTxt}>保存资料</Text>
      </TouchableOpacity>
      {msg ? <Text style={st.msg}>{msg}</Text> : null}

      <View style={st.card}>
        <Text style={st.title}>数据管理</Text>
        <TouchableOpacity style={st.expBtn} onPress={handleExport}>
          <Text style={st.expBtnTxt}>导出 CSV</Text>
        </TouchableOpacity>
      </View>

      <View style={st.card}>
        <Text style={st.title}>关于</Text>
        <Text style={st.about}>体质测量 v1.0</Text>
        <Text style={st.aboutSub}>美国海军方法 · Mifflin-St Jeor</Text>
        <Text style={st.aboutSub}>亚洲-太平洋 BMI 分类</Text>
      </View>
      <View style={{height:40}} />
    </ScrollView>
  );
}

function Tog({label, active, onPress}:{label:string;active:boolean;onPress:()=>void}) {
  return (
    <TouchableOpacity style={[st.togBtn, active && st.togOn]} onPress={onPress}>
      <Text style={[st.togTxt, active && st.togTxtOn]}>{label}</Text>
    </TouchableOpacity>
  );
}

const st = StyleSheet.create({
  container: { flex:1, backgroundColor:'#f0f2f5', padding:14 },
  card: { backgroundColor:'#fff', borderRadius:12, padding:16, marginBottom:10 },
  title: { fontSize:17, fontWeight:'700', color:'#2c3e50', marginBottom:12 },
  lbl: { fontSize:14, color:'#7f8c8d', marginBottom:6 },
  togRow: { flexDirection:'row', gap:8 },
  togBtn: { flex:1, paddingVertical:10, borderRadius:8, alignItems:'center', backgroundColor:'#ecf0f1' },
  togOn: { backgroundColor:'#3498db' },
  togTxt: { fontSize:14, color:'#7f8c8d', fontWeight:'500' },
  togTxtOn: { color:'#fff', fontWeight:'600' },
  dobRow: { flexDirection:'row', alignItems:'center', gap:4 },
  dobInp: { borderBottomWidth:1, borderBottomColor:'#ddd', fontSize:16, paddingVertical:4, width:55, textAlign:'center', color:'#2c3e50' },
  dobSep: { fontSize:14, color:'#7f8c8d' },
  inp: { borderBottomWidth:1, borderBottomColor:'#ddd', fontSize:16, paddingVertical:6, color:'#2c3e50' },
  saveBtn: { backgroundColor:'#3498db', paddingVertical:14, borderRadius:10, alignItems:'center', marginBottom:10 },
  saveBtnTxt: { color:'#fff', fontSize:16, fontWeight:'600' },
  msg: { color:'#27ae60', fontSize:13, textAlign:'center', marginBottom:10 },
  expBtn: { backgroundColor:'#ecf0f1', paddingVertical:10, borderRadius:8, alignItems:'center' },
  expBtnTxt: { color:'#2c3e50', fontSize:14, fontWeight:'600' },
  about: { fontSize:15, color:'#2c3e50', marginBottom:4 },
  aboutSub: { fontSize:12, color:'#95a5a6' },
});
