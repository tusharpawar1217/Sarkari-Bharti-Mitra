import React, { useEffect, useState } from 'react';
import {
  FiCompass,
  FiSearch,
  FiExternalLink,
  FiCheckCircle,
  FiXCircle,
  FiGitBranch,
  FiColumns,
  FiZap,
} from 'react-icons/fi';
import { toast } from 'react-toastify';
import {
  BackupPathwaysResponse,
  EducationLevel,
  JobCatalogItem,
  JobMatchResponse,
  MatchedJobItem,
  ProfileCategory,
  ProfileFormData,
} from '../types';
import { apiService } from '../services/api';
import { loadSavedProfile, saveProfile } from '../utils/profileStorage';

const JobRadarView: React.FC = () => {
  const [profile, setProfile] = useState<ProfileFormData>(loadSavedProfile);
  const [sectorFilter, setSectorFilter] = useState('All');
  const [searchQuery, setSearchQuery] = useState('');
  const [eligibleOnly, setEligibleOnly] = useState(false);

  const [catalog, setCatalog] = useState<JobCatalogItem[]>([]);
  const [sectors, setSectors] = useState<string[]>([]);
  const [portals, setPortals] = useState<Array<{ source_id: string; name: string; base_url: string; source_type: string }>>([]);
  const [matchData, setMatchData] = useState<JobMatchResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const [compareIds, setCompareIds] = useState<string[]>([]);
  const [comparedJobs, setComparedJobs] = useState<JobCatalogItem[] | null>(null);
  const [pathways, setPathways] = useState<BackupPathwaysResponse | null>(null);
  const [pathwayLoading, setPathwayLoading] = useState(false);

  useEffect(() => {
    loadInitial();
  }, []);

  const loadInitial = async () => {
    setLoading(true);
    try {
      const [catRes, matchRes] = await Promise.all([
        apiService.getJobCatalog(),
        apiService.matchJobs(profile),
      ]);
      setCatalog(catRes.jobs);
      setSectors(catRes.sectors);
      setPortals(catRes.official_portals);
      setMatchData(matchRes);
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Failed to load Job Radar');
    } finally {
      setLoading(false);
    }
  };

  const handleRunMatch = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    setLoading(true);
    try {
      saveProfile(profile);
      const res = await apiService.matchJobs(profile);
      setMatchData(res);
      toast.success(`Matched ${res.eligible_count} of ${res.total_evaluated} active tracks`);
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Could not compute job matches');
    } finally {
      setLoading(false);
    }
  };

  const toggleCompare = (jobId: string) => {
    setCompareIds((prev) => {
      if (prev.includes(jobId)) return prev.filter((id) => id !== jobId);
      if (prev.length >= 4) {
        toast.info('You can compare up to 4 exams side-by-side');
        return prev;
      }
      return [...prev, jobId];
    });
  };

  const handleCompare = async () => {
    if (compareIds.length < 2) {
      toast.info('Select at least 2 exams to compare');
      return;
    }
    try {
      const res = await apiService.compareJobs(compareIds);
      setComparedJobs(res.jobs);
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Comparison failed');
    }
  };

  const handleLoadPathways = async (jobId: string) => {
    setPathwayLoading(true);
    try {
      const res = await apiService.getBackupPathways(jobId);
      setPathways(res);
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'No backup pathways found for this item');
    } finally {
      setPathwayLoading(false);
    }
  };

  const items: MatchedJobItem[] =
    matchData?.matches ||
    catalog.map((j) => ({
      ...j,
      eligible: true,
      match_score: 0,
      candidate_age: 0,
      effective_max_age: j.max_age,
      relaxation_years: 0,
      years_remaining: 0,
      missing_requirements: [],
      recommendations: [],
    }));

  const visibleItems = items.filter((job) => {
    if (eligibleOnly && !job.eligible) return false;
    if (sectorFilter !== 'All' && job.sector !== sectorFilter) return false;
    const q = searchQuery.trim().toLowerCase();
    if (q && !job.title.toLowerCase().includes(q) && !job.organization.toLowerCase().includes(q)) {
      return false;
    }
    return true;
  });

  const qual = profile.qualifications[0] || { level: 'bachelors', field: 'Engineering' };

  return (
    <div className="space-y-6">
      {/* Profile Quick-Match Bar (GovFitAI + SarkariGPS) */}
      <form
        onSubmit={handleRunMatch}
        className="bg-white/90 backdrop-blur-sm rounded-2xl shadow-lg border border-gray-200/70 p-6"
      >
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-4">
          <div>
            <h3 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
              <FiCompass className="text-orange-600" />
              Sarkari Job Radar &amp; AI Eligibility Match
            </h3>
            <p className="text-sm text-gray-600">
              Filter central, state PSC, railway, banking, defence, and uploaded PDF notifications by your exact profile.
            </p>
          </div>
          {matchData && (
            <div className="flex items-center gap-3">
              <span className="px-4 py-2 rounded-xl bg-green-100 text-green-800 text-sm font-bold">
                {matchData.eligible_count} / {matchData.total_evaluated} Eligible
              </span>
            </div>
          )}
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-5 gap-3">
          <div>
            <label className="block text-xs font-semibold text-gray-600 mb-1">Date of Birth</label>
            <input
              type="date"
              value={profile.date_of_birth}
              onChange={(e) => setProfile({ ...profile, date_of_birth: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-gray-600 mb-1">Category</label>
            <select
              value={profile.category}
              onChange={(e) => setProfile({ ...profile, category: e.target.value as ProfileCategory })}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
            >
              <option value="general">General (UR)</option>
              <option value="obc">OBC (NCL)</option>
              <option value="sc">SC</option>
              <option value="st">ST</option>
              <option value="ews">EWS</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-gray-600 mb-1">Qualification</label>
            <select
              value={qual.level}
              onChange={(e) =>
                setProfile({
                  ...profile,
                  qualifications: [{ ...qual, level: e.target.value as EducationLevel }],
                })
              }
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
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
            <label className="block text-xs font-semibold text-gray-600 mb-1">State Domicile</label>
            <input
              type="text"
              value={profile.domicile_state}
              onChange={(e) => setProfile({ ...profile, domicile_state: e.target.value })}
              placeholder="e.g. Maharashtra"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm"
            />
          </div>
          <div className="flex items-end">
            <button
              type="submit"
              disabled={loading}
              className="w-full px-4 py-2 bg-gradient-to-r from-orange-600 to-orange-500 text-white font-semibold rounded-lg hover:from-orange-700 hover:to-orange-600 transition-all flex items-center justify-center gap-2 text-sm"
            >
              <FiZap /> {loading ? 'Matching...' : 'Match My Profile'}
            </button>
          </div>
        </div>
      </form>

      {/* Filters & Compare Toolbar */}
      <div className="bg-white/80 backdrop-blur-sm rounded-2xl shadow border border-gray-200/70 p-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-3 flex-1">
          <div className="relative min-w-[220px] flex-1 max-w-sm">
            <FiSearch className="absolute left-3 top-2.5 text-gray-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search exam, UPSC, SSC, MPSC, RRB..."
              className="w-full pl-9 pr-3 py-2 border border-gray-300 rounded-lg text-sm"
            />
          </div>
          <select
            value={sectorFilter}
            onChange={(e) => setSectorFilter(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
          >
            <option value="All">All Sectors</option>
            {sectors.map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
          <label className="inline-flex items-center gap-2 text-sm text-gray-700 cursor-pointer">
            <input
              type="checkbox"
              checked={eligibleOnly}
              onChange={(e) => setEligibleOnly(e.target.checked)}
              className="rounded text-green-600"
            />
            Eligible Only
          </label>
        </div>

        <button
          type="button"
          onClick={handleCompare}
          disabled={compareIds.length < 2}
          className="px-4 py-2 rounded-xl bg-blue-600 text-white text-sm font-semibold hover:bg-blue-700 disabled:opacity-40 flex items-center gap-2"
        >
          <FiColumns /> Compare Selected ({compareIds.length}/4)
        </button>
      </div>

      {/* Side-by-Side Career Comparison Matrix (SarkariGPS) */}
      {comparedJobs && (
        <div className="bg-white rounded-2xl shadow-lg border border-blue-200 p-6 overflow-x-auto">
          <div className="flex justify-between items-center mb-4">
            <h4 className="text-lg font-bold text-gray-900 flex items-center gap-2">
              <FiColumns className="text-blue-600" /> Career Comparison Matrix
            </h4>
            <button
              type="button"
              onClick={() => setComparedJobs(null)}
              className="text-xs text-gray-500 hover:text-gray-800"
            >
              Close
            </button>
          </div>
          <table className="w-full text-sm text-left border-collapse">
            <thead>
              <tr className="border-b bg-gray-50">
                <th className="p-3 font-semibold text-gray-700">Parameter</th>
                {comparedJobs.map((j) => (
                  <th key={j.job_id} className="p-3 font-bold text-gray-900">{j.title}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y">
              <tr>
                <td className="p-3 font-medium text-gray-600">Pay Level</td>
                {comparedJobs.map((j) => <td key={j.job_id} className="p-3">{j.pay_level}</td>)}
              </tr>
              <tr>
                <td className="p-3 font-medium text-gray-600">Starting Gross</td>
                {comparedJobs.map((j) => <td key={j.job_id} className="p-3 font-semibold text-green-700">{j.starting_gross}</td>)}
              </tr>
              <tr>
                <td className="p-3 font-medium text-gray-600">Age Limit (UR)</td>
                {comparedJobs.map((j) => <td key={j.job_id} className="p-3">{j.min_age} - {j.max_age} yrs</td>)}
              </tr>
              <tr>
                <td className="p-3 font-medium text-gray-600">Vacancies</td>
                {comparedJobs.map((j) => <td key={j.job_id} className="p-3">{j.vacancies.toLocaleString()}</td>)}
              </tr>
              <tr>
                <td className="p-3 font-medium text-gray-600">Selection Stages</td>
                {comparedJobs.map((j) => <td key={j.job_id} className="p-3">{j.selection_stages.join(' → ')}</td>)}
              </tr>
              <tr>
                <td className="p-3 font-medium text-gray-600">Career Progression</td>
                {comparedJobs.map((j) => <td key={j.job_id} className="p-3">{j.career_growth}</td>)}
              </tr>
            </tbody>
          </table>
        </div>
      )}

      {/* Parallel Backup Pathways Modal/Panel (SarkariGPS) */}
      {(pathways || pathwayLoading) && (
        <div className="bg-gradient-to-r from-indigo-50 to-purple-50 rounded-2xl shadow-lg border border-indigo-200 p-6">
          <div className="flex justify-between items-center mb-4">
            <h4 className="text-lg font-bold text-indigo-950 flex items-center gap-2">
              <FiGitBranch className="text-indigo-600" />
              {pathwayLoading
                ? 'Analyzing Syllabus Overlap...'
                : `Parallel Backup Pathways for ${pathways?.primary.title}`}
            </h4>
            <button
              type="button"
              onClick={() => setPathways(null)}
              className="text-xs text-indigo-700 hover:underline"
            >
              Dismiss
            </button>
          </div>
          {pathways && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {pathways.backup_pathways.map((bp) => (
                <div key={bp.job_id} className="bg-white rounded-xl p-4 border border-indigo-100 shadow-sm">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-semibold px-2 py-0.5 rounded bg-indigo-100 text-indigo-800">
                      {bp.overlap_pct}% Syllabus Overlap
                    </span>
                    <span className="text-xs text-gray-500">{bp.vacancies.toLocaleString()} seats</span>
                  </div>
                  <h5 className="font-bold text-gray-900 mb-1">{bp.title}</h5>
                  <p className="text-xs text-gray-600 mb-3">{bp.overlap_reason}</p>
                  <div className="text-xs text-gray-700">
                    <strong>Pay:</strong> {bp.starting_gross} • <strong>Competition:</strong> {bp.competition}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Job Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {visibleItems.map((job) => (
          <div
            key={job.job_id}
            className={`bg-white/95 rounded-2xl shadow-md border p-5 flex flex-col justify-between transition-all hover:shadow-lg ${
              job.eligible ? 'border-green-200' : 'border-gray-200 opacity-90'
            }`}
          >
            <div>
              <div className="flex items-start justify-between gap-3 mb-2">
                <div>
                  <div className="flex flex-wrap items-center gap-2 mb-1">
                    <span className="px-2.5 py-0.5 text-xs font-semibold rounded-full bg-orange-100 text-orange-800">
                      {job.sector}
                    </span>
                    <span className="px-2.5 py-0.5 text-xs font-medium rounded-full bg-gray-100 text-gray-700">
                      {job.state}
                    </span>
                    {job.physical_required && (
                      <span className="px-2.5 py-0.5 text-xs font-medium rounded-full bg-amber-100 text-amber-800">
                        PET/PST
                      </span>
                    )}
                  </div>
                  <h4 className="text-lg font-bold text-gray-900">{job.title}</h4>
                  <p className="text-xs text-gray-500">{job.organization}</p>
                </div>

                {matchData && (
                  <div className="text-right flex-shrink-0">
                    <div
                      className={`inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-bold ${
                        job.eligible
                          ? 'bg-green-100 text-green-800'
                          : 'bg-red-100 text-red-700'
                      }`}
                    >
                      {job.eligible ? <FiCheckCircle /> : <FiXCircle />}
                      {job.match_score}% Match
                    </div>
                  </div>
                )}
              </div>

              <div className="grid grid-cols-3 gap-2 my-3 text-xs bg-gray-50 p-3 rounded-xl">
                <div>
                  <span className="text-gray-500 block">Vacancies</span>
                  <strong className="text-gray-900">{job.vacancies ? job.vacancies.toLocaleString() : 'See Notice'}</strong>
                </div>
                <div>
                  <span className="text-gray-500 block">Effective Max Age</span>
                  <strong className="text-gray-900">
                    {job.effective_max_age} yrs {job.relaxation_years > 0 ? `(+${job.relaxation_years})` : ''}
                  </strong>
                </div>
                <div>
                  <span className="text-gray-500 block">Starting Pay</span>
                  <strong className="text-green-700">{job.starting_gross}</strong>
                </div>
              </div>

              {job.missing_requirements.length > 0 && (
                <p className="text-xs text-red-600 mb-2">
                  {job.missing_requirements[0]}
                </p>
              )}

              <div className="flex flex-wrap gap-1.5 mb-3">
                {job.syllabus_tags.slice(0, 4).map((tag) => (
                  <span key={tag} className="px-2 py-0.5 bg-blue-50 text-blue-700 rounded text-[11px]">
                    {tag}
                  </span>
                ))}
              </div>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-2 pt-3 border-t text-xs">
              <div className="flex items-center gap-2">
                {!job.is_uploaded && (
                  <>
                    <label className="inline-flex items-center gap-1.5 cursor-pointer text-gray-700 font-medium">
                      <input
                        type="checkbox"
                        checked={compareIds.includes(job.job_id)}
                        onChange={() => toggleCompare(job.job_id)}
                        className="rounded text-blue-600"
                      />
                      Compare
                    </label>
                    <button
                      type="button"
                      onClick={() => handleLoadPathways(job.job_id)}
                      className="px-2.5 py-1 rounded-lg bg-indigo-50 text-indigo-700 hover:bg-indigo-100 font-semibold flex items-center gap-1"
                    >
                      <FiGitBranch /> Backup Exams
                    </button>
                  </>
                )}
              </div>

              {job.official_url && (
                <a
                  href={job.official_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="px-3 py-1 rounded-lg bg-gray-900 text-white hover:bg-gray-700 font-semibold inline-flex items-center gap-1"
                >
                  Official Portal <FiExternalLink />
                </a>
              )}
            </div>
          </div>
        ))}
      </div>

      {/* Official Gazette & Portal Registry */}
      {portals.length > 0 && (
        <div className="bg-white/80 rounded-2xl shadow border border-gray-200 p-5">
          <h4 className="text-sm font-bold text-gray-800 uppercase tracking-wide mb-3">
            Verified Official Recruitment Portals
          </h4>
          <div className="flex flex-wrap gap-2">
            {portals.map((p) => (
              <a
                key={p.source_id}
                href={p.base_url}
                target="_blank"
                rel="noopener noreferrer"
                className="px-3 py-1.5 rounded-lg bg-gray-100 hover:bg-orange-50 border border-gray-200 text-xs font-medium text-gray-800 inline-flex items-center gap-1.5"
              >
                {p.name} <FiExternalLink className="text-gray-400" />
              </a>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default JobRadarView;
