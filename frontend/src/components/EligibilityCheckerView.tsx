import React, { useState } from 'react';
import {
  FiCheckCircle,
  FiXCircle,
  FiDownload,
  FiShield,
  FiFileText,
  FiActivity,
} from 'react-icons/fi';
import { toast } from 'react-toastify';
import {
  DocumentEligibilityResponse,
  EducationLevel,
  PhysicalCheckResult,
  ProfileCategory,
  ProfileFormData,
  ProfileGender,
} from '../types';
import { apiService } from '../services/api';
import { loadSavedProfile, saveProfile } from '../utils/profileStorage';

interface EligibilityCheckerViewProps {
  documentId?: string | null;
}

const EligibilityCheckerView: React.FC<EligibilityCheckerViewProps> = ({ documentId }) => {
  const [profile, setProfile] = useState<ProfileFormData>(loadSavedProfile);
  const [customTitle, setCustomTitle] = useState('Central Government Recruitment');
  const [minAge, setMinAge] = useState(18);
  const [maxAge, setMaxAge] = useState(30);
  const [reqLevel, setReqLevel] = useState<EducationLevel>('bachelors');

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<DocumentEligibilityResponse | null>(null);

  // Physical standards state (GovtJobsAI-inspired)
  const [showPhysical, setShowPhysical] = useState(false);
  const [forceType, setForceType] = useState('capf_constable');
  const [heightCm, setHeightCm] = useState(171);
  const [weightKg, setWeightKg] = useState(65);
  const [chestUnexp, setChestUnexp] = useState(81);
  const [chestExp, setChestExp] = useState(87);
  const [isHillArea, setIsHillArea] = useState(false);
  const [physicalResult, setPhysicalResult] = useState<PhysicalCheckResult | null>(null);
  const [physicalLoading, setPhysicalLoading] = useState(false);

  const updateProfile = (patch: Partial<ProfileFormData>) => {
    const next = { ...profile, ...patch };
    setProfile(next);
    saveProfile(next);
  };

  const handleCheckEligibility = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const payload: ProfileFormData = {
        ...profile,
        disability_type: profile.is_pwd ? profile.disability_type || 'locomotor' : 'none',
        disability_percentage: profile.is_pwd ? profile.disability_percentage ?? 40 : undefined,
      };
      saveProfile(payload);

      const res = documentId
        ? await apiService.checkDocumentEligibility(documentId, payload)
        : await apiService.checkStandaloneEligibility(payload, {
            job_title: customTitle,
            age_rule: { min_age: minAge, max_age: maxAge },
            qualification_rule: {
              required_level: reqLevel,
              required_fields: [],
              allow_higher: true,
            },
          });
      setResult(res);
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Eligibility check failed');
    } finally {
      setLoading(false);
    }
  };

  const handlePhysicalCheck = async () => {
    setPhysicalLoading(true);
    try {
      const res = await apiService.checkPhysicalStandards({
        force_type: forceType,
        gender: profile.gender,
        category: profile.category,
        is_hill_area: isHillArea,
        height_cm: heightCm,
        weight_kg: weightKg,
        chest_unexpanded_cm: chestUnexp,
        chest_expanded_cm: chestExp,
      });
      setPhysicalResult(res);
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Physical check failed');
    } finally {
      setPhysicalLoading(false);
    }
  };

  const handleDownloadReport = async (format: 'html' | 'markdown' | 'json') => {
    try {
      const blob = await apiService.downloadEligibilityReport({
        format,
        profile_data: {
          ...profile,
          disability_type: profile.is_pwd ? profile.disability_type || 'locomotor' : 'none',
          disability_percentage: profile.is_pwd ? profile.disability_percentage ?? 40 : undefined,
        },
        document_id: documentId || undefined,
        job_title: customTitle,
        min_age: minAge,
        max_age: maxAge,
        required_level: reqLevel,
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `eligibility_report.${format === 'markdown' ? 'md' : format}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Could not generate report');
    }
  };

  const qual = profile.qualifications[0] || { level: 'bachelors', field: 'Engineering', percentage: 70 };

  return (
    <div className="space-y-6">
      <div className="bg-white/90 backdrop-blur-sm rounded-2xl shadow-lg border border-gray-200/70 p-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-6">
          <div>
            <h3 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
              <FiShield className="text-green-600" />
              {documentId
                ? 'Document Eligibility & Relaxation Checker'
                : 'AI Eligibility, Age Relaxation & Physical Calculator'}
            </h3>
            <p className="text-sm text-gray-600 mt-1">
              {documentId
                ? 'Automatically evaluates your profile against the extracted notice rules and category relaxations.'
                : 'Calculate exact age as of cutoff, apply SC/ST/OBC/PwBD/ExSM relaxations, and get your document checklist.'}
            </p>
          </div>
          <button
            type="button"
            onClick={() => setShowPhysical((v) => !v)}
            className="px-4 py-2 text-sm font-semibold rounded-xl border border-orange-300 bg-orange-50 text-orange-700 hover:bg-orange-100 transition-colors flex items-center gap-2"
          >
            <FiActivity />
            {showPhysical ? 'Hide Physical Standards' : 'Defence / Police Physical Check'}
          </button>
        </div>

        <form onSubmit={handleCheckEligibility} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Full Name</label>
              <input
                type="text"
                value={profile.name}
                onChange={(e) => updateProfile({ name: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Date of Birth</label>
              <input
                type="date"
                value={profile.date_of_birth}
                onChange={(e) => updateProfile({ date_of_birth: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Category</label>
              <select
                value={profile.category}
                onChange={(e) => updateProfile({ category: e.target.value as ProfileCategory })}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500"
              >
                <option value="general">General (UR)</option>
                <option value="obc">OBC (NCL) (+3 yrs)</option>
                <option value="sc">SC (+5 yrs)</option>
                <option value="st">ST (+5 yrs)</option>
                <option value="ews">EWS</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Gender</label>
              <select
                value={profile.gender}
                onChange={(e) => updateProfile({ gender: e.target.value as ProfileGender })}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500"
              >
                <option value="male">Male</option>
                <option value="female">Female</option>
                <option value="other">Other</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Highest Qualification
              </label>
              <select
                value={qual.level}
                onChange={(e) =>
                  updateProfile({
                    qualifications: [{ ...qual, level: e.target.value as EducationLevel }],
                  })
                }
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500"
              >
                <option value="high_school">10th Pass (High School)</option>
                <option value="intermediate">12th Pass (Intermediate)</option>
                <option value="diploma">Diploma</option>
                <option value="bachelors">Bachelor&apos;s Degree</option>
                <option value="masters">Master&apos;s Degree</option>
                <option value="doctorate">Doctorate (PhD)</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Domicile State
              </label>
              <input
                type="text"
                value={profile.domicile_state}
                onChange={(e) => updateProfile({ domicile_state: e.target.value })}
                placeholder="e.g. Maharashtra"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500"
              />
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-6 pt-1">
            <label className="inline-flex items-center gap-2 text-sm text-gray-700 cursor-pointer">
              <input
                type="checkbox"
                checked={profile.is_pwd}
                onChange={(e) =>
                  updateProfile({
                    is_pwd: e.target.checked,
                    disability_type: e.target.checked ? 'locomotor' : 'none',
                    disability_percentage: e.target.checked ? 40 : undefined,
                  })
                }
                className="rounded text-orange-600"
              />
              PwBD Candidate (40%+ disability, +10 to +15 yrs relaxation)
            </label>

            <label className="inline-flex items-center gap-2 text-sm text-gray-700 cursor-pointer">
              <input
                type="checkbox"
                checked={profile.is_ex_serviceman}
                onChange={(e) => updateProfile({ is_ex_serviceman: e.target.checked })}
                className="rounded text-orange-600"
              />
              Ex-Serviceman (+5 yrs relaxation)
            </label>
          </div>

          {!documentId && (
            <div className="p-4 bg-gray-50 rounded-xl border border-gray-200 grid grid-cols-1 md:grid-cols-4 gap-4">
              <div className="md:col-span-2">
                <label className="block text-xs font-semibold text-gray-600 uppercase mb-1">
                  Target Post / Exam Title
                </label>
                <input
                  type="text"
                  value={customTitle}
                  onChange={(e) => setCustomTitle(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-gray-600 uppercase mb-1">
                  General Age Limit (Min - Max)
                </label>
                <div className="flex gap-2">
                  <input
                    type="number"
                    min={18}
                    max={60}
                    value={minAge}
                    onChange={(e) => setMinAge(Number(e.target.value))}
                    className="w-1/2 px-2 py-2 border border-gray-300 rounded-lg text-sm"
                  />
                  <input
                    type="number"
                    min={18}
                    max={65}
                    value={maxAge}
                    onChange={(e) => setMaxAge(Number(e.target.value))}
                    className="w-1/2 px-2 py-2 border border-gray-300 rounded-lg text-sm"
                  />
                </div>
              </div>
              <div>
                <label className="block text-xs font-semibold text-gray-600 uppercase mb-1">
                  Required Education
                </label>
                <select
                  value={reqLevel}
                  onChange={(e) => setReqLevel(e.target.value as EducationLevel)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
                >
                  <option value="high_school">10th Pass</option>
                  <option value="intermediate">12th Pass</option>
                  <option value="diploma">Diploma</option>
                  <option value="bachelors">Bachelor&apos;s</option>
                  <option value="masters">Master&apos;s</option>
                </select>
              </div>
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="px-6 py-3 bg-gradient-to-r from-green-600 to-green-500 text-white font-semibold rounded-xl shadow hover:from-green-700 hover:to-green-600 transition-all disabled:opacity-60"
          >
            {loading ? 'Checking Eligibility...' : 'Check Eligibility & Relaxations'}
          </button>
        </form>
      </div>

      {/* Physical Standards Calculator */}
      {showPhysical && (
        <div className="bg-white/90 backdrop-blur-sm rounded-2xl shadow-lg border border-orange-200 p-6">
          <h4 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
            <FiActivity className="text-orange-600" />
            Physical Standards & PET Checker (Police / CAPF / Defence)
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-5 gap-4 mb-4">
            <div className="md:col-span-2">
              <label className="block text-xs font-semibold text-gray-600 mb-1">Force / Cadre</label>
              <select
                value={forceType}
                onChange={(e) => setForceType(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
              >
                <option value="capf_constable">CAPF / SSC GD / SSB Constable</option>
                <option value="state_police_si">State Police SI / Constable</option>
                <option value="cds_nda_defence">Indian Army / Defence Entry</option>
                <option value="rpf_constable">Railway Protection Force (RPF)</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-gray-600 mb-1">Height (cm)</label>
              <input
                type="number"
                step="0.5"
                value={heightCm}
                onChange={(e) => setHeightCm(Number(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-gray-600 mb-1">Weight (kg)</label>
              <input
                type="number"
                step="0.5"
                value={weightKg}
                onChange={(e) => setWeightKg(Number(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
              />
            </div>
            {profile.gender === 'male' && (
              <div>
                <label className="block text-xs font-semibold text-gray-600 mb-1">
                  Chest (Unexp / Exp cm)
                </label>
                <div className="flex gap-1">
                  <input
                    type="number"
                    value={chestUnexp}
                    onChange={(e) => setChestUnexp(Number(e.target.value))}
                    className="w-1/2 px-2 py-2 border border-gray-300 rounded-lg text-sm"
                  />
                  <input
                    type="number"
                    value={chestExp}
                    onChange={(e) => setChestExp(Number(e.target.value))}
                    className="w-1/2 px-2 py-2 border border-gray-300 rounded-lg text-sm"
                  />
                </div>
              </div>
            )}
          </div>

          <div className="flex flex-wrap items-center justify-between gap-4">
            <label className="inline-flex items-center gap-2 text-sm text-gray-700 cursor-pointer">
              <input
                type="checkbox"
                checked={isHillArea}
                onChange={(e) => setIsHillArea(e.target.checked)}
                className="rounded text-orange-600"
              />
              Hill Area / Special Region Relaxation (Garhwal, Kumaon, NE, J&K, etc.)
            </label>
            <button
              type="button"
              onClick={handlePhysicalCheck}
              disabled={physicalLoading}
              className="px-5 py-2 bg-orange-600 text-white text-sm font-semibold rounded-xl hover:bg-orange-700 transition-colors"
            >
              {physicalLoading ? 'Checking...' : 'Verify Physical Standards'}
            </button>
          </div>

          {physicalResult && (
            <div className="mt-5 p-4 rounded-xl border bg-gray-50 space-y-3">
              <div className="flex items-center justify-between">
                <span className="font-bold text-gray-900">{physicalResult.force_label}</span>
                <span
                  className={`px-3 py-1 rounded-full text-xs font-bold ${
                    physicalResult.eligible
                      ? 'bg-green-100 text-green-800'
                      : 'bg-red-100 text-red-800'
                  }`}
                >
                  {physicalResult.eligible ? 'MEETS PHYSICAL STANDARDS' : 'BELOW STANDARD'}
                </span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {physicalResult.checks.map((c, idx) => (
                  <div
                    key={idx}
                    className="p-3 bg-white rounded-lg border flex items-center justify-between text-sm"
                  >
                    <div>
                      <p className="font-semibold text-gray-800">{c.metric}</p>
                      <p className="text-xs text-gray-500">
                        Required: {c.required} {c.relaxation_cm > 0 && `(-${c.relaxation_cm} cm relaxed)`}
                      </p>
                    </div>
                    <div className="text-right">
                      <span className="font-bold text-gray-900 mr-2">{c.candidate}</span>
                      {c.eligible ? (
                        <FiCheckCircle className="inline text-green-600" />
                      ) : (
                        <FiXCircle className="inline text-red-600" />
                      )}
                    </div>
                  </div>
                ))}
              </div>
              <p className="text-xs text-gray-600">
                <strong>PET Benchmark:</strong> {physicalResult.pet_benchmark}
              </p>
            </div>
          )}
        </div>
      )}

      {/* Eligibility Result */}
      {result && (
        <div className="bg-white/90 backdrop-blur-sm rounded-2xl shadow-lg border border-gray-200 p-6 space-y-6">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b pb-4">
            <div className="flex items-center gap-3">
              {result.result.eligible ? (
                <FiCheckCircle className="text-3xl text-green-600 flex-shrink-0" />
              ) : (
                <FiXCircle className="text-3xl text-red-600 flex-shrink-0" />
              )}
              <div>
                <h4 className="text-xl font-bold text-gray-900">
                  {result.result.eligible ? 'Eligible' : 'Not Eligible'} — {result.result.job_title}
                </h4>
                <p className="text-sm text-gray-600">
                  Candidate: {result.result.candidate_name} • Confidence:{' '}
                  {(result.result.confidence * 100).toFixed(0)}%
                </p>
              </div>
            </div>

            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => handleDownloadReport('html')}
                className="px-3 py-2 text-xs font-semibold bg-blue-50 text-blue-700 rounded-lg border border-blue-200 hover:bg-blue-100 flex items-center gap-1"
              >
                <FiDownload /> HTML Report
              </button>
              <button
                type="button"
                onClick={() => handleDownloadReport('markdown')}
                className="px-3 py-2 text-xs font-semibold bg-purple-50 text-purple-700 rounded-lg border border-purple-200 hover:bg-purple-100 flex items-center gap-1"
              >
                <FiDownload /> Markdown
              </button>
              <button
                type="button"
                onClick={() => handleDownloadReport('json')}
                className="px-3 py-2 text-xs font-semibold bg-gray-100 text-gray-700 rounded-lg border border-gray-300 hover:bg-gray-200 flex items-center gap-1"
              >
                <FiDownload /> JSON
              </button>
            </div>
          </div>

          {/* Rule-wise cards */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {result.result.rules_checked.map((rule, idx) => (
              <div
                key={idx}
                className={`p-4 rounded-xl border ${
                  rule.eligible ? 'bg-green-50/70 border-green-200' : 'bg-red-50/70 border-red-200'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-bold uppercase tracking-wide text-gray-700">
                    {rule.rule_type}
                  </span>
                  {rule.eligible ? (
                    <FiCheckCircle className="text-green-600" />
                  ) : (
                    <FiXCircle className="text-red-600" />
                  )}
                </div>
                {rule.rule_type === 'age' && (
                  <div className="text-sm text-gray-800 space-y-1">
                    <p>Your Age: <strong>{rule.age} yrs</strong></p>
                    <p>
                      Effective Max Age: <strong>{rule.effective_max_age} yrs</strong>{' '}
                      {rule.relaxation_applied ? `(+${rule.relaxation_applied} yrs relaxed)` : ''}
                    </p>
                  </div>
                )}
                {rule.rule_type === 'qualification' && (
                  <div className="text-sm text-gray-800 space-y-1">
                    <p>Required: <strong>{rule.required_level}</strong></p>
                    {rule.candidate_level && <p>Yours: <strong>{rule.candidate_level}</strong></p>}
                  </div>
                )}
                {rule.reason && <p className="text-xs text-red-700 mt-1">{rule.reason}</p>}
              </div>
            ))}
          </div>

          {/* Recommendations & Required Documents */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {result.result.recommendations.length > 0 && (
              <div className="p-4 bg-blue-50/60 rounded-xl border border-blue-200">
                <h5 className="font-semibold text-blue-900 mb-2">Recommendations</h5>
                <ul className="list-disc list-inside text-sm text-blue-800 space-y-1">
                  {result.result.recommendations.map((rec, i) => (
                    <li key={i}>{rec}</li>
                  ))}
                </ul>
              </div>
            )}

            {result.required_documents && result.required_documents.length > 0 && (
              <div className="p-4 bg-amber-50/60 rounded-xl border border-amber-200">
                <h5 className="font-semibold text-amber-900 mb-2 flex items-center gap-2">
                  <FiFileText /> Document Checklist ({result.required_documents.length})
                </h5>
                <ul className="space-y-1.5 text-sm text-amber-900">
                  {result.required_documents.slice(0, 6).map((doc, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <span className="font-bold">•</span>
                      <span>
                        <strong>{doc.name}</strong> — {doc.description}
                      </span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default EligibilityCheckerView;
