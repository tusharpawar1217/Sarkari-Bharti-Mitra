import { ProfileFormData } from '../types';

const STORAGE_KEY = 'bharatgov_candidate_profile_v1';

export const DEFAULT_PROFILE: ProfileFormData = {
  name: 'Aspirant',
  date_of_birth: '2000-06-15',
  gender: 'male',
  category: 'obc',
  is_pwd: false,
  disability_type: 'none',
  disability_percentage: undefined,
  is_ex_serviceman: false,
  domicile_state: 'Maharashtra',
  qualifications: [
    {
      level: 'bachelors',
      field: 'Engineering',
      percentage: 72,
    },
  ],
  work_experience_years: 0,
};

export function loadSavedProfile(): ProfileFormData {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return DEFAULT_PROFILE;
    const parsed = JSON.parse(raw);
    return { ...DEFAULT_PROFILE, ...parsed };
  } catch {
    return DEFAULT_PROFILE;
  }
}

export function saveProfile(profile: ProfileFormData): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(profile));
  } catch {
    // Ignore storage quota errors
  }
}
