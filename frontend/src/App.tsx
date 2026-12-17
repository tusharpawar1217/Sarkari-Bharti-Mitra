import { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import {
  FiGlobe,
  FiAward,
  FiCheckCircle,
  FiUsers,
  FiFileText,
  FiCompass,
  FiShield,
  FiBookOpen,
  FiBell,
  FiLock,
  FiLogOut,
  FiUser,
} from 'react-icons/fi';
import { ToastContainer, toast } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';
import FileUpload from './components/FileUpload';
import ExtractionView from './components/ExtractionView';
import ChatInterface from './components/ChatInterface';
import EligibilityCheckerView from './components/EligibilityCheckerView';
import JobRadarView from './components/JobRadarView';
import QuizPracticeView from './components/QuizPracticeView';
import NotificationsBoardView from './components/NotificationsBoardView';
import AuthModal from './components/AuthModal';
import MyVaultView from './components/MyVaultView';
import { AuthUserWithProfile, Language } from './types';
import { ACCESS_TOKEN_KEY, apiService } from './services/api';

type AppSection = 'analyzer' | 'notifications' | 'radar' | 'eligibility' | 'quiz' | 'vault';

function App() {
  const { t, i18n } = useTranslation();
  const [currentLanguage, setCurrentLanguage] = useState<Language>('en');
  const [activeSection, setActiveSection] = useState<AppSection>('analyzer');
  const [documentId, setDocumentId] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'extraction' | 'chat' | 'eligibility'>('extraction');
  const [authUser, setAuthUser] = useState<AuthUserWithProfile | null>(null);
  const [authModalOpen, setAuthModalOpen] = useState(false);

  useEffect(() => {
    const savedLang = localStorage.getItem('language') as Language;
    if (savedLang) {
      setCurrentLanguage(savedLang);
      i18n.changeLanguage(savedLang);
    }

    if (localStorage.getItem(ACCESS_TOKEN_KEY)) {
      apiService
        .getMyProfile()
        .then((u) => setAuthUser(u))
        .catch(() => {
          localStorage.removeItem(ACCESS_TOKEN_KEY);
        });
    } else {
      // Guest users start on notifications board
      setActiveSection('notifications');
    }
  }, [i18n]);

  const handleLogout = async () => {
    await apiService.logoutUser();
    setAuthUser(null);
    // Redirect to notifications board after logout
    setActiveSection('notifications');
    setDocumentId(null);
    toast.info('Signed out from private session. Viewing public job notifications.');
  };

  // Handler for guest users trying to access protected features
  const handleProtectedFeatureClick = (section: AppSection) => {
    if (!authUser) {
      toast.warning('🔒 Please sign in to access this feature', {
        position: 'top-center',
        autoClose: 3000,
      });
      setAuthModalOpen(true);
      return;
    }
    setActiveSection(section);
  };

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
            {!documentId && authUser && (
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
            
            {/* Guest User Banner */}
            {!authUser && (
              <div className="hidden lg:flex items-center space-x-3 bg-orange-50 border border-orange-200 px-4 py-2 rounded-lg">
                <FiBell className="text-orange-600 text-lg" />
                <span className="text-sm font-medium text-gray-700">
                  Browsing as <strong>Guest</strong> - Sign in for premium features
                </span>
              </div>
            )}

            {/* Language Switcher + Private Login */}
            <div className="flex items-center space-x-3">
              <div className="flex items-center space-x-2 bg-gradient-to-r from-orange-50 to-green-50 px-3 py-2 rounded-full border border-orange-200/50">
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

              {authUser ? (
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => setActiveSection('vault')}
                    className="px-3.5 py-2 rounded-full bg-green-50 border border-green-200 text-green-800 text-xs font-bold inline-flex items-center gap-1.5 hover:bg-green-100"
                  >
                    <FiUser /> {authUser.full_name}
                  </button>
                  <button
                    type="button"
                    onClick={handleLogout}
                    className="p-2 rounded-full bg-gray-100 text-gray-600 hover:bg-red-50 hover:text-red-600"
                    title="Sign Out"
                  >
                    <FiLogOut />
                  </button>
                </div>
              ) : (
                <button
                  type="button"
                  onClick={() => setAuthModalOpen(true)}
                  className="px-4 py-2 rounded-full bg-gradient-to-r from-orange-600 to-green-600 text-white text-xs font-bold inline-flex items-center gap-1.5 shadow hover:opacity-95"
                >
                  <FiLock /> Sign In / Vault
                </button>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Main Navigation Bar */}
      <nav className="relative z-10 bg-white/70 backdrop-blur-sm border-b border-gray-200/60">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-wrap gap-2 py-2.5">
          {/* Always visible - Job Notifications (Public) */}
          <button
            type="button"
            onClick={() => setActiveSection('notifications')}
            className={`px-4 py-2 rounded-xl text-sm font-semibold inline-flex items-center gap-2 transition-all ${
              activeSection === 'notifications'
                ? 'bg-gradient-to-r from-orange-600 to-green-600 text-white shadow-md'
                : 'text-gray-700 hover:bg-orange-50'
            }`}
          >
            <FiBell />
            <span>{t('nav.notifications', 'Job Notifications')} 📢</span>
          </button>

          {/* Protected Features - Show with lock icon if not logged in */}
          {authUser ? (
            // Logged-in users see all features
            <>
              <button
                type="button"
                onClick={() => setActiveSection('analyzer')}
                className={`px-4 py-2 rounded-xl text-sm font-semibold inline-flex items-center gap-2 transition-all ${
                  activeSection === 'analyzer'
                    ? 'bg-gradient-to-r from-orange-600 to-green-600 text-white shadow-md'
                    : 'text-gray-700 hover:bg-orange-50'
                }`}
              >
                <FiFileText />
                <span>{t('nav.analyzer', 'PDF Analyzer')}</span>
              </button>
              
              <button
                type="button"
                onClick={() => setActiveSection('radar')}
                className={`px-4 py-2 rounded-xl text-sm font-semibold inline-flex items-center gap-2 transition-all ${
                  activeSection === 'radar'
                    ? 'bg-gradient-to-r from-orange-600 to-green-600 text-white shadow-md'
                    : 'text-gray-700 hover:bg-orange-50'
                }`}
              >
                <FiCompass />
                <span>{t('nav.radar', 'Job Radar & Match')}</span>
              </button>
              
              <button
                type="button"
                onClick={() => setActiveSection('eligibility')}
                className={`px-4 py-2 rounded-xl text-sm font-semibold inline-flex items-center gap-2 transition-all ${
                  activeSection === 'eligibility'
                    ? 'bg-gradient-to-r from-orange-600 to-green-600 text-white shadow-md'
                    : 'text-gray-700 hover:bg-orange-50'
                }`}
              >
                <FiShield />
                <span>{t('nav.eligibilityTools', 'Eligibility & Physical')}</span>
              </button>
              
              <button
                type="button"
                onClick={() => setActiveSection('quiz')}
                className={`px-4 py-2 rounded-xl text-sm font-semibold inline-flex items-center gap-2 transition-all ${
                  activeSection === 'quiz'
                    ? 'bg-gradient-to-r from-orange-600 to-green-600 text-white shadow-md'
                    : 'text-gray-700 hover:bg-orange-50'
                }`}
              >
                <FiBookOpen />
                <span>{t('nav.quiz', 'GK / GS Quiz')}</span>
              </button>
              
              <button
                type="button"
                onClick={() => setActiveSection('vault')}
                className={`px-4 py-2 rounded-xl text-sm font-semibold inline-flex items-center gap-2 transition-all ${
                  activeSection === 'vault'
                    ? 'bg-gradient-to-r from-orange-600 to-green-600 text-white shadow-md'
                    : 'text-gray-700 hover:bg-orange-50'
                }`}
              >
                <FiLock />
                <span>{t('nav.vault', 'My Private Vault')}</span>
              </button>
            </>
          ) : (
            // Guest users see locked features
            <>
              <button
                type="button"
                onClick={() => handleProtectedFeatureClick('analyzer')}
                className="px-4 py-2 rounded-xl text-sm font-semibold inline-flex items-center gap-2 transition-all text-gray-500 bg-gray-100 hover:bg-gray-200 opacity-75"
                title="Sign in to access"
              >
                <FiLock className="text-orange-600" />
                <span>{t('nav.analyzer', 'PDF Analyzer')}</span>
              </button>
              
              <button
                type="button"
                onClick={() => handleProtectedFeatureClick('radar')}
                className="px-4 py-2 rounded-xl text-sm font-semibold inline-flex items-center gap-2 transition-all text-gray-500 bg-gray-100 hover:bg-gray-200 opacity-75"
                title="Sign in to access"
              >
                <FiLock className="text-orange-600" />
                <span>{t('nav.radar', 'Job Radar & Match')}</span>
              </button>
              
              <button
                type="button"
                onClick={() => handleProtectedFeatureClick('eligibility')}
                className="px-4 py-2 rounded-xl text-sm font-semibold inline-flex items-center gap-2 transition-all text-gray-500 bg-gray-100 hover:bg-gray-200 opacity-75"
                title="Sign in to access"
              >
                <FiLock className="text-orange-600" />
                <span>{t('nav.eligibilityTools', 'Eligibility & Physical')}</span>
              </button>
              
              <button
                type="button"
                onClick={() => handleProtectedFeatureClick('quiz')}
                className="px-4 py-2 rounded-xl text-sm font-semibold inline-flex items-center gap-2 transition-all text-gray-500 bg-gray-100 hover:bg-gray-200 opacity-75"
                title="Sign in to access"
              >
                <FiLock className="text-orange-600" />
                <span>{t('nav.quiz', 'GK / GS Quiz')}</span>
              </button>
              
              <button
                type="button"
                onClick={() => handleProtectedFeatureClick('vault')}
                className="px-4 py-2 rounded-xl text-sm font-semibold inline-flex items-center gap-2 transition-all text-gray-500 bg-gray-100 hover:bg-gray-200 opacity-75"
                title="Sign in to access"
              >
                <FiLock className="text-orange-600" />
                <span>{t('nav.vault', 'My Private Vault')}</span>
              </button>
            </>
          )}
        </div>
      </nav>

      {/* Main Content */}
      <main className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        {activeSection === 'vault' ? (
          <MyVaultView
            user={authUser}
            documentId={documentId}
            onOpenAuth={() => setAuthModalOpen(true)}
            onUserUpdated={(u) => setAuthUser(u)}
          />
        ) : activeSection === 'notifications' ? (
          // Always accessible - Job Notifications Board
          <NotificationsBoardView />
        ) : !authUser ? (
          // Guest users see sign-in prompt for protected features
          <div className="text-center space-y-8 animate-fadeIn">
            <div className="bg-gradient-to-br from-orange-50 to-green-50 border-2 border-dashed border-orange-300 rounded-2xl p-12 max-w-2xl mx-auto">
              <div className="flex justify-center mb-6">
                <div className="p-6 bg-gradient-to-r from-orange-600 to-green-600 rounded-full">
                  <FiLock className="text-6xl text-white" />
                </div>
              </div>
              <h2 className="text-3xl font-bold text-gray-900 mb-4">
                🔒 Sign In to Access Premium Features
              </h2>
              <p className="text-lg text-gray-700 mb-6">
                Create a free account to unlock:
              </p>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-left mb-8">
                <div className="bg-white p-4 rounded-lg shadow-sm border border-orange-200">
                  <div className="flex items-center gap-3 mb-2">
                    <FiFileText className="text-2xl text-orange-600" />
                    <h3 className="font-bold text-gray-900">PDF Analyzer</h3>
                  </div>
                  <p className="text-sm text-gray-600">Upload & extract job details from PDF notifications</p>
                </div>
                <div className="bg-white p-4 rounded-lg shadow-sm border border-green-200">
                  <div className="flex items-center gap-3 mb-2">
                    <FiCompass className="text-2xl text-green-600" />
                    <h3 className="font-bold text-gray-900">Job Radar & Match</h3>
                  </div>
                  <p className="text-sm text-gray-600">AI-powered job matching based on your profile</p>
                </div>
                <div className="bg-white p-4 rounded-lg shadow-sm border border-blue-200">
                  <div className="flex items-center gap-3 mb-2">
                    <FiShield className="text-2xl text-blue-600" />
                    <h3 className="font-bold text-gray-900">Eligibility Checker</h3>
                  </div>
                  <p className="text-sm text-gray-600">Instant validation with auto-fill from your profile</p>
                </div>
                <div className="bg-white p-4 rounded-lg shadow-sm border border-purple-200">
                  <div className="flex items-center gap-3 mb-2">
                    <FiBookOpen className="text-2xl text-purple-600" />
                    <h3 className="font-bold text-gray-900">GK/GS Quiz</h3>
                  </div>
                  <p className="text-sm text-gray-600">Practice questions & exam preparation</p>
                </div>
              </div>
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <button
                  onClick={() => setAuthModalOpen(true)}
                  className="px-8 py-4 text-lg font-bold text-white bg-gradient-to-r from-orange-600 to-green-600 rounded-xl hover:opacity-90 transition-all shadow-lg hover:shadow-xl transform hover:-translate-y-0.5"
                >
                  🚀 Sign In / Create Free Account
                </button>
                <button
                  onClick={() => setActiveSection('notifications')}
                  className="px-8 py-4 text-lg font-semibold text-gray-700 bg-white border-2 border-gray-300 rounded-xl hover:bg-gray-50 transition-all"
                >
                  📋 Browse Job Notifications
                </button>
              </div>
              <p className="mt-6 text-sm text-gray-600">
                💡 <strong>Guest access:</strong> You can browse latest job notifications without signing in
              </p>
            </div>
          </div>
        ) : activeSection === 'radar' ? (
          <JobRadarView />
        ) : activeSection === 'eligibility' ? (
          <EligibilityCheckerView documentId={documentId} />
        ) : activeSection === 'quiz' ? (
          <QuizPracticeView documentId={documentId} />
        ) : !documentId ? (
          <div className="space-y-8">
            {/* Hero Section */}
            <div className="text-center space-y-4 mb-12 animate-fadeIn">
              <h2 className="text-4xl md:text-5xl font-bold text-gray-900 leading-tight">
                Your <span className="bg-gradient-to-r from-orange-600 to-green-600 bg-clip-text text-transparent">AI-Powered</span> 
                <br />Government Job Assistant
              </h2>
              <p className="text-lg text-gray-600 max-w-2xl mx-auto">
                Upload recruitment PDFs, match active Sarkari exams by profile, verify age/physical eligibility, and practice MCQs in English, Hindi, or Marathi
              </p>
              
              {/* Feature Pills */}
              <div className="flex flex-wrap justify-center gap-3 pt-4">
                <span className="px-4 py-2 bg-orange-100 text-orange-700 rounded-full text-sm font-medium border border-orange-200">
                  📄 PDF Extraction
                </span>
                <button
                  type="button"
                  onClick={() => setActiveSection('notifications')}
                  className="px-4 py-2 bg-rose-100 text-rose-800 rounded-full text-sm font-medium border border-rose-200 hover:bg-rose-200 transition-colors"
                >
                  📋 Govt Job Notifications
                </button>
                <button
                  type="button"
                  onClick={() => setActiveSection('radar')}
                  className="px-4 py-2 bg-amber-100 text-amber-800 rounded-full text-sm font-medium border border-amber-200 hover:bg-amber-200 transition-colors"
                >
                  🎯 Job Radar &amp; Backup Paths
                </button>
                <button
                  type="button"
                  onClick={() => setActiveSection('eligibility')}
                  className="px-4 py-2 bg-green-100 text-green-700 rounded-full text-sm font-medium border border-green-200 hover:bg-green-200 transition-colors"
                >
                  ✅ Eligibility &amp; Physical Check
                </button>
                <span className="px-4 py-2 bg-blue-100 text-blue-700 rounded-full text-sm font-medium border border-blue-200">
                  💬 AI Chat
                </span>
                <button
                  type="button"
                  onClick={() => setActiveSection('quiz')}
                  className="px-4 py-2 bg-purple-100 text-purple-700 rounded-full text-sm font-medium border border-purple-200 hover:bg-purple-200 transition-colors"
                >
                  📝 GK/GS Quiz &amp; Reports
                </button>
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
                <p className="text-gray-600">View extracted data, check eligibility, or chat with your document</p>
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
              <nav className="flex flex-wrap gap-2">
                <button
                  onClick={() => setActiveTab('extraction')}
                  className={`${
                    activeTab === 'extraction'
                      ? 'bg-gradient-to-r from-orange-600 to-orange-500 text-white shadow-lg'
                      : 'text-gray-600 hover:bg-gray-100'
                  } flex-1 py-4 px-6 rounded-xl font-semibold text-sm transition-all duration-300`}
                >
                  📊 Extracted Data
                </button>
                <button
                  onClick={() => setActiveTab('eligibility')}
                  className={`${
                    activeTab === 'eligibility'
                      ? 'bg-gradient-to-r from-blue-600 to-indigo-500 text-white shadow-lg'
                      : 'text-gray-600 hover:bg-gray-100'
                  } flex-1 py-4 px-6 rounded-xl font-semibold text-sm transition-all duration-300`}
                >
                  ✅ Eligibility &amp; Physical
                </button>
                <button
                  onClick={() => setActiveTab('chat')}
                  className={`${
                    activeTab === 'chat'
                      ? 'bg-gradient-to-r from-green-600 to-green-500 text-white shadow-lg'
                      : 'text-gray-600 hover:bg-gray-100'
                  } flex-1 py-4 px-6 rounded-xl font-semibold text-sm transition-all duration-300`}
                >
                  💬 Chat &amp; Q&amp;A
                </button>
              </nav>
            </div>

            {/* Tab Content with Animation */}
            <div className="animate-fadeIn">
              {activeTab === 'extraction' ? (
                <ExtractionView
                  documentId={documentId}
                  onCheckEligibility={() => setActiveTab('eligibility')}
                />
              ) : activeTab === 'eligibility' ? (
                <EligibilityCheckerView documentId={documentId} />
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

      <AuthModal
        isOpen={authModalOpen}
        onClose={() => setAuthModalOpen(false)}
        onAuthSuccess={(u) => {
          setAuthUser(u);
          setActiveSection('vault');
        }}
      />
    </div>
  );
}

export default App;
