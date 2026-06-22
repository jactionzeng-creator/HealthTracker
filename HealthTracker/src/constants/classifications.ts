// 亚洲-太平洋地区 BMI 分类标准
export const ASIAN_BMI_CATEGORIES = [
  { min: 0, max: 18.5, label: '偏瘦', labelEn: 'Underweight', color: '#3498db' },
  { min: 18.5, max: 23.0, label: '正常', labelEn: 'Normal', color: '#2ecc71' },
  { min: 23.0, max: 25.0, label: '超重', labelEn: 'Overweight', color: '#f39c12' },
  { min: 25.0, max: 30.0, label: '肥胖I级', labelEn: 'Obese Class I', color: '#e67e22' },
  { min: 30.0, max: Infinity, label: '肥胖II级', labelEn: 'Obese Class II', color: '#e74c3c' },
];

// WHO 通用 BMI 分类标准
export const WHO_BMI_CATEGORIES = [
  { min: 0, max: 18.5, label: '偏瘦', labelEn: 'Underweight', color: '#3498db' },
  { min: 18.5, max: 25.0, label: '正常', labelEn: 'Normal', color: '#2ecc71' },
  { min: 25.0, max: 30.0, label: '超重', labelEn: 'Overweight', color: '#f39c12' },
  { min: 30.0, max: 35.0, label: '肥胖I级', labelEn: 'Obese Class I', color: '#e67e22' },
  { min: 35.0, max: 40.0, label: '肥胖II级', labelEn: 'Obese Class II', color: '#e74c3c' },
  { min: 40.0, max: Infinity, label: '肥胖III级', labelEn: 'Obese Class III', color: '#c0392b' },
];

// 美国运动委员会 (ACE) 体脂率分类
export const ACE_BODY_FAT_CATEGORIES_MALE = [
  { min: 0, max: 2, label: '必需脂肪', labelEn: 'Essential Fat', color: '#e74c3c' },
  { min: 2, max: 6, label: '运动员', labelEn: 'Athletes', color: '#2ecc71' },
  { min: 6, max: 14, label: '健身', labelEn: 'Fitness', color: '#27ae60' },
  { min: 14, max: 18, label: '可接受', labelEn: 'Acceptable', color: '#f39c12' },
  { min: 18, max: 25, label: '偏高', labelEn: 'Above Average', color: '#e67e22' },
  { min: 25, max: Infinity, label: '肥胖', labelEn: 'Obese', color: '#e74c3c' },
];

export const ACE_BODY_FAT_CATEGORIES_FEMALE = [
  { min: 0, max: 10, label: '必需脂肪', labelEn: 'Essential Fat', color: '#e74c3c' },
  { min: 10, max: 14, label: '运动员', labelEn: 'Athletes', color: '#2ecc71' },
  { min: 14, max: 21, label: '健身', labelEn: 'Fitness', color: '#27ae60' },
  { min: 21, max: 25, label: '可接受', labelEn: 'Acceptable', color: '#f39c12' },
  { min: 25, max: 32, label: '偏高', labelEn: 'Above Average', color: '#e67e22' },
  { min: 32, max: Infinity, label: '肥胖', labelEn: 'Obese', color: '#e74c3c' },
];
