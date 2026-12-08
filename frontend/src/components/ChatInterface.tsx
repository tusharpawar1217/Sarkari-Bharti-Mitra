/**
 * BharatGov AI - Chat Interface Component
 */
import React, { useState, useRef, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { FiSend, FiUser, FiCpu, FiBook, FiChevronDown } from 'react-icons/fi';
import { ChatMessage, ChatResponse, Language } from '../types';
import { apiService } from '../services/api';

interface ChatInterfaceProps {
  documentId: string;
}

const ChatInterface: React.FC<ChatInterfaceProps> = ({ documentId }) => {
  const { t, i18n } = useTranslation();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [currentResponse, setCurrentResponse] = useState<ChatResponse | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMessage: ChatMessage = {
      role: 'user',
      content: input,
      language: i18n.language as Language
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await apiService.askQuestion(
        documentId,
        input,
        i18n.language as Language,
        messages
      );

      setCurrentResponse(response);

      const assistantMessage: ChatMessage = {
        role: 'assistant',
        content: response.answer,
        language: response.answer_language
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error: any) {
      console.error('Chat error:', error);
      
      const errorMessage: ChatMessage = {
        role: 'assistant',
        content: t('chat.error') || 'Sorry, an error occurred. Please try again.'
      };
      
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const suggestedQuestions = [
    t('chat.sample1') || 'What is the age limit?',
    t('chat.sample2') || 'What qualifications are required?',
    t('chat.sample3') || 'How much is the application fee?'
  ];

  return (
    <div className="bg-white rounded-lg shadow-md flex flex-col h-[600px]">
      {/* Header */}
      <div className="p-4 border-b border-gray-200">
        <h3 className="text-lg font-semibold text-gray-900 flex items-center">
          <FiCpu className="mr-2" />
          {t('chat.title')}
        </h3>
        <p className="text-sm text-gray-600 mt-1">
          {t('chat.subtitle') || 'Ask questions about this recruitment notice'}
        </p>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && (
          <div className="text-center py-8">
            <FiCpu className="mx-auto h-12 w-12 text-gray-400 mb-4" />
            <p className="text-gray-600 mb-4">{t('chat.empty') || 'Ask me anything about this document'}</p>
            
            <div className="space-y-2">
              <p className="text-sm text-gray-500">{t('chat.suggestions') || 'Try asking:'}</p>
              {suggestedQuestions.map((question, idx) => (
                <button
                  key={idx}
                  onClick={() => setInput(question)}
                  className="block w-full max-w-md mx-auto px-4 py-2 text-sm text-left text-primary-600 bg-primary-50 rounded-lg hover:bg-primary-100 transition-colors"
                >
                  {question}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((message, idx) => (
          <div
            key={idx}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`flex max-w-[80%] ${
                message.role === 'user' ? 'flex-row-reverse' : 'flex-row'
              }`}
            >
              {/* Avatar */}
              <div
                className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
                  message.role === 'user'
                    ? 'bg-primary-600 text-white ml-3'
                    : 'bg-gray-200 text-gray-600 mr-3'
                }`}
              >
                {message.role === 'user' ? <FiUser size={16} /> : <FiCpu size={16} />}
              </div>

              {/* Message bubble */}
              <div
                className={`px-4 py-3 rounded-lg ${
                  message.role === 'user'
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-100 text-gray-900'
                }`}
              >
                <p className="whitespace-pre-wrap">{message.content}</p>
              </div>
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex justify-start">
            <div className="flex max-w-[80%]">
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gray-200 text-gray-600 mr-3 flex items-center justify-center">
                <FiCpu size={16} />
              </div>
              <div className="px-4 py-3 rounded-lg bg-gray-100">
                <div className="flex space-x-2">
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
                </div>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Citations Panel (collapsible) */}
      {currentResponse && currentResponse.citations.length > 0 && (
        <div className="border-t border-gray-200 bg-gray-50 p-4">
          <details className="group">
            <summary className="flex items-center justify-between cursor-pointer text-sm font-medium text-gray-700 hover:text-gray-900">
              <span className="flex items-center">
                <FiBook className="mr-2" />
                {t('chat.citations')} ({currentResponse.citations.length})
              </span>
              <FiChevronDown className="transform group-open:rotate-180 transition-transform" />
            </summary>
            <div className="mt-3 space-y-2">
              {currentResponse.citations.map((citation, idx) => (
                <div key={idx} className="text-xs bg-white p-3 rounded border border-gray-200">
                  <div className="flex justify-between items-start mb-1">
                    <span className="font-medium text-primary-600">[{idx + 1}]</span>
                    <span className="text-gray-500">
                      {citation.section && `${citation.section} • `}
                      Page {citation.page_number}
                    </span>
                  </div>
                  <p className="text-gray-700">{citation.quoted_text}</p>
                  <div className="mt-1 text-gray-500">
                    {t('chat.confidence')}: {(citation.confidence * 100).toFixed(0)}%
                  </div>
                </div>
              ))}
            </div>
          </details>
        </div>
      )}

      {/* Input */}
      <div className="p-4 border-t border-gray-200">
        <div className="flex space-x-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder={t('chat.placeholder')}
            disabled={loading}
            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed"
          />
          <button
            onClick={handleSend}
            disabled={!input.trim() || loading}
            className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors flex items-center"
          >
            <FiSend className="mr-2" />
            {t('chat.send')}
          </button>
        </div>
        
        {currentResponse && (
          <div className="mt-2 text-xs text-gray-500 flex justify-between">
            <span>
              {t('chat.confidence')}: {(currentResponse.confidence_score * 100).toFixed(0)}%
            </span>
            <span>
              {currentResponse.processing_time_seconds.toFixed(2)}s
            </span>
          </div>
        )}
      </div>
    </div>
  );
};

export default ChatInterface;
