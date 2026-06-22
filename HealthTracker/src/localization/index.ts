import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import zhCN from './zh-CN/common.json';

i18n.use(initReactI18next).init({
  resources: {
    'zh-CN': { common: zhCN },
  },
  lng: 'zh-CN',
  fallbackLng: 'zh-CN',
  interpolation: { escapeValue: false },
  defaultNS: 'common',
});

export default i18n;
