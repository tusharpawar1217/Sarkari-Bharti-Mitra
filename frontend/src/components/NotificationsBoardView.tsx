import React, { useEffect, useState } from 'react';
import {
  FiBell,
  FiBookmark,
  FiCalendar,
  FiCheckCircle,
  FiClock,
  FiDownload,
  FiExternalLink,
  FiFilter,
  FiSearch,
  FiX,
  FiXCircle,
} from 'react-icons/fi';
import { toast } from 'react-toastify';
import {
  DocumentEligibilityResponse,
  JobNotificationItem,
  NotificationBoardType,
  NotificationsFeedResponse,
  PrivateJobValidationResponse,
} from '../types';
import { ACCESS_TOKEN_KEY, apiService } from '../services/api';
import { loadSavedProfile } from '../utils/profileStorage';

const BOOKMARKS_KEY = 'bharatgov_saved_notifications_v1';

const BOARD_TABS: Array<{ id: NotificationBoardType; label: string }> = [
  { id: 'all', label: 'All Updates' },
  { id: 'latest_jobs', label: 'Latest Jobs' },
  { id: 'admit_card', label: 'Admit Cards' },
  { id: 'result', label: 'Results' },
  { id: 'answer_key', label: 'Answer Keys' },
  { id: 'upcoming', label: 'Upcoming' },
];

const BOARD_BADGE: Record<Exclude<NotificationBoardType, 'all'>, { label: string; cls: string }> = {
  latest_jobs: { label: 'Active Job', cls: 'bg-green-100 text-green-800' },
  admit_card: { label: 'Admit Card', cls: 'bg-blue-100 text-blue-800' },
  result: { label: 'Result Out', cls: 'bg-purple-100 text-purple-800' },
  answer_key: { label: 'Answer Key', cls: 'bg-amber-100 text-amber-800' },
  upcoming: { label: 'Upcoming', cls: 'bg-gray-100 text-gray-800' },
};

function loadBookmarks(): string[] {
  try {
    const raw = localStorage.getItem(BOOKMARKS_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

const NotificationsBoardView: React.FC = () => {
  const [boardType, setBoardType] = useState<NotificationBoardType>('all');
  const [qualification, setQualification] = useState('all');
  const [stateFilter, setStateFilter] = useState('All');
  const [sectorFilter, setSectorFilter] = useState('All');
  const [sortBy, setSortBy] = useState('closing_soon');
  const [searchQuery, setSearchQuery] = useState('');
  const [savedOnly, setSavedOnly] = useState(false);

  const [bookmarks, setBookmarks] = useState<string[]>(loadBookmarks);
  const [feed, setFeed] = useState<NotificationsFeedResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const [selected, setSelected] = useState<JobNotificationItem | null>(null);
  const [eligChecking, setEligChecking] = useState(false);
  const [eligResult, setEligResult] = useState<DocumentEligibilityResponse | null>(null);
  const [vaultValidation, setVaultValidation] =
    useState<PrivateJobValidationResponse | null>(null);

  const fetchNotifications = async () => {
    setLoading(true);
    try {
      const data = await apiService.getJobNotifications({
        board_type: boardType,
        qualification,
        state: stateFilter,
        sector: sectorFilter,
        search: searchQuery || undefined,
        sort_by: sortBy,
      });
      setFeed(data);
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Failed to load government job notifications');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchNotifications();
  }, [boardType, qualification, stateFilter, sectorFilter, sortBy]);

  const toggleBookmark = (id: string) => {
    setBookmarks((prev) => {
      const next = prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id];
      try {
        localStorage.setItem(BOOKMARKS_KEY, JSON.stringify(next));
      } catch {
        // Ignore storage errors
      }
      return next;
    });
  };

  const openDossier = (item: JobNotificationItem) => {
    setSelected(item);
    setEligResult(null);
    setVaultValidation(null);
  };

  const handleCheckInDossier = async () => {
    if (!selected) return;
    setEligChecking(true);
    try {
      const hasLogin = Boolean(localStorage.getItem(ACCESS_TOKEN_KEY));
      if (hasLogin) {
        const res = await apiService.validateJobWithPrivateVault({
          notification_id: selected.notification_id,
        });
        setVaultValidation(res);
        setEligResult(null);
      } else {
        const profile = loadSavedProfile();
        const res = await apiService.checkStandaloneEligibility(profile, {
          job_title: selected.title,
          age_rule: { min_age: selected.min_age, max_age: selected.max_age },
          qualification_rule: {
            required_level: selected.qualification_level,
            required_fields: [],
            allow_higher: true,
          },
        });
        setEligResult(res);
        setVaultValidation(null);
      }
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Could not verify eligibility');
    } finally {
      setEligChecking(false);
    }
  };

  const notifications = (feed?.notifications || []).filter((item) =>
    savedOnly ? bookmarks.includes(item.notification_id) : true
  );

  return (
    <div className="space-y-6">
      {/* Header & Board Category Tabs */}
      <div className="bg-white/90 backdrop-blur-sm rounded-2xl shadow-lg border border-gray-200/70 p-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-5">
          <div>
            <h3 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
              <FiBell className="text-orange-600" />
              Government Job Notifications Board
            </h3>
            <p className="text-sm text-gray-600">
              Live central &amp; state recruitment bulletins, admit cards, results, answer keys, and deadline alerts.
            </p>
          </div>
          <button
            type="button"
            onClick={() => setSavedOnly((v) => !v)}
            className={`px-4 py-2 rounded-xl text-sm font-semibold border inline-flex items-center gap-2 transition-colors ${
              savedOnly
                ? 'bg-amber-500 text-white border-amber-500'
                : 'bg-amber-50 text-amber-800 border-amber-200 hover:bg-amber-100'
            }`}
          >
            <FiBookmark /> Saved ({bookmarks.length})
          </button>
        </div>

        {/* Board Category Pills */}
        <div className="flex flex-wrap gap-2 mb-5">
          {BOARD_TABS.map((tab) => {
            const count = feed?.counts?.[tab.id] ?? 0;
            const active = boardType === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => setBoardType(tab.id)}
                className={`px-4 py-2 rounded-xl text-xs font-bold inline-flex items-center gap-2 transition-all ${
                  active
                    ? 'bg-gradient-to-r from-orange-600 to-green-600 text-white shadow'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                <span>{tab.label}</span>
                <span
                  className={`px-1.5 py-0.5 rounded-md text-[11px] ${
                    active ? 'bg-white/25 text-white' : 'bg-white text-gray-600'
                  }`}
                >
                  {count}
                </span>
              </button>
            );
          })}
        </div>

        {/* Multi-facet Filter Bar */}
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-6 gap-3">
          <div className="md:col-span-2 relative">
            <FiSearch className="absolute left-3 top-2.5 text-gray-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && fetchNotifications()}
              placeholder="Search SSC, UPSC, RRB, MPSC, Police..."
              className="w-full pl-9 pr-3 py-2 border border-gray-300 rounded-lg text-sm"
            />
          </div>

          <select
            value={qualification}
            onChange={(e) => setQualification(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
          >
            <option value="all">All Qualifications</option>
            <option value="high_school">10th Pass</option>
            <option value="intermediate">12th Pass</option>
            <option value="diploma">Diploma / ITI</option>
            <option value="bachelors">Graduate</option>
          </select>

          <select
            value={sectorFilter}
            onChange={(e) => setSectorFilter(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
          >
            <option value="All">All Sectors</option>
            {(feed?.sectors || []).map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>

          <select
            value={stateFilter}
            onChange={(e) => setStateFilter(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-lg text-sm"
          >
            <option value="All">All States / Central</option>
            {(feed?.states || []).map((st) => (
              <option key={st} value={st}>{st}</option>
            ))}
          </select>

          <div className="flex gap-2">
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="flex-1 px-2.5 py-2 border border-gray-300 rounded-lg text-sm"
            >
              <option value="closing_soon">Closing Soonest</option>
              <option value="vacancies">Most Vacancies</option>
              <option value="newest">Newest First</option>
            </select>
            <button
              type="button"
              onClick={fetchNotifications}
              className="px-3 py-2 rounded-lg bg-gray-900 text-white text-sm hover:bg-gray-700"
              title="Apply search filter"
            >
              <FiFilter />
            </button>
          </div>
        </div>
      </div>

      {/* Notification Cards List */}
      {loading ? (
        <div className="bg-white rounded-2xl p-8 text-center text-gray-600">
          Loading notifications...
        </div>
      ) : notifications.length === 0 ? (
        <div className="bg-white rounded-2xl p-10 text-center text-gray-500">
          No notifications match your current filters.
        </div>
      ) : (
        <div className="space-y-4">
          {notifications.map((item) => {
            const badge = BOARD_BADGE[item.board_type];
            const isSaved = bookmarks.includes(item.notification_id);
            const isExpired = item.is_expired || (typeof item.days_left === 'number' && item.days_left < 0);
            const closingSoon =
              typeof item.days_left === 'number' && item.days_left >= 0 && item.days_left <= 7;

            return (
              <div
                key={item.notification_id}
                className={`rounded-2xl shadow-sm border p-5 hover:shadow-md transition-all ${
                  isExpired
                    ? 'bg-gray-50/90 border-gray-300 opacity-75'
                    : 'bg-white/95 border-gray-200'
                }`}
              >
                <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
                  <div className="space-y-2 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      {isExpired ? (
                        <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-red-100 text-red-800 border border-red-300">
                          ⏰ EXPIRED - Deadline Passed
                        </span>
                      ) : (
                        <span className={`px-2.5 py-0.5 rounded-full text-xs font-bold ${badge.cls}`}>
                          {badge.label}
                        </span>
                      )}
                      {item.is_new && !isExpired && (
                        <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-red-100 text-red-700">
                          NEW
                        </span>
                      )}
                      {closingSoon && !isExpired && (
                        <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-orange-100 text-orange-800 inline-flex items-center gap-1">
                          <FiClock /> Closes in {item.days_left}d
                        </span>
                      )}
                      <span className="px-2.5 py-0.5 rounded-full text-xs bg-gray-100 text-gray-700">
                        {item.sector} • {item.state}
                      </span>
                    </div>

                    <h4
                      onClick={() => openDossier(item)}
                      className={`text-lg font-bold cursor-pointer ${
                        isExpired
                          ? 'text-gray-600 line-through hover:text-gray-800'
                          : 'text-gray-900 hover:text-orange-600'
                      }`}
                    >
                      {item.title}
                    </h4>

                    <div className="flex flex-wrap gap-x-6 gap-y-1 text-xs text-gray-600">
                      <span><strong>Org:</strong> {item.organization}</span>
                      <span><strong>Qualification:</strong> {item.qualification_label}</span>
                      <span>
                        <strong>Vacancies:</strong>{' '}
                        {item.vacancies ? item.vacancies.toLocaleString() : 'See Notice'}
                      </span>
                      <span><strong>Age (UR):</strong> {item.min_age}-{item.max_age} yrs</span>
                      <span className={isExpired ? 'text-red-600 font-bold' : ''}>
                        <strong>Last Date:</strong> {item.last_date} {isExpired && '(Passed)'}
                      </span>
                    </div>
                  </div>

                  <div className="flex flex-wrap items-center gap-2 flex-shrink-0">
                    <button
                      type="button"
                      onClick={() => toggleBookmark(item.notification_id)}
                      className={`p-2.5 rounded-xl border text-sm transition-colors ${
                        isSaved
                          ? 'bg-amber-100 text-amber-700 border-amber-300'
                          : 'bg-gray-50 text-gray-600 border-gray-200 hover:bg-gray-100'
                      }`}
                      title={isSaved ? 'Remove bookmark' : 'Save notification'}
                    >
                      <FiBookmark />
                    </button>

                    <button
                      type="button"
                      onClick={() => openDossier(item)}
                      className={`px-4 py-2 rounded-xl text-xs font-bold ${
                        isExpired
                          ? 'bg-gray-200 text-gray-600 border border-gray-300 hover:bg-gray-300'
                          : 'bg-orange-50 text-orange-700 border border-orange-200 hover:bg-orange-100'
                      }`}
                    >
                      View Dossier {!isExpired && '& Eligibility'}
                    </button>

                    <a
                      href={apiService.getNotificationCalendarUrl(item.notification_id)}
                      className="px-3 py-2 rounded-xl bg-blue-50 text-blue-700 border border-blue-200 hover:bg-blue-100 text-xs font-semibold inline-flex items-center gap-1"
                      title="Download .ics deadline reminder"
                    >
                      <FiCalendar /> .ics
                    </a>

                    {item.official_url && (
                      <a
                        href={item.official_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className={`px-3.5 py-2 rounded-xl text-xs font-semibold inline-flex items-center gap-1 ${
                          isExpired
                            ? 'bg-gray-600 text-white hover:bg-gray-700'
                            : 'bg-gray-900 text-white hover:bg-gray-700'
                        }`}
                      >
                        {isExpired ? 'View Notice' : 'Apply / Notice'} <FiExternalLink />
                      </a>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Executive Dossier Modal */}
      {selected && (
        <div className="fixed inset-0 z-50 bg-black/50 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl shadow-2xl max-w-3xl w-full max-h-[90vh] overflow-y-auto p-6 space-y-5">
            <div className="flex items-start justify-between gap-4 border-b pb-4">
              <div>
                <p className="text-xs font-semibold text-orange-600 uppercase">
                  {selected.organization} • {selected.advt_no}
                </p>
                <h3 className="text-xl font-bold text-gray-900 mt-1">{selected.title}</h3>
              </div>
              <button
                type="button"
                onClick={() => setSelected(null)}
                className="p-2 rounded-lg text-gray-500 hover:bg-gray-100"
              >
                <FiX className="text-xl" />
              </button>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
              <div className="p-3 bg-gray-50 rounded-xl">
                <span className="text-gray-500 block">Vacancies</span>
                <strong className="text-base text-gray-900">
                  {selected.vacancies ? selected.vacancies.toLocaleString() : 'See Notice'}
                </strong>
              </div>
              <div className="p-3 bg-gray-50 rounded-xl">
                <span className="text-gray-500 block">Age Limit (UR)</span>
                <strong className="text-base text-gray-900">
                  {selected.min_age} - {selected.max_age} yrs
                </strong>
              </div>
              <div className="p-3 bg-gray-50 rounded-xl">
                <span className="text-gray-500 block">Application Fee</span>
                <strong className="text-sm text-gray-900">
                  {selected.fee?.general_obc_ews !== undefined
                    ? `UR/OBC: ₹${selected.fee.general_obc_ews} • SC/ST: ₹${selected.fee.sc_st_female ?? 0}`
                    : 'See Notice'}
                </strong>
              </div>
              <div className="p-3 bg-gray-50 rounded-xl">
                <span className="text-gray-500 block">Pay Scale</span>
                <strong className="text-sm text-green-700">{selected.pay_scale}</strong>
              </div>
            </div>

            {/* Category Vacancy Breakdown */}
            {Object.keys(selected.vacancy_breakdown || {}).length > 0 && (
              <div>
                <h5 className="text-xs font-bold text-gray-700 uppercase mb-2">
                  Category-Wise Vacancy Breakdown
                </h5>
                <div className="flex flex-wrap gap-2">
                  {Object.entries(selected.vacancy_breakdown).map(([cat, count]) => (
                    <span
                      key={cat}
                      className="px-3 py-1.5 rounded-lg bg-orange-50 border border-orange-200 text-xs font-semibold text-orange-900"
                    >
                      {cat}: {count.toLocaleString()}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Important Dates & Selection */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
              <div className="p-4 bg-blue-50/60 rounded-xl border border-blue-200 space-y-1.5">
                <h5 className="font-bold text-blue-950 text-xs uppercase mb-2">Important Dates</h5>
                <p><strong>Start Date:</strong> {selected.start_date}</p>
                <p><strong>Last Date:</strong> {selected.last_date}</p>
                {selected.exam_date && <p><strong>Exam Date:</strong> {selected.exam_date}</p>}
              </div>

              <div className="p-4 bg-green-50/60 rounded-xl border border-green-200">
                <h5 className="font-bold text-green-950 text-xs uppercase mb-2">Selection Stages</h5>
                <ol className="list-decimal list-inside space-y-1 text-xs text-green-900">
                  {selected.selection_stages.map((st, idx) => (
                    <li key={idx}>{st}</li>
                  ))}
                </ol>
              </div>
            </div>

            {selected.highlights.length > 0 && (
              <ul className="list-disc list-inside text-xs text-gray-700 space-y-1 bg-gray-50 p-4 rounded-xl">
                {selected.highlights.map((h, i) => (
                  <li key={i}>{h}</li>
                ))}
              </ul>
            )}

            {/* Inline Eligibility & Private Vault Validation Result */}
            {vaultValidation && (
              <div
                className={`p-4 rounded-xl border text-sm space-y-2 ${
                  vaultValidation.eligible
                    ? 'bg-green-50 border-green-300 text-green-900'
                    : 'bg-red-50 border-red-300 text-red-900'
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2 font-bold">
                  <span className="inline-flex items-center gap-2">
                    {vaultValidation.eligible ? <FiCheckCircle /> : <FiXCircle />}
                    {vaultValidation.eligible
                      ? `ELIGIBLE (${vaultValidation.profile_snapshot.full_name})`
                      : `NOT ELIGIBLE (${vaultValidation.profile_snapshot.full_name})`}
                  </span>
                  <span className="px-2.5 py-0.5 rounded-full bg-white border text-xs text-blue-800">
                    Vault Docs Ready: {vaultValidation.doc_readiness_pct}%
                  </span>
                </div>
                {vaultValidation.missing_requirements.length > 0 && (
                  <p className="text-xs">{vaultValidation.missing_requirements.join(' • ')}</p>
                )}
                {vaultValidation.documents_missing.length > 0 && (
                  <p className="text-xs text-amber-900">
                    <strong>Missing Vault Docs:</strong>{' '}
                    {vaultValidation.documents_missing.map((d) => d.required_name).join(', ')}
                  </p>
                )}
              </div>
            )}

            {eligResult && (
              <div
                className={`p-4 rounded-xl border text-sm ${
                  eligResult.result.eligible
                    ? 'bg-green-50 border-green-300 text-green-900'
                    : 'bg-red-50 border-red-300 text-red-900'
                }`}
              >
                <div className="flex items-center gap-2 font-bold mb-1">
                  {eligResult.result.eligible ? <FiCheckCircle /> : <FiXCircle />}
                  <span>
                    {eligResult.result.eligible
                      ? `You are ELIGIBLE (${eligResult.result.candidate_name})`
                      : `Not Eligible (${eligResult.result.candidate_name})`}
                  </span>
                </div>
                {eligResult.result.missing_requirements.length > 0 && (
                  <p className="text-xs">{eligResult.result.missing_requirements.join(' • ')}</p>
                )}
              </div>
            )}

            <div className="flex flex-wrap items-center justify-between gap-3 border-t pt-4">
              <button
                type="button"
                onClick={handleCheckInDossier}
                disabled={eligChecking}
                className="px-4 py-2 rounded-xl bg-green-600 text-white text-sm font-semibold hover:bg-green-700"
              >
                {eligChecking
                  ? 'Validating...'
                  : localStorage.getItem(ACCESS_TOKEN_KEY)
                  ? 'Validate with My Private Vault'
                  : 'Check My Saved Profile Eligibility'}
              </button>

              <div className="flex gap-2">
                <a
                  href={apiService.getNotificationCalendarUrl(selected.notification_id)}
                  className="px-4 py-2 rounded-xl bg-blue-50 text-blue-700 border border-blue-200 text-sm font-semibold inline-flex items-center gap-1.5"
                >
                  <FiDownload /> Calendar (.ics)
                </a>
                {selected.official_url && (
                  <a
                    href={selected.official_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="px-4 py-2 rounded-xl bg-gray-900 text-white text-sm font-semibold inline-flex items-center gap-1.5"
                  >
                    Official Portal <FiExternalLink />
                  </a>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default NotificationsBoardView;
