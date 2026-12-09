import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { FiGlobe, FiAward, FiCheckCircle, FiUsers } from 'react-icons/fi';
import { ToastContainer } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';
import FileUpload from './components/FileUpload';
import ExtractionView from './components/ExtractionView';
import ChatInterface from './components/ChatInterface';
import { Language } from './types';

function App() {
  const { t, i18n } = useTranslation();
  const [currentLanguage, setCurrentLanguage] = useState<Language>('en');
  const [documentId, setDocumentId] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'extraction' | 'chat'>('extraction');

  useEffect(() => {
    // Load saved language from localStorage
    const savedLang = localStorage.getItem('language') as Language;
    if (savedLang) {
      setCurrentLanguage(savedLang);
      i18n.changeLanguage(savedLang);
    }
  }, [i18n]);

  const changeLanguage = (lang: Language) => {
    setCurrentLanguage(lang);
    i18n.changeLanguage(lang);
    localStorage.setItem('language', lang);
  };

  const handleUploadComplete = (docId: string) => {
    setDocumentId(docId);
  };

  const handleReset = () => {
    setDocumentId(null);
    setActiveTab('extraction');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-orange-50 via-white to-green-50">
      {/* Animated Background Pattern */}
      <div className="fixed inset-0 z-0 opacity-5">
        <div className="absolute inset-0" style={{
          backgroundImage: `url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23FF9933' fill-opacity='0.4'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E")`,
        }} />
      </div>

      {/* Header */}
      <header className="relative z-10 bg-white/80 backdrop-blur-md shadow-lg border-b border-gray-200/50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-20">
            {/* Logo with Animation */}
            <div className="flex items-center space-x-4">
              <div className="relative">
                <div className="absolute inset-0 bg-gradient-to-r from-orange-600 to-green-600 rounded-lg blur-lg opacity-30 animate-pulse"></div>
                <div className="relative bg-gradient-to-r from-orange-600 to-green-600 p-3 rounded-lg">
                  <FiAward className="text-white text-2xl" />
                </div>
              </div>
              <div>
                <h1 className="text-3xl font-bold bg-gradient-to-r from-orange-600 via-orange-500 to-green-600 bg-clip-text text-transparent animate-gradient">
                  {t('app.title')}
                </h1>
                <p className="text-sm text-gray-600 font-medium hidden sm:block">
                  {t('app.subtitle')}
                </p>
              </div>
            </div>

            {/* Stats Banner (when no document) */}
            {!documentId && (
              <div className="hidden lg:flex items-center space-x-6 text-sm">
                <div className="flex items-center space-x-2 text-gray-600">
                  <FiCheckCircle className="text-green-600" />
                  <span className="font-medium">97%+ Accuracy</span>
                </div>
                <div className="flex items-center space-x-2 text-gray-600">
                  <FiUsers className="text-orange-600" />
                  <span className="font-medium">Multi-lingual</span>
                </div>
                <div className="flex items-center space-x-2 text-gray-600">
                  <FiGlobe className="text-blue-600" />
                  <span className="font-medium">AI-Powered</span>
                </div>
              </div>
            )}

            {/* Language Switcher with enhanced styling */}
            <div className="flex items-center space-x-3 bg-gradient-to-r from-orange-50 to-green-50 px-4 py-2 rounded-full border border-orange-200/50">
              <FiGlobe className="text-orange-600 text-lg" />
              <select
                value={currentLanguage}
                onChange={(e) => changeLanguage(e.target.value as Language)}
                className="bg-transparent border-none text-sm font-medium focus:outline-none focus:ring-0 cursor-pointer text-gray-700"
              >
                <option value="en">🇮🇳 English</option>
                <option value="hi">🇮🇳 हिंदी</option>
                <option value="mr">🇮🇳 मराठी</option>
              </select>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {!documentId ? (
          <div className="space-y-8">
            {/* Hero Section */}
            <div className="text-center space-y-4 mb-12 animate-fadeIn">
              <h2 className="text-4xl md:text-5xl font-bold text-gray-900 leading-tight">
                Your <span className="bg-gradient-to-r from-orange-600 to-green-600 bg-clip-text text-transparent">AI-Powered</span> 
                <br />Government Job Assistant
              </h2>
              <p className="text-lg text-gray-600 max-w-2xl mx-auto">
                Upload recruitment PDFs, extract data instantly, check eligibility, and get personalized guidance in English, Hindi, or Marathi
              </p>
              
              {/* Feature Pills */}
              <div className="flex flex-wrap justify-center gap-3 pt-4">
                <span className="px-4 py-2 bg-orange-100 text-orange-700 rounded-full text-sm font-medium border border-orange-200">
                  📄 PDF Extraction
                </span>
                <span className="px-4 py-2 bg-green-100 text-green-700 rounded-full text-sm font-medium border border-green-200">
                  ✅ Eligibility Check
                </span>
                <span className="px-4 py-2 bg-blue-100 text-blue-700 rounded-full text-sm font-medium border border-blue-200">
                  💬 AI Chat
                </span>
                <span className="px-4 py-2 bg-purple-100 text-purple-700 rounded-full text-sm font-medium border border-purple-200">
                  📊 Reports
                </span>
              </div>
            </div>

            <FileUpload onUploadComplete={handleUploadComplete} />
          </div>
        ) : (
          <div className="animate-fadeIn">
            <div className="mb-8 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 bg-white/80 backdrop-blur-sm p-6 rounded-2xl shadow-lg border border-gray-200/50">
              <div>
                <h2 className="text-3xl font-bold text-gray-900 mb-2">
                  📄 Document Analysis
                </h2>
                <p className="text-gray-600">View extracted data or chat with your document</p>
              </div>
              <button
                onClick={handleReset}
                className="px-6 py-3 text-sm font-medium text-white bg-gradient-to-r from-orange-600 to-orange-500 rounded-xl hover:from-orange-700 hover:to-orange-600 transition-all duration-300 shadow-lg hover:shadow-xl transform hover:-translate-y-0.5"
              >
                📤 Upload New Document
              </button>
            </div>

            {/* Enhanced Tabs */}
            <div className="mb-8 bg-white/80 backdrop-blur-sm rounded-2xl shadow-lg border border-gray-200/50 p-2">
              <nav className="flex space-x-2">
                <button
                  onClick={() => setActiveTab('extraction')}
                  className={`${
                    activeTab === 'extraction'
                      ? 'bg-gradient-to-r from-orange-600 to-orange-500 text-white shadow-lg'
                      : 'text-gray-600 hover:bg-gray-100'
                  } flex-1 py-4 px-6 rounded-xl font-semibold text-sm transition-all duration-300 transform hover:scale-105`}
                >
                  📊 Extracted Data
                </button>
                <button
                  onClick={() => setActiveTab('chat')}
                  className={`${
                    activeTab === 'chat'
                      ? 'bg-gradient-to-r from-green-600 to-green-500 text-white shadow-lg'
                      : 'text-gray-600 hover:bg-gray-100'
                  } flex-1 py-4 px-6 rounded-xl font-semibold text-sm transition-all duration-300 transform hover:scale-105`}
                >
                  💬 Chat & Q&A
                </button>
              </nav>
            </div>

            {/* Tab Content with Animation */}
            <div className="animate-fadeIn">
              {activeTab === 'extraction' ? (
                <ExtractionView documentId={documentId} />
              ) : (
                <ChatInterface documentId={documentId} />
              )}
            </div>
          </div>
        )}
      </main>

      {/* Enhanced Footer */}
      <footer className="relative z-10 bg-gradient-to-r from-orange-600 to-green-600 mt-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="text-center space-y-4">
            <div className="flex justify-center space-x-6 text-white/90 text-sm">
              <span className="flex items-center space-x-2">
                <FiCheckCircle />
                <span>97%+ Accuracy</span>
              </span>
              <span className="flex items-center space-x-2">
                <FiGlobe />
                <span>3 Languages</span>
              </span>
              <span className="flex items-center space-x-2">
                <FiUsers />
                <span>AI-Powered</span>
              </span>
            </div>
            <p className="text-white text-sm font-medium">
              © 2024 BharatGov AI • Built with ❤️ for Indian Job Seekers
            </p>
            <p className="text-white/80 text-xs">
              Powered by LangChain, FastAPI, React & Groq AI
            </p>
          </div>
        </div>
      </footer>

      {/* Toast Notifications with custom styling */}
      <ToastContainer
        position="bottom-right"
        autoClose={5000}
        hideProgressBar={false}
        newestOnTop
        closeOnClick
        rtl={false}
        pauseOnFocusLoss
        draggable
        pauseOnHover
        className="toast-container"
        toastClassName="bg-white shadow-2xl rounded-xl border border-gray-200"
      />
    </div>
  );
}

export default App;
