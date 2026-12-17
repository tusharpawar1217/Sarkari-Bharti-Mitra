import React, { useEffect, useState } from 'react';
import { FiBookOpen, FiCheckCircle, FiXCircle, FiRefreshCw, FiZap } from 'react-icons/fi';
import { toast } from 'react-toastify';
import { QuizQuestion } from '../types';
import { apiService } from '../services/api';

interface QuizPracticeViewProps {
  documentId?: string | null;
  isGuestUser?: boolean;
  onSignInPrompt?: () => void;
}

const QuizPracticeView: React.FC<QuizPracticeViewProps> = ({ documentId, isGuestUser = false, onSignInPrompt }) => {
  const [categories, setCategories] = useState<string[]>([]);
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [questions, setQuestions] = useState<QuizQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [loading, setLoading] = useState(false);
  const [guestQuestionsAnswered, setGuestQuestionsAnswered] = useState(0);
  const GUEST_FREE_LIMIT = 3;

  const loadQuestions = async (cat: string = selectedCategory) => {
    setLoading(true);
    setAnswers({});
    try {
      const res = await apiService.getQuizQuestions(cat, 10);
      setQuestions(res.questions);
      if (res.categories.length > 0) setCategories(res.categories);
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Failed to load quiz questions');
    } finally {
      setLoading(false);
    }
  };

  const handleDocumentQuiz = async () => {
    if (!documentId) return;
    setLoading(true);
    setAnswers({});
    try {
      const res = await apiService.generateDocumentQuiz(documentId, 5);
      setQuestions(res.questions);
      toast.success(`Generated ${res.total} questions from your uploaded PDF!`);
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Could not generate notice quiz');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadQuestions('All');
  }, []);

  const answeredCount = Object.keys(answers).length;
  const correctCount = questions.reduce(
    (acc, q) => (answers[q.id] === q.correct_index ? acc + 1 : acc),
    0
  );

  return (
    <div className="space-y-6">
      <div className="bg-white/90 backdrop-blur-sm rounded-2xl shadow-lg border border-gray-200/70 p-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <h3 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
              <FiBookOpen className="text-purple-600" />
              Competitive Exam MCQ Practice
            </h3>
            <p className="text-sm text-gray-600">
              Practice Indian Polity, GK, Economy, Aptitude &amp; Current Affairs with instant explanations.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <div className="px-4 py-2 rounded-xl bg-purple-100 text-purple-900 text-sm font-bold">
              Score: {correctCount} / {questions.length} ({answeredCount} answered)
            </div>
            {documentId && (
              <button
                type="button"
                onClick={handleDocumentQuiz}
                disabled={loading}
                className="px-4 py-2 rounded-xl bg-gradient-to-r from-purple-600 to-indigo-600 text-white text-sm font-semibold hover:opacity-90 flex items-center gap-2"
              >
                <FiZap /> Quiz from Uploaded PDF
              </button>
            )}
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2 mt-5">
          {['All', ...categories].map((cat) => (
            <button
              key={cat}
              type="button"
              onClick={() => {
                setSelectedCategory(cat);
                loadQuestions(cat);
              }}
              className={`px-3 py-1.5 rounded-full text-xs font-semibold transition-colors ${
                selectedCategory === cat
                  ? 'bg-purple-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              {cat}
            </button>
          ))}
          <button
            type="button"
            onClick={() => loadQuestions(selectedCategory)}
            disabled={loading}
            className="ml-auto px-3 py-1.5 rounded-lg border text-xs font-semibold text-gray-700 hover:bg-gray-50 flex items-center gap-1"
          >
            <FiRefreshCw /> Shuffle
          </button>
        </div>
      </div>

      {loading ? (
        <div className="bg-white rounded-2xl p-8 text-center text-gray-600">Loading questions...</div>
      ) : (
        <div className="space-y-4">
          {questions.map((q, qIdx) => {
            const chosen = answers[q.id];
            const isAnswered = chosen !== undefined;
            return (
              <div key={q.id} className="bg-white/95 rounded-2xl shadow border border-gray-200 p-6">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-purple-50 text-purple-700">
                    {q.category} • {q.difficulty}
                  </span>
                  <span className="text-xs text-gray-400">Q{qIdx + 1}</span>
                </div>
                <p className="font-semibold text-gray-900 mb-4">{q.question}</p>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
                  {q.options.map((opt, oIdx) => {
                    const isCorrect = oIdx === q.correct_index;
                    const isSelected = chosen === oIdx;
                    let btnStyle = 'bg-gray-50 border-gray-200 hover:bg-gray-100 text-gray-800';
                    if (isAnswered) {
                      if (isCorrect) {
                        btnStyle = 'bg-green-50 border-green-400 text-green-900 font-semibold';
                      } else if (isSelected) {
                        btnStyle = 'bg-red-50 border-red-400 text-red-900';
                      } else {
                        btnStyle = 'bg-gray-50 border-gray-200 text-gray-500';
                      }
                    }

                    return (
                      <button
                        key={oIdx}
                        type="button"
                        disabled={isAnswered}
                        onClick={() => setAnswers((prev) => ({ ...prev, [q.id]: oIdx }))}
                        className={`p-3 rounded-xl border text-left text-sm flex items-center justify-between transition-colors ${btnStyle}`}
                      >
                        <span>
                          <strong className="mr-2">{String.fromCharCode(65 + oIdx)}.</strong>
                          {opt}
                        </span>
                        {isAnswered && isCorrect && <FiCheckCircle className="text-green-600 flex-shrink-0" />}
                        {isAnswered && isSelected && !isCorrect && (
                          <FiXCircle className="text-red-600 flex-shrink-0" />
                        )}
                      </button>
                    );
                  })}
                </div>

                {isAnswered && (
                  <div className="mt-4 p-3 rounded-xl bg-blue-50 text-blue-900 text-xs">
                    <strong>Explanation:</strong> {q.explanation}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default QuizPracticeView;
