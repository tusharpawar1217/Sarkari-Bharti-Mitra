import React, { useEffect, useState } from 'react';
import {
  FiCheckCircle,
  FiFileText,
  FiLock,
  FiRefreshCw,
  FiSave,
  FiShield,
  FiTrash2,
  FiUpload,
  FiXCircle,
  FiZap,
} from 'react-icons/fi';
import { toast } from 'react-toastify';
import {
  AuthUserWithProfile,
  EducationLevel,
  JobNotificationItem,
  PrivateJobValidationResponse,
  PrivateUserDocument,
  PrivateUserProfile,
  ProfileCategory,
  ProfileGender,
} from '../types';
import { apiService } from '../services/api';
import { saveProfile } from '../utils/profileStorage';

interface MyVaultViewProps {
  user: AuthUserWithProfile | null;
  documentId?: string | null;
  onOpenAuth: () => void;
  onUserUpdated: (user: AuthUserWithProfile) => void;
}

const DOC_TYPES = [
  { value: 'aadhar', label: 'Aadhaar Card (ID + DOB + State)' },
  { value: 'pan', label: 'PAN Card (ID + DOB)' },
  { value: 'degree', label: 'Degree / Marksheet (10th / 12th / Grad)' },
  { value: 'certificate', label: 'Educational Certificate' },
  { value: 'caste_certificate', label: 'Caste Certificate (SC/ST/OBC)' },
  { value: 'income_certificate', label: 'EWS / Income / NCL Certificate' },
  { value: 'domicile_certificate', label: 'Domicile Certificate' },
  { value: 'disability_certificate', label: 'PwBD Disability Certificate' },
  { value: 'experience_certificate', label: 'Experience Certificate' },
  { value: 'photo', label: 'Passport Photograph' },
];

const EMPTY_PROFILE: PrivateUserProfile = {
  date_of_birth: '',
  gender: 'male',
  category: 'general',
  highest_qualification: 'bachelors',
  degree_name: '',
  specialization: '',
  percentage: undefined,
  passing_year: undefined,
  university: '',
  total_experience_years: 0,
  is_pwd: false,
  disability_type: '',
  disability_percentage: undefined,
  is_ex_serviceman: false,
  state: '',
  city: '',
  aadhar_number: '',
  pan_number: '',
};

const MyVaultView: React.FC<MyVaultViewProps> = ({
  user,
  documentId,
  onOpenAuth,
  onUserUpdated,
}) => {
  const [profile, setProfile] = useState<PrivateUserProfile>(EMPTY_PROFILE);
  const [documents, setDocuments] = useState<PrivateUserDocument[]>([]);
  const [notifications, setNotifications] = useState<JobNotificationItem[]>([]);

  const [docType, setDocType] = useState('aadhar');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [savingProfile, setSavingProfile] = useState(false);
  const [extractingId, setExtractingId] = useState<number | null>(null);

  const [selectedNotifId, setSelectedNotifId] = useState('');
  const [validating, setValidating] = useState(false);
  const [validationResult, setValidationResult] =
    useState<PrivateJobValidationResponse | null>(null);

  useEffect(() => {
    if (!user) return;
    setProfile({ ...EMPTY_PROFILE, ...(user.profile || {}) });
    loadVaultData();
  }, [user]);

  const loadVaultData = async () => {
    try {
      const [docs, feed] = await Promise.all([
        apiService.getPrivateDocuments(),
        apiService.getJobNotifications({ board_type: 'all' }),
      ]);
      setDocuments(docs);
      setNotifications(feed.notifications);
      if (feed.notifications.length > 0 && !selectedNotifId) {
        setSelectedNotifId(feed.notifications[0].notification_id);
      }
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Could not load private vault');
    }
  };

  const syncLocalCache = (u: AuthUserWithProfile, p: PrivateUserProfile) => {
    if (p.date_of_birth) {
      saveProfile({
        name: u.full_name,
        date_of_birth: p.date_of_birth,
        gender: (p.gender as ProfileGender) || 'male',
        category: (p.category as ProfileCategory) || 'general',
        is_pwd: Boolean(p.is_pwd),
        disability_type: p.is_pwd ? p.disability_type || 'locomotor' : 'none',
        disability_percentage: p.is_pwd ? p.disability_percentage ?? 40 : undefined,
        is_ex_serviceman: Boolean(p.is_ex_serviceman),
        domicile_state: p.state || '',
        qualifications: [
          {
            level: (p.highest_qualification as EducationLevel) || 'bachelors',
            field: p.specialization || p.degree_name || 'General',
            percentage: p.percentage ?? undefined,
          },
        ],
        work_experience_years: Number(p.total_experience_years || 0),
      });
    }
  };

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user) return;
    setSavingProfile(true);
    try {
      const saved = await apiService.saveMyProfile(profile);
      const updatedUser = { ...user, profile: saved };
      onUserUpdated(updatedUser);
      syncLocalCache(updatedUser, saved);
      toast.success('Private profile saved!');
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      toast.error(Array.isArray(detail) ? detail[0]?.msg : detail || 'Failed to save profile');
    } finally {
      setSavingProfile(false);
    }
  };

  const handleUploadDoc = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile || !user) return;
    setUploading(true);
    try {
      const doc = await apiService.uploadPrivateDocument(docType, selectedFile);
      setSelectedFile(null);
      const refreshed = await apiService.getMyProfile();
      onUserUpdated(refreshed);
      setProfile({ ...EMPTY_PROFILE, ...(refreshed.profile || {}) });
      if (refreshed.profile) syncLocalCache(refreshed, refreshed.profile);
      await loadVaultData();

      const fieldCount = Object.keys(doc.extracted_data?.extracted_fields || {}).length;
      toast.success(
        fieldCount > 0
          ? `Uploaded & auto-fetched ${fieldCount} details into your private profile!`
          : 'Document uploaded privately to your vault!'
      );
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Document upload failed');
    } finally {
      setUploading(false);
    }
  };

  const handleReExtract = async (docId: number) => {
    setExtractingId(docId);
    try {
      const res = await apiService.extractPrivateDocument(docId);
      const refreshed = await apiService.getMyProfile();
      onUserUpdated(refreshed);
      setProfile({ ...EMPTY_PROFILE, ...(refreshed.profile || {}) });
      await loadVaultData();
      const count = Object.keys(res.extracted_data?.extracted_fields || {}).length;
      toast.success(`Fetched ${count} fields from document!`);
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Extraction failed');
    } finally {
      setExtractingId(null);
    }
  };

  const handleDeleteDoc = async (docId: number) => {
    try {
      await apiService.deletePrivateDocument(docId);
      setDocuments((prev) => prev.filter((d) => d.id !== docId));
      toast.info('Document removed from private vault');
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Could not delete document');
    }
  };

  const handleValidateJob = async (useUploadedPdf: boolean = false) => {
    setValidating(true);
    try {
      const res = await apiService.validateJobWithPrivateVault(
        useUploadedPdf && documentId
          ? { document_id: documentId }
          : { notification_id: selectedNotifId }
      );
      setValidationResult(res);
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Validation failed');
    } finally {
      setValidating(false);
    }
  };

  if (!user) {
    return (
      <div className="bg-white/95 rounded-2xl shadow-lg border border-orange-200 p-10 text-center max-w-2xl mx-auto space-y-4">
        <div className="w-16 h-16 mx-auto rounded-2xl bg-gradient-to-r from-orange-600 to-green-600 text-white flex items-center justify-center text-3xl">
          <FiLock />
        </div>
        <h3 className="text-2xl font-bold text-gray-900">
          Private Candidate Profile &amp; Document Vault
        </h3>
        <p className="text-sm text-gray-600">
          Sign in to privately store your personal details and certificates (Aadhaar, PAN, Degree,
          Caste/EWS, Domicile). BharatGov AI automatically extracts your details from uploaded
          documents and validates job eligibility &amp; document readiness privately for your account.
        </p>
        <button
          type="button"
          onClick={onOpenAuth}
          className="px-6 py-3 rounded-xl bg-gradient-to-r from-orange-600 to-green-600 text-white font-semibold shadow hover:opacity-95"
        >
          Sign In / Create Private Account
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Private Banner */}
      <div className="bg-gradient-to-r from-orange-50 via-white to-green-50 rounded-2xl border border-orange-200 p-5 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="p-3 rounded-xl bg-green-600 text-white text-xl">
            <FiShield />
          </div>
          <div>
            <h3 className="text-xl font-bold text-gray-900">
              {user.full_name}&apos;s Private Vault
            </h3>
            <p className="text-xs text-gray-600">
              Private account ({user.email}) • Documents &amp; extracted details are accessible only when logged in.
            </p>
          </div>
        </div>
        <span className="px-3 py-1.5 rounded-full bg-green-100 text-green-800 text-xs font-bold inline-flex items-center gap-1.5 self-start">
          <FiLock /> Private Session Active
        </span>
      </div>

      {/* Upload Personal Document to Auto-Fetch Details */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white/95 rounded-2xl shadow-md border border-gray-200 p-6 space-y-4">
          <h4 className="text-lg font-bold text-gray-900 flex items-center gap-2">
            <FiUpload className="text-orange-600" />
            Upload Personal Document (Auto-Fetch Details)
          </h4>
          <p className="text-xs text-gray-600">
            Upload Aadhaar, PAN, Marksheets, Caste, EWS/Income, or Domicile certificates. OCR
            automatically fetches DOB, category, qualification, %, ID numbers, and state into your
            private profile.
          </p>

          <form onSubmit={handleUploadDoc} className="space-y-3">
            <div>
              <label className="block text-xs font-semibold text-gray-700 mb-1">
                Document Type
              </label>
              <select
                value={docType}
                onChange={(e) => setDocType(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
              >
                {DOC_TYPES.map((dt) => (
                  <option key={dt.value} value={dt.value}>
                    {dt.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-700 mb-1">
                Select File (PDF, JPG, PNG — max 10 MB)
              </label>
              <input
                type="file"
                accept=".pdf,.jpg,.jpeg,.png"
                onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
                className="w-full text-xs text-gray-600 file:mr-3 file:py-2 file:px-4 file:rounded-lg file:border-0 file:bg-orange-50 file:text-orange-700 file:font-semibold"
                required
              />
            </div>

            <button
              type="submit"
              disabled={uploading || !selectedFile}
              className="w-full py-2.5 rounded-xl bg-orange-600 text-white font-semibold text-sm hover:bg-orange-700 disabled:opacity-50 inline-flex items-center justify-center gap-2"
            >
              <FiZap /> {uploading ? 'Uploading & Fetching Details...' : 'Upload & Fetch Details'}
            </button>
          </form>

          {/* Uploaded Documents List */}
          <div className="pt-3 border-t space-y-2.5">
            <h5 className="text-xs font-bold text-gray-700 uppercase">
              Your Private Vault Documents ({documents.length})
            </h5>
            {documents.length === 0 ? (
              <p className="text-xs text-gray-500">No documents uploaded yet.</p>
            ) : (
              <div className="space-y-2 max-h-72 overflow-y-auto pr-1">
                {documents.map((doc) => {
                  const fields = doc.extracted_data?.extracted_fields || {};
                  const fieldEntries = Object.entries(fields);
                  return (
                    <div
                      key={doc.id}
                      className="p-3 rounded-xl border border-gray-200 bg-gray-50 space-y-2"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <div className="min-w-0">
                          <p className="text-sm font-semibold text-gray-900 truncate flex items-center gap-1.5">
                            <FiFileText className="text-orange-600 flex-shrink-0" />
                            {doc.document_name}
                          </p>
                          <p className="text-[11px] text-gray-500">
                            {doc.document_type.replace('_', ' ')} • {(doc.file_size_bytes / 1024).toFixed(1)} KB
                          </p>
                        </div>
                        <div className="flex items-center gap-1.5 flex-shrink-0">
                          <span
                            className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                              doc.is_verified
                                ? 'bg-green-100 text-green-800'
                                : 'bg-gray-200 text-gray-700'
                            }`}
                          >
                            {doc.is_verified ? 'Details Fetched' : 'Stored'}
                          </span>
                          {doc.document_type !== 'photo' && (
                            <button
                              type="button"
                              onClick={() => handleReExtract(doc.id)}
                              disabled={extractingId === doc.id}
                              className="p-1.5 rounded-lg bg-blue-50 text-blue-700 hover:bg-blue-100 text-xs"
                              title="Re-fetch details into profile"
                            >
                              <FiRefreshCw className={extractingId === doc.id ? 'animate-spin' : ''} />
                            </button>
                          )}
                          <button
                            type="button"
                            onClick={() => handleDeleteDoc(doc.id)}
                            className="p-1.5 rounded-lg bg-red-50 text-red-600 hover:bg-red-100 text-xs"
                            title="Delete document"
                          >
                            <FiTrash2 />
                          </button>
                        </div>
                      </div>

                      {fieldEntries.length > 0 && (
                        <div className="flex flex-wrap gap-1.5">
                          {fieldEntries.map(([k, v]) => (
                            <span
                              key={k}
                              className="px-2 py-0.5 rounded bg-white border text-[11px] text-gray-700"
                            >
                              <strong>{k}:</strong> {String(v)}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>

        {/* Private Personal Details Form */}
        <form
          onSubmit={handleSaveProfile}
          className="bg-white/95 rounded-2xl shadow-md border border-gray-200 p-6 space-y-4"
        >
          <h4 className="text-lg font-bold text-gray-900">
            Private Candidate Details (Auto-Filled &amp; Editable)
          </h4>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
            <div>
              <label className="block text-xs font-semibold text-gray-600 mb-1">
                Date of Birth (YYYY-MM-DD)
              </label>
              <input
                type="date"
                value={profile.date_of_birth || ''}
                onChange={(e) => setProfile({ ...profile, date_of_birth: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-600 mb-1">Gender</label>
              <select
                value={profile.gender || 'male'}
                onChange={(e) => setProfile({ ...profile, gender: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg"
              >
                <option value="male">Male</option>
                <option value="female">Female</option>
                <option value="other">Other</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-600 mb-1">Category</label>
              <select
                value={profile.category || 'general'}
                onChange={(e) => setProfile({ ...profile, category: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg"
              >
                <option value="general">General (UR)</option>
                <option value="obc">OBC (NCL)</option>
                <option value="sc">SC</option>
                <option value="st">ST</option>
                <option value="ews">EWS</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-600 mb-1">
                Highest Qualification
              </label>
              <select
                value={profile.highest_qualification || 'bachelors'}
                onChange={(e) =>
                  setProfile({ ...profile, highest_qualification: e.target.value })
                }
                className="w-full px-3 py-2 border border-gray-300 rounded-lg"
              >
                <option value="high_school">10th Pass</option>
                <option value="intermediate">12th Pass</option>
                <option value="diploma">Diploma</option>
                <option value="bachelors">Bachelor&apos;s</option>
                <option value="masters">Master&apos;s</option>
                <option value="doctorate">PhD</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-600 mb-1">Degree Name</label>
              <input
                type="text"
                value={profile.degree_name || ''}
                onChange={(e) => setProfile({ ...profile, degree_name: e.target.value })}
                placeholder="e.g. B.E. / B.Sc."
                className="w-full px-3 py-2 border border-gray-300 rounded-lg"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-600 mb-1">Percentage</label>
              <input
                type="number"
                step="0.1"
                min={0}
                max={100}
                value={profile.percentage ?? ''}
                onChange={(e) =>
                  setProfile({
                    ...profile,
                    percentage: e.target.value ? Number(e.target.value) : undefined,
                  })
                }
                placeholder="75.5"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-600 mb-1">
                Domicile State
              </label>
              <input
                type="text"
                value={profile.state || ''}
                onChange={(e) => setProfile({ ...profile, state: e.target.value })}
                placeholder="e.g. Maharashtra"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-600 mb-1">
                Experience (Years)
              </label>
              <input
                type="number"
                step="0.5"
                min={0}
                value={profile.total_experience_years ?? 0}
                onChange={(e) =>
                  setProfile({
                    ...profile,
                    total_experience_years: Number(e.target.value || 0),
                  })
                }
                className="w-full px-3 py-2 border border-gray-300 rounded-lg"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-600 mb-1">
                Aadhaar Number (12 digits)
              </label>
              <input
                type="text"
                maxLength={12}
                value={profile.aadhar_number || ''}
                onChange={(e) => setProfile({ ...profile, aadhar_number: e.target.value })}
                placeholder="123456789012"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-600 mb-1">
                PAN Number
              </label>
              <input
                type="text"
                maxLength={10}
                value={profile.pan_number || ''}
                onChange={(e) =>
                  setProfile({ ...profile, pan_number: e.target.value.toUpperCase() })
                }
                placeholder="ABCDE1234F"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg"
              />
            </div>
          </div>

          <div className="flex flex-wrap gap-4 text-xs text-gray-700 pt-1">
            <label className="inline-flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={Boolean(profile.is_pwd)}
                onChange={(e) =>
                  setProfile({
                    ...profile,
                    is_pwd: e.target.checked,
                    disability_percentage: e.target.checked ? profile.disability_percentage ?? 40 : undefined,
                  })
                }
              />
              PwBD Candidate
            </label>
            <label className="inline-flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={Boolean(profile.is_ex_serviceman)}
                onChange={(e) =>
                  setProfile({ ...profile, is_ex_serviceman: e.target.checked })
                }
              />
              Ex-Serviceman
            </label>
          </div>

          <button
            type="submit"
            disabled={savingProfile}
            className="w-full py-2.5 rounded-xl bg-green-600 text-white font-semibold text-sm hover:bg-green-700 inline-flex items-center justify-center gap-2"
          >
            <FiSave /> {savingProfile ? 'Saving...' : 'Save Private Details'}
          </button>
        </form>
      </div>

      {/* Private Job Validator */}
      <div className="bg-white/95 rounded-2xl shadow-md border border-gray-200 p-6 space-y-5">
        <div>
          <h4 className="text-lg font-bold text-gray-900 flex items-center gap-2">
            <FiCheckCircle className="text-green-600" />
            Private Job &amp; Document Readiness Validator
          </h4>
          <p className="text-xs text-gray-600">
            Validates both your private eligibility rules and whether all required certificates are
            already present in your vault.
          </p>
        </div>

        <div className="flex flex-col md:flex-row gap-3">
          <select
            value={selectedNotifId}
            onChange={(e) => setSelectedNotifId(e.target.value)}
            className="flex-1 px-3 py-2.5 border border-gray-300 rounded-xl text-sm"
          >
            {notifications.map((n) => (
              <option key={n.notification_id} value={n.notification_id}>
                {n.title} ({n.organization})
              </option>
            ))}
          </select>

          <button
            type="button"
            onClick={() => handleValidateJob(false)}
            disabled={validating || !selectedNotifId}
            className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-orange-600 to-green-600 text-white font-semibold text-sm hover:opacity-95 disabled:opacity-50"
          >
            {validating ? 'Validating...' : 'Validate Selected Job'}
          </button>

          {documentId && (
            <button
              type="button"
              onClick={() => handleValidateJob(true)}
              disabled={validating}
              className="px-4 py-2.5 rounded-xl bg-blue-600 text-white font-semibold text-sm hover:bg-blue-700"
            >
              Validate Uploaded PDF
            </button>
          )}
        </div>

        {validationResult && (
          <div className="p-5 rounded-2xl border bg-gray-50 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b pb-3">
              <div>
                <h5 className="font-bold text-gray-900">{validationResult.job_title}</h5>
                <p className="text-xs text-gray-500">
                  Validated privately for {validationResult.private_user}
                </p>
              </div>
              <div className="flex flex-wrap gap-2">
                <span
                  className={`px-3 py-1 rounded-full text-xs font-bold inline-flex items-center gap-1 ${
                    validationResult.eligible
                      ? 'bg-green-100 text-green-800'
                      : 'bg-red-100 text-red-800'
                  }`}
                >
                  {validationResult.eligible ? <FiCheckCircle /> : <FiXCircle />}
                  {validationResult.eligible ? 'ELIGIBLE' : 'NOT ELIGIBLE'}
                </span>
                <span className="px-3 py-1 rounded-full text-xs font-bold bg-blue-100 text-blue-800">
                  Vault Document Readiness: {validationResult.doc_readiness_pct}%
                </span>
              </div>
            </div>

            {validationResult.missing_requirements.length > 0 && (
              <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs text-red-800">
                <strong>Eligibility Gaps:</strong>{' '}
                {validationResult.missing_requirements.join(' • ')}
              </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="p-4 rounded-xl bg-white border border-green-200">
                <h6 className="text-xs font-bold text-green-800 uppercase mb-2">
                  Ready in Your Private Vault ({validationResult.documents_present.length})
                </h6>
                {validationResult.documents_present.length === 0 ? (
                  <p className="text-xs text-gray-500">No matching documents uploaded yet.</p>
                ) : (
                  <ul className="space-y-1.5 text-xs">
                    {validationResult.documents_present.map((d, i) => (
                      <li key={i} className="flex items-center justify-between gap-2 text-gray-800">
                        <span className="flex items-center gap-1.5">
                          <FiCheckCircle className="text-green-600" />
                          <strong>{d.required_name}</strong>
                        </span>
                        <span className="text-gray-500 truncate max-w-[140px]">
                          {d.uploaded_file}
                        </span>
                      </li>
                    ))}
                  </ul>
                )}
              </div>

              <div className="p-4 rounded-xl bg-white border border-amber-200">
                <h6 className="text-xs font-bold text-amber-800 uppercase mb-2">
                  Missing from Vault ({validationResult.documents_missing.length})
                </h6>
                {validationResult.documents_missing.length === 0 ? (
                  <p className="text-xs text-green-700 font-semibold">
                    All required documents are in your vault!
                  </p>
                ) : (
                  <ul className="space-y-1.5 text-xs">
                    {validationResult.documents_missing.map((d, i) => (
                      <li key={i} className="text-gray-700">
                        <span className="font-semibold text-amber-900">• {d.required_name}</span>
                        {d.mandatory && (
                          <span className="ml-1 text-[10px] text-red-600 font-bold">(Required)</span>
                        )}
                        <span className="block text-[11px] text-gray-500 ml-3">
                          Upload as: {d.suggested_types.join(', ') || 'certificate'}
                        </span>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default MyVaultView;
