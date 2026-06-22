/** UI 状态管理 — Zustand */

import { create } from 'zustand';
import type { UnitPreference } from '../types';

interface SettingsState {
  unitPref: UnitPreference;
  language: string;
  setUnitPref: (pref: UnitPreference) => void;
  setLanguage: (lang: string) => void;
}

export const useSettingsStore = create<SettingsState>(set => ({
  unitPref: 'metric',
  language: 'zh-CN',
  setUnitPref: pref => set({ unitPref: pref }),
  setLanguage: lang => set({ language: lang }),
}));
