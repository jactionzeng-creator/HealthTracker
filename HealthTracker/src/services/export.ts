/** CSV 导出服务 */

import * as FileSystem from 'expo-file-system';
import * as Sharing from 'expo-sharing';
import type { MeasurementRecord } from '../types';

export async function exportToCsv(records: MeasurementRecord[]): Promise<string> {
  if (records.length === 0) throw new Error('No data to export');

  const headers = [
    '日期', '体重(kg)', '腰围(cm)', '颈围(cm)', '臀围(cm)',
    'BMI', 'BMR(千卡/天)', '体脂率(%)', '阶段', '备注',
  ];

  const rows = records.map(r => [
    r.measuredAt,
    r.weightKg,
    r.waistCm,
    r.neckCm ?? '',
    r.hipCm ?? '',
    r.bmi,
    r.bmr,
    r.bodyFatPct ?? '',
    r.phase,
    r.notes ?? '',
  ].join(','));

  const csv = '﻿' + headers.join(',') + '\n' + rows.join('\n');
  const filePath = FileSystem.cacheDirectory + 'health_data.csv';
  await FileSystem.writeAsStringAsync(filePath, csv, { encoding: FileSystem.EncodingType.UTF8 });

  if (await Sharing.isAvailableAsync()) {
    await Sharing.shareAsync(filePath);
  }

  return filePath;
}
