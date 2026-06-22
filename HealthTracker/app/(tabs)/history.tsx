import { useState, useCallback } from 'react';
import {
  View, Text, FlatList, StyleSheet, Alert, TouchableOpacity, RefreshControl,
} from 'react-native';
import { useFocusEffect } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { Card } from '../../src/components/ui/Card';
import { Button } from '../../src/components/ui/Button';
import {
  getAllMeasurements, deleteMeasurement, getMeasurementById,
} from '../../src/db/database';
import { exportToCsv } from '../../src/services/export';
import type { MeasurementRecord } from '../../src/types';

export default function HistoryScreen() {
  const [records, setRecords] = useState<MeasurementRecord[]>([]);
  const [refreshing, setRefreshing] = useState(false);

  const load = async () => {
    const r = await getAllMeasurements(200);
    setRecords(r);
  };

  useFocusEffect(useCallback(() => { load(); }, []));

  const onRefresh = async () => { setRefreshing(true); await load(); setRefreshing(false); };

  const handleDelete = (id: number) => {
    Alert.alert('确认删除', '确定删除此记录？', [
      { text: '取消', style: 'cancel' },
      {
        text: '删除', style: 'destructive',
        onPress: async () => { await deleteMeasurement(id); load(); },
      },
    ]);
  };

  const handleDetail = async (id: number) => {
    const r = await getMeasurementById(id);
    if (!r) return;
    const bf = r.bodyFatPct != null ? `体脂率: ${r.bodyFatPct.toFixed(1)}%` : '体脂率: 数据不足';
    Alert.alert(`记录 #${r.id}`, [
      `日期: ${r.measuredAt}`,
      `体重: ${r.weightKg}kg  腰围: ${r.waistCm}cm`,
      `颈围: ${r.neckCm ?? '-'}cm  臀围: ${r.hipCm ?? '-'}cm`,
      `BMI: ${r.bmi.toFixed(1)}  BMR: ${r.bmr.toFixed(0)}千卡`,
      bf,
      `阶段: ${r.phase}  备注: ${r.notes ?? '-'}`,
    ].join('\n'));
  };

  const handleExport = async () => {
    if (records.length === 0) { Alert.alert('', '没有数据可导出'); return; }
    try {
      await exportToCsv(records);
      Alert.alert('导出成功', '文件已保存');
    } catch (e) {
      Alert.alert('导出失败', String(e));
    }
  };

  return (
    <View style={styles.container}>
      <View style={styles.topBar}>
        <Text style={styles.counter}>{records.length} 条记录</Text>
        <Button title="导出 CSV" variant="secondary" onPress={handleExport} style={styles.exportBtn} />
      </View>

      <FlatList
        data={records}
        keyExtractor={r => String(r.id)}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
        ListEmptyComponent={<Text style={styles.empty}>暂无记录</Text>}
        renderItem={({ item: r }) => (
          <TouchableOpacity onPress={() => handleDetail(r.id)} activeOpacity={0.7}>
            <Card style={styles.recordCard}>
              <View style={styles.recordHeader}>
                <Text style={styles.recordDate}>{r.measuredAt}</Text>
                <TouchableOpacity onPress={() => handleDelete(r.id)}>
                  <Ionicons name="trash-outline" size={18} color="#e74c3c" />
                </TouchableOpacity>
              </View>
              <View style={styles.recordMetrics}>
                <MiniMetric label="体重" value={`${r.weightKg.toFixed(1)}kg`} />
                <MiniMetric label="BMI" value={r.bmi.toFixed(1)} />
                <MiniMetric label="BMR" value={`${r.bmr.toFixed(0)}`} />
                <MiniMetric
                  label="体脂"
                  value={r.bodyFatPct != null ? `${r.bodyFatPct.toFixed(1)}%` : '-'}
                />
              </View>
              <Text style={styles.recordPhase}>阶段{r.phase} {r.notes ? `· ${r.notes}` : ''}</Text>
            </Card>
          </TouchableOpacity>
        )}
        contentContainerStyle={{ paddingBottom: 40 }}
      />
    </View>
  );
}

function MiniMetric({ label, value }: { label: string; value: string }) {
  return (
    <View style={mmStyle.box}>
      <Text style={mmStyle.value}>{value}</Text>
      <Text style={mmStyle.label}>{label}</Text>
    </View>
  );
}
const mmStyle = StyleSheet.create({
  box: { alignItems: 'center', marginRight: 16 },
  value: { fontSize: 15, fontWeight: '600', color: '#2c3e50' },
  label: { fontSize: 11, color: '#95a5a6', marginTop: 1 },
});

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#f0f2f5', padding: 16 },
  topBar: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 },
  counter: { fontSize: 14, color: '#7f8c8d' },
  exportBtn: { paddingVertical: 8, paddingHorizontal: 14 },
  empty: { textAlign: 'center', color: '#95a5a6', fontSize: 15, marginTop: 60 },
  recordCard: { marginVertical: 4 },
  recordHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 },
  recordDate: { fontSize: 14, fontWeight: '600', color: '#2c3e50' },
  recordMetrics: { flexDirection: 'row', marginBottom: 6 },
  recordPhase: { fontSize: 11, color: '#bdc3c7' },
});
