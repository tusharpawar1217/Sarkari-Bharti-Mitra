/**
 * BharatGov AI - File Upload Component
 */
import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { useTranslation } from 'react-i18next';
import { FiUpload, FiFile, FiCheckCircle, FiXCircle } from 'react-icons/fi';
import { Language } from '../types';
import { apiService } from '../services/api';

interface FileUploadProps {
  onUploadComplete: (documentId: string) => void;
}

const FileUpload: React.FC<FileUploadProps> = ({ onUploadComplete }) => {
  const { t } = useTranslation();
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const [language, setLanguage] = useState<Language>('en');

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    if (acceptedFiles.length === 0) return;

    const file = acceptedFiles[0];
    
    // Validate file type
    if (file.type !== 'application/pdf') {
      setError(t('upload.fileType'));
      return;
    }

    // Validate file size (50MB)
    if (file.size > 50 * 1024 * 1024) {
      setError(t('upload.fileSize'));
      return;
    }

    setUploading(true);
    setError(null);
    setSuccess(false);
    setProgress(0);

    try {
      const response = await apiService.uploadDocument(
        file,
        language,
        (progress) => setProgress(progress)
      );

      setSuccess(true);
      setUploading(false);
      setProgress(100);
      
      // Show success message for 2 seconds before transitioning
      setTimeout(() => {
        onUploadComplete(response.document_id);
      }, 2000);

    } catch (err: any) {
      setError(err.response?.data?.detail || t('upload.error'));
      setUploading(false);
    }
  }, [language, onUploadComplete, t]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf']
    },
    maxFiles: 1,
    disabled: uploading,
  });

  return (
    <div className="max-w-2xl mx-auto p-6">
      <div className="mb-6">
        <h2 className="text-3xl font-bold text-gray-900 mb-2">
          {t('upload.title')}
        </h2>
        <p className="text-gray-600">{t('upload.subtitle')}</p>
      </div>

      {/* Language Selector */}
      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          {t('upload.language')}
        </label>
        <select
          value={language}
          onChange={(e) => setLanguage(e.target.value as Language)}
          className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500"
          disabled={uploading}
        >
          <option value="en">English</option>
          <option value="hi">हिंदी (Hindi)</option>
          <option value="mr">मराठी (Marathi)</option>
        </select>
      </div>

      {/* Dropzone */}
      <div
        {...getRootProps()}
        className={`
          border-2 border-dashed rounded-lg p-12 text-center cursor-pointer
          transition-colors duration-200
          ${isDragActive ? 'border-primary-500 bg-primary-50' : 'border-gray-300 hover:border-primary-400'}
          ${uploading ? 'opacity-50 cursor-not-allowed' : ''}
        `}
      >
        <input {...getInputProps()} />
        
        {!uploading && !success && !error && (
          <div>
            <FiUpload className="mx-auto h-12 w-12 text-gray-400 mb-4" />
            <p className="text-lg text-gray-700 mb-2">
              {t('upload.dragDrop')}
            </p>
            <p className="text-sm text-gray-500">
              {t('upload.fileType')} • {t('upload.fileSize')}
            </p>
          </div>
        )}

        {uploading && (
          <div>
            <FiFile className="mx-auto h-12 w-12 text-primary-500 mb-4 animate-pulse" />
            <p className="text-lg text-gray-700 mb-4">
              {progress < 100 ? t('upload.uploading') : t('upload.processing')}
            </p>
            <div className="w-full bg-gray-200 rounded-full h-2 mb-2">
              <div
                className="bg-primary-500 h-2 rounded-full transition-all duration-300"
                style={{ width: `${progress}%` }}
              />
            </div>
            <p className="text-sm text-gray-600">{progress}%</p>
          </div>
        )}

        {success && (
          <div className="animate-fadeIn">
            <div className="mb-4 relative">
              <FiCheckCircle className="mx-auto h-16 w-16 text-green-500 animate-bounce" />
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="h-20 w-20 bg-green-500 rounded-full opacity-20 animate-ping"></div>
              </div>
            </div>
            <p className="text-2xl text-green-700 font-bold mb-2">
              ✅ PDF Parsed Successfully!
            </p>
            <p className="text-sm text-gray-600">
              Document uploaded and processed
            </p>
            <div className="mt-4 flex items-center justify-center space-x-2 text-sm text-gray-500">
              <div className="animate-spin h-4 w-4 border-2 border-green-500 border-t-transparent rounded-full"></div>
              <span>Loading extraction view...</span>
            </div>
          </div>
        )}

        {error && (
          <div>
            <FiXCircle className="mx-auto h-12 w-12 text-red-500 mb-4" />
            <p className="text-lg text-red-700 font-medium mb-2">
              {t('upload.error')}
            </p>
            <p className="text-sm text-red-600">{error}</p>
          </div>
        )}
      </div>

      {error && (
        <button
          onClick={() => {
            setError(null);
            setSuccess(false);
          }}
          className="mt-4 w-full px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 transition-colors"
        >
          {t('common.retry')}
        </button>
      )}
    </div>
  );
};

export default FileUpload;
