/**
 * BharatGov AI - Extraction View Component
 */
import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { FiCalendar, FiUsers, FiAward, FiDollarSign, FiList, FiDownload, FiCheckCircle } from 'react-icons/fi';
import { RecruitmentExtraction } from '../types';
import { apiService } from '../services/api';

interface ExtractionViewProps {
  documentId: string;
  onCheckEligibility?: () => void;
}

const ExtractionView: React.FC<ExtractionViewProps> = ({ documentId, onCheckEligibility }) => {
  const { t } = useTranslation();
  const [extraction, setExtraction] = useState<RecruitmentExtraction | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showSuccess, setShowSuccess] = useState(false);

  const loadExtraction = async () => {
    setLoading(true);
    setError(null);
    setShowSuccess(false);

    try {
      const data = await apiService.extractData(documentId);
      setExtraction(data);
      setShowSuccess(true);
      
      // Hide success message after 3 seconds
      setTimeout(() => {
        setShowSuccess(false);
      }, 3000);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to extract data');
    } finally {
      setLoading(false);
    }
  };

  if (!extraction && !loading) {
    return (
      <div className="bg-white rounded-lg shadow-md p-8 text-center">
        <h3 className="text-xl font-semibold text-gray-900 mb-4">
          {t('extraction.title')}
        </h3>
        <button
          onClick={loadExtraction}
          className="px-6 py-3 bg-primary-600 text-white rounded-md hover:bg-primary-700 transition-colors font-medium"
        >
          {t('extraction.extract')}
        </button>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow-md p-8">
        <div className="animate-pulse space-y-4">
          <div className="h-4 bg-gray-200 rounded w-3/4"></div>
          <div className="h-4 bg-gray-200 rounded w-1/2"></div>
          <div className="h-4 bg-gray-200 rounded w-5/6"></div>
        </div>
        <p className="text-center text-gray-600 mt-6">{t('extraction.extracting')}</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-white rounded-lg shadow-md p-8">
        <p className="text-red-600 mb-4">{error}</p>
        <button
          onClick={loadExtraction}
          className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 transition-colors"
        >
          {t('common.retry')}
        </button>
      </div>
    );
  }

  if (!extraction) return null;

  return (
    <div className="space-y-6">
      {/* Success Banner */}
      {showSuccess && (
        <div className="bg-gradient-to-r from-green-50 to-emerald-50 border-2 border-green-200 rounded-xl p-6 shadow-lg animate-fadeIn">
          <div className="flex items-center space-x-4">
            <div className="relative">
              <FiCheckCircle className="h-10 w-10 text-green-600" />
              <div className="absolute inset-0 h-10 w-10 bg-green-400 rounded-full opacity-20 animate-ping"></div>
            </div>
            <div>
              <h3 className="text-xl font-bold text-green-800 mb-1">
                ✅ Data Extraction Successful!
              </h3>
              <p className="text-sm text-green-700">
                All information has been extracted and structured from the PDF document
              </p>
            </div>
          </div>
        </div>
      )}
      {/* Header */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex justify-between items-start mb-4">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">
              {extraction.organization || 'Unknown Organization'}
            </h2>
            {extraction.advertisement_number && (
              <p className="text-gray-600">
                Advertisement No: {extraction.advertisement_number}
              </p>
            )}
          </div>
          <div className="flex flex-wrap items-center gap-2 text-right">
            <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-green-100 text-green-800">
              {t('extraction.confidence')}: {(extraction.confidence_score * 100).toFixed(0)}%
            </span>
            <a
              href={apiService.getCalendarDownloadUrl(documentId)}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-blue-50 text-blue-700 border border-blue-200 hover:bg-blue-100"
            >
              <FiDownload /> Add Dates (.ics)
            </a>
            {onCheckEligibility && (
              <button
                type="button"
                onClick={onCheckEligibility}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-green-600 text-white hover:bg-green-700"
              >
                <FiCheckCircle /> Check Eligibility
              </button>
            )}
          </div>
        </div>

        {extraction.posts.length > 0 && (
          <div className="mt-4">
            <h3 className="text-lg font-semibold text-gray-900 mb-2 flex items-center">
              <FiAward className="mr-2" />
              {t('extraction.posts')}
            </h3>
            <ul className="list-disc list-inside text-gray-700">
              {extraction.posts.map((post, idx) => (
                <li key={idx}>{post}</li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {/* Vacancies */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          <FiUsers className="mr-2" />
          {t('extraction.vacancies')}
        </h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="text-center p-4 bg-primary-50 rounded-lg">
            <p className="text-2xl font-bold text-primary-700">{extraction.vacancies.total}</p>
            <p className="text-sm text-gray-600">Total</p>
          </div>
          {extraction.vacancies.general && (
            <div className="text-center p-4 bg-gray-50 rounded-lg">
              <p className="text-2xl font-bold text-gray-700">{extraction.vacancies.general}</p>
              <p className="text-sm text-gray-600">General</p>
            </div>
          )}
          {extraction.vacancies.sc && (
            <div className="text-center p-4 bg-gray-50 rounded-lg">
              <p className="text-2xl font-bold text-gray-700">{extraction.vacancies.sc}</p>
              <p className="text-sm text-gray-600">SC</p>
            </div>
          )}
          {extraction.vacancies.st && (
            <div className="text-center p-4 bg-gray-50 rounded-lg">
              <p className="text-2xl font-bold text-gray-700">{extraction.vacancies.st}</p>
              <p className="text-sm text-gray-600">ST</p>
            </div>
          )}
          {extraction.vacancies.obc && (
            <div className="text-center p-4 bg-gray-50 rounded-lg">
              <p className="text-2xl font-bold text-gray-700">{extraction.vacancies.obc}</p>
              <p className="text-sm text-gray-600">OBC</p>
            </div>
          )}
          {extraction.vacancies.ews && (
            <div className="text-center p-4 bg-gray-50 rounded-lg">
              <p className="text-2xl font-bold text-gray-700">{extraction.vacancies.ews}</p>
              <p className="text-sm text-gray-600">EWS</p>
            </div>
          )}
        </div>
      </div>

      {/* Qualification & Age */}
      <div className="grid md:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            {t('extraction.qualification')}
          </h3>
          <div className="space-y-2 text-gray-700">
            <p><strong>Level:</strong> {extraction.qualification.degree_level}</p>
            <p><strong>Degrees:</strong> {extraction.qualification.required_degrees.join(', ')}</p>
            {extraction.qualification.streams && (
              <p><strong>Streams:</strong> {extraction.qualification.streams.join(', ')}</p>
            )}
            {extraction.qualification.minimum_percentage && (
              <p><strong>Min %:</strong> {extraction.qualification.minimum_percentage}%</p>
            )}
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            {t('extraction.ageLimit')}
          </h3>
          <div className="space-y-2 text-gray-700">
            {extraction.age_limit.minimum_age && (
              <p><strong>Min Age:</strong> {extraction.age_limit.minimum_age} years</p>
            )}
            {extraction.age_limit.maximum_age && (
              <p><strong>Max Age:</strong> {extraction.age_limit.maximum_age} years</p>
            )}
            {extraction.age_limit.cutoff_date && (
              <p><strong>As on:</strong> {extraction.age_limit.cutoff_date}</p>
            )}
            {Object.keys(extraction.age_limit.relaxations).length > 0 && (
              <div className="mt-3">
                <p className="font-medium mb-1">Relaxations:</p>
                <ul className="text-sm space-y-1">
                  {Object.entries(extraction.age_limit.relaxations).map(([category, years]) => (
                    <li key={category}>{category}: +{years} years</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Important Dates */}
      {extraction.important_dates.length > 0 && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <FiCalendar className="mr-2" />
            {t('extraction.dates')}
          </h3>
          <div className="space-y-3">
            {extraction.important_dates.map((date, idx) => (
              <div key={idx} className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                <span className="font-medium text-gray-900">{date.event}</span>
                <span className="text-gray-600">{date.date}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Selection Process */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          <FiList className="mr-2" />
          {t('extraction.selection')}
        </h3>
        <ol className="list-decimal list-inside space-y-2 text-gray-700">
          {extraction.selection_process.stages.map((stage, idx) => (
            <li key={idx}>{stage}</li>
          ))}
        </ol>
        {extraction.selection_process.description && (
          <p className="mt-3 text-gray-600 text-sm">{extraction.selection_process.description}</p>
        )}
      </div>

      {/* Fees */}
      {extraction.fee && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <FiDollarSign className="mr-2" />
            {t('extraction.fees')}
          </h3>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
            {extraction.fee.general && (
              <div className="p-3 bg-gray-50 rounded-lg">
                <p className="text-sm text-gray-600">General</p>
                <p className="text-lg font-semibold text-gray-900">₹{extraction.fee.general}</p>
              </div>
            )}
            {extraction.fee.sc_st && (
              <div className="p-3 bg-gray-50 rounded-lg">
                <p className="text-sm text-gray-600">SC/ST</p>
                <p className="text-lg font-semibold text-gray-900">₹{extraction.fee.sc_st}</p>
              </div>
            )}
            {extraction.fee.obc && (
              <div className="p-3 bg-gray-50 rounded-lg">
                <p className="text-sm text-gray-600">OBC</p>
                <p className="text-lg font-semibold text-gray-900">₹{extraction.fee.obc}</p>
              </div>
            )}
            {extraction.fee.female && (
              <div className="p-3 bg-gray-50 rounded-lg">
                <p className="text-sm text-gray-600">Female</p>
                <p className="text-lg font-semibold text-gray-900">₹{extraction.fee.female}</p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Links */}
      {(extraction.application_link || extraction.official_website) && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <div className="space-y-3">
            {extraction.application_link && (
              <a
                href={extraction.application_link}
                target="_blank"
                rel="noopener noreferrer"
                className="block px-4 py-2 bg-primary-600 text-white text-center rounded-md hover:bg-primary-700 transition-colors"
              >
                Apply Online →
              </a>
            )}
            {extraction.official_website && (
              <a
                href={extraction.official_website}
                target="_blank"
                rel="noopener noreferrer"
                className="block px-4 py-2 bg-gray-600 text-white text-center rounded-md hover:bg-gray-700 transition-colors"
              >
                Official Website →
              </a>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default ExtractionView;
