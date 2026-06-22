import { useState, useCallback } from 'react';
import { View, Text, TextInput, ScrollView, StyleSheet, Alert, TouchableOpacity } from 'react-native';
import { useFocusEffect } from 'expo-router';
import { getProfile, insertMeasurement } from '../../src/db/database';
import { calculateAll } from '../../src/services/calculation';
import type { CalculationResults, UserProfile } from '../../src/types';

export default function CalculatorScreen() {
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [phase, setPhase] = useState<1 | 2>(1);
  const [weight, setWeight] = useState('70');
  const [waist, setWaist] = useState('80');
  const [neck, setNeck] = useState('38');
  const [hip, setHip] = useState('95');
  const [notes, setNotes] = useState('');
  const [results, setResults] = useState<CalculationResults | null>(null);
  const [error, setError] = useState('');

  useFocusEffect(useCallback(() => {
    getProfile().then(p => setProfile(p)).catch(() => {});
  }, []));

  const handleCalculate = () => {
    setError('');
    if (!profile) { Alert.alert('提示', '请先在「我的」页设置个人资料'); return; }

    const w = parseFloat(weight);
    const wa = parseFloat(waist);
    if (isNaN(w) || isNaN(wa) || w <= 0 || wa <= 0) {
      setError('请输入有效的体重和腰围'); return;
    }
    if (w > 500 || wa > 300) { setError('数值超出合理范围'); return; }

    let nVal: number | null = null, hVal: number | null = null;
    if (phase === 2) {
      nVal = parseFloat(neck);
      if (isNaN(nVal) || nVal <= 0) { setError('阶段2需要有效的颈围'); return; }
      if (profile.gender === '女') {
        hVal = parseFloat(hip);
        if (isNaN(hVal) || hVal <= 0) { setError('女性阶段2需要有效的臀围'); return; }
      }
    }

    try {
      const r = calculateAll({
        gender: profile.gender, heightCm: profile.heightCm,
        weightKg: w, waistCm: wa,
        ageOrBirth: profile.dateOfBirth,
        neckCm: nVal, hipCm: hVal,
      });
      setResults(r);
    } catch (e: any) {
      setError('计算出错: ' + (e?.message || String(e)));
    }
  };

  const handleSave = async () => {
    if (!results) { Alert.alert('', '请先计算'); return; }
    try {
      await insertMeasurement({
        measuredAt: new Date().toISOString().slice(0, 10),
        weightKg: results.weightKg, waistCm: results.waistCm,
        bmi: results.bmi, bmr: results.bmr, phase: results.phase,
        neckCm: results.neckCm, hipCm: results.hipCm,
        bodyFatPct: results.bodyFatPct, notes: notes || null,
      });
      Alert.alert('已保存', '测量记录已存入');
    } catch (e: any) {
      Alert.alert('保存失败', e?.message || String(e));
    }
  };

  const isFemale = profile?.gender === '女';
  const r = results;

  return (
    <ScrollView style={s.container} keyboardShouldPersistTaps="handled">
      {/* 阶段切换 */}
      <View style={s.phaseRow}>
        <TouchableOpacity style={[s.phaseBtn, phase===1 && s.phaseOn]} onPress={()=>setPhase(1)}>
          <Text style={[s.phaseTxt, phase===1 && s.phaseTxtOn]}>阶段1 基础</Text>
        </TouchableOpacity>
        <TouchableOpacity style={[s.phaseBtn, phase===2 && s.phaseOn]} onPress={()=>setPhase(2)}>
          <Text style={[s.phaseTxt, phase===2 && s.phaseTxtOn]}>阶段2 海军</Text>
        </TouchableOpacity>
      </View>

      {/* 输入 */}
      <View style={s.card}>
        <Text style={s.title}>测量数据</Text>
        <Row label="体重" val={weight} set={setWeight} unit="kg" />
        <Row label="腰围" val={waist} set={setWaist} unit="cm" hint="肚脐水平" />
        {phase===2 && <Row label="颈围" val={neck} set={setNeck} unit="cm" hint="喉结下方" />}
        {phase===2 && isFemale && <Row label="臀围" val={hip} set={setHip} unit="cm" hint="最宽处" />}
        <View style={s.row}>
          <Text style={s.label}>备注</Text>
          <TextInput style={s.inp} value={notes} onChangeText={setNotes} placeholder="选填" />
        </View>
      </View>

      {/* 按钮 */}
      <View style={s.btnRow}>
        <TouchableOpacity style={[s.pBtn, s.priBtn]} onPress={handleCalculate}>
          <Text style={s.pBtnTxt}>计算</Text>
        </TouchableOpacity>
        <TouchableOpacity style={[s.pBtn, s.secBtn]} onPress={handleSave}>
          <Text style={s.secBtnTxt}>保存</Text>
        </TouchableOpacity>
      </View>

      {error ? <Text style={s.err}>{error}</Text> : null}

      {/* 结果 */}
      {r ? (
        <View style={s.card}>
          <Text style={s.title}>计算结果</Text>
          <Text style={s.meta}>性别:{r.gender} 年龄:{r.ageYears}岁 身高:{r.heightCm}cm</Text>
          <Text style={s.meta}>体重:{r.weightKg}kg 腰围:{r.waistCm}cm</Text>

          <View style={s.hr} />

          {/* BMI */}
          <View style={s.resultRow}>
            <Text style={s.rLabel}>BMI</Text>
            <Text style={s.rVal}>{r.bmi.toFixed(1)}</Text>
            <View style={[s.badge, {backgroundColor: r.bmiCategory.color+'22'}]}>
              <Text style={[s.badgeTxt, {color: r.bmiCategory.color}]}>{r.bmiCategory.label}</Text>
            </View>
          </View>

          {/* BMR */}
          <View style={s.resultRow}>
            <Text style={s.rLabel}>基础代谢</Text>
            <Text style={s.rVal}>{r.bmr.toFixed(0)}</Text>
            <Text style={s.rUnit}>千卡/天</Text>
          </View>

          {/* Ideal Weight */}
          <View style={s.resultRow}>
            <Text style={s.rLabel}>理想体重</Text>
            <Text style={s.rVal}>{r.idealWeight.min}~{r.idealWeight.max}</Text>
            <Text style={s.rUnit}>kg</Text>
          </View>

          <View style={s.hr} />

          {/* Body Fat */}
          {r.bodyFatPct != null ? (
            <>
              <View style={s.resultRow}>
                <Text style={s.rLabel}>体脂率</Text>
                <Text style={[s.rVal, {color:'#e74c3c'}]}>{r.bodyFatPct.toFixed(1)}%</Text>
                {r.bodyFatCategory && (
                  <View style={[s.badge, {backgroundColor: r.bodyFatCategory.color+'22'}]}>
                    <Text style={[s.badgeTxt, {color: r.bodyFatCategory.color}]}>{r.bodyFatCategory.label}</Text>
                  </View>
                )}
              </View>
              <View style={s.resultRow}>
                <Text style={s.rLabel}>脂肪质量</Text>
                <Text style={s.rVal}>{r.fatMassKg?.toFixed(1)}</Text>
                <Text style={s.rUnit}>kg</Text>
              </View>
              <View style={s.resultRow}>
                <Text style={s.rLabel}>瘦体重</Text>
                <Text style={s.rVal}>{r.leanBodyMassKg?.toFixed(1)}</Text>
                <Text style={s.rUnit}>kg</Text>
              </View>
              <Text style={s.fn}>(美国海军方法·阶段{r.phase})</Text>
            </>
          ) : (
            <Text style={s.noData}>体脂率: 需阶段2(输入颈围)才能计算</Text>
          )}
        </View>
      ) : (
        <View style={s.card}>
          <Text style={s.noData}>输入数据后点击「计算」</Text>
        </View>
      )}

      <View style={{height:40}} />
    </ScrollView>
  );
}

// Inline row component
function Row({label, val, set, unit, hint}: {label:string;val:string;set:(v:string)=>void;unit:string;hint?:string}) {
  return (
    <View style={s.row}>
      <Text style={s.label}>{label}</Text>
      <TextInput style={s.inp} value={val} onChangeText={set} keyboardType="decimal-pad" placeholder="0" />
      <Text style={s.u}>{unit}</Text>
      {hint ? <Text style={s.hint}>{hint}</Text> : null}
    </View>
  );
}

const s = StyleSheet.create({
  container: { flex:1, backgroundColor:'#f0f2f5', padding:14 },
  phaseRow: { flexDirection:'row', gap:8, marginBottom:10 },
  phaseBtn: { flex:1, paddingVertical:10, borderRadius:8, alignItems:'center', backgroundColor:'#fff' },
  phaseOn: { backgroundColor:'#3498db' },
  phaseTxt: { fontSize:14, color:'#7f8c8d', fontWeight:'500' },
  phaseTxtOn: { color:'#fff', fontWeight:'600' },
  card: { backgroundColor:'#fff', borderRadius:12, padding:16, marginBottom:10 },
  title: { fontSize:17, fontWeight:'700', color:'#2c3e50', marginBottom:12 },
  row: { flexDirection:'row', alignItems:'center', marginBottom:8 },
  label: { width:50, fontSize:15, color:'#34495e' },
  inp: { flex:1, borderBottomWidth:1, borderBottomColor:'#ddd', fontSize:16, paddingVertical:4, paddingHorizontal:4, color:'#2c3e50' },
  u: { width:28, fontSize:12, color:'#95a5a6', textAlign:'right' },
  hint: { fontSize:10, color:'#bdc3c7', marginLeft:4 },
  btnRow: { flexDirection:'row', gap:10, marginBottom:10 },
  pBtn: { flex:1, paddingVertical:13, borderRadius:10, alignItems:'center' },
  priBtn: { backgroundColor:'#3498db' },
  secBtn: { backgroundColor:'#ecf0f1', borderWidth:1, borderColor:'#bdc3c7' },
  pBtnTxt: { color:'#fff', fontSize:16, fontWeight:'600' },
  secBtnTxt: { color:'#2c3e50', fontSize:16, fontWeight:'600' },
  err: { color:'#e74c3c', fontSize:14, textAlign:'center', marginBottom:10 },
  meta: { fontSize:13, color:'#7f8c8d', marginBottom:1 },
  hr: { height:1, backgroundColor:'#ecf0f1', marginVertical:10 },
  resultRow: { flexDirection:'row', alignItems:'center', marginBottom:6 },
  rLabel: { width:75, fontSize:14, color:'#34495e' },
  rVal: { fontSize:17, fontWeight:'700', color:'#2c3e50', minWidth:50 },
  rUnit: { fontSize:12, color:'#95a5a6', marginLeft:4 },
  badge: { paddingHorizontal:8, paddingVertical:2, borderRadius:6 },
  badgeTxt: { fontSize:12, fontWeight:'600' },
  fn: { fontSize:10, color:'#bdc3c7', textAlign:'center', marginTop:6 },
  noData: { fontSize:14, color:'#95a5a6', textAlign:'center', paddingVertical:8 },
});
