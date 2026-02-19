import { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  Mail, Send, Sparkles, FileText, UserPlus, MessageSquare, 
  Bell, Megaphone, HelpCircle, CheckCircle, XCircle, Loader2,
  Copy, Download, Eye, Code, Layout, Zap
} from 'lucide-react';

// API Base URL
const API_BASE_URL = 'http://localhost:5000/api';

function App() {
  const [activeTab, setActiveTab] = useState('templates');
  const [templates, setTemplates] = useState([]);
  const [selectedTemplate, setSelectedTemplate] = useState(null);
  const [formData, setFormData] = useState({});
  const [customEmailData, setCustomEmailData] = useState({
    purpose: '',
    context: '',
    tone: 'professional',
    format: 'plain',
    max_length: 500
  });
  const [generatedEmail, setGeneratedEmail] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [copied, setCopied] = useState(false);
  const [apiStatus, setApiStatus] = useState(null);

  // Template icons
  const templateIcons = {
    welcome: UserPlus,
    follow_up: MessageSquare,
    reminder: Bell,
    announcement: Megaphone,
    support: HelpCircle
  };

  // Fetch templates on mount
  useEffect(() => {
    fetchTemplates();
    checkApiHealth();
  }, []);

  const checkApiHealth = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/health`);
      setApiStatus(response.data);
    } catch (err) {
      console.error('API health check failed:', err);
      setApiStatus({ status: 'unhealthy' });
    }
  };

  const fetchTemplates = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/templates`);
      if (response.data.success) {
        setTemplates(response.data.templates);
      }
    } catch (err) {
      console.error('Error fetching templates:', err);
      setError('Failed to load templates. Make sure the Flask server is running.');
    }
  };

  const handleTemplateSelect = (template) => {
    setSelectedTemplate(template);
    setGeneratedEmail(null);
    setError(null);
    
    // Initialize form data with required fields
    const initialData = {};
    template.required_fields.forEach(field => {
      initialData[field] = '';
    });
    template.optional_fields?.forEach(field => {
      initialData[field] = '';
    });
    setFormData(initialData);
  };

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleCustomInputChange = (field, value) => {
    setCustomEmailData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const generateEmail = async () => {
    setLoading(true);
    setError(null);
    setGeneratedEmail(null);

    try {
      const response = await axios.post(`${API_BASE_URL}/generate`, {
        template_name: selectedTemplate.name,
        fields: formData
      });

      if (response.data.success) {
        setGeneratedEmail(response.data);
      } else {
        setError(response.data.error || 'Failed to generate email');
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to generate email');
    } finally {
      setLoading(false);
    }
  };

  const generateCustomEmail = async () => {
    setLoading(true);
    setError(null);
    setGeneratedEmail(null);

    try {
      const response = await axios.post(`${API_BASE_URL}/generate/custom`, customEmailData);

      if (response.data.success) {
        setGeneratedEmail(response.data);
      } else {
        setError(response.data.error || 'Failed to generate email');
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to generate email');
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const downloadEmail = () => {
    if (!generatedEmail) return;
    
    const content = `Subject: ${generatedEmail.subject}\n\n${generatedEmail.body}`;
    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `email_${Date.now()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="min-h-screen pb-12">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-50 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center space-x-3">
              <div className="bg-gradient-to-br from-blue-600 to-indigo-600 p-2 rounded-xl">
                <Mail className="h-6 w-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold gradient-text">Email Automation</h1>
                <p className="text-xs text-gray-500">Powered by Azure OpenAI</p>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              {apiStatus && (
                <div className={`flex items-center space-x-2 px-3 py-1 rounded-full ${
                  apiStatus.status === 'healthy' 
                    ? 'bg-green-100 text-green-800' 
                    : 'bg-red-100 text-red-800'
                }`}>
                  <div className={`h-2 w-2 rounded-full ${
                    apiStatus.status === 'healthy' ? 'bg-green-500' : 'bg-red-500'
                  } ${apiStatus.status === 'healthy' ? 'animate-pulse' : ''}`}></div>
                  <span className="text-xs font-medium">
                    {apiStatus.status === 'healthy' ? 'Connected' : 'Disconnected'}
                  </span>
                </div>
              )}
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Banner */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
          <div className="card bg-gradient-to-br from-blue-500 to-blue-600 text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-blue-100 text-sm">Available Templates</p>
                <p className="text-3xl font-bold mt-1">{templates.length}</p>
              </div>
              <FileText className="h-12 w-12 text-blue-200" />
            </div>
          </div>
          
          <div className="card bg-gradient-to-br from-purple-500 to-purple-600 text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-purple-100 text-sm">Formats Supported</p>
                <p className="text-3xl font-bold mt-1">3</p>
              </div>
              <Layout className="h-12 w-12 text-purple-200" />
            </div>
          </div>
          
          <div className="card bg-gradient-to-br from-green-500 to-green-600 text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-green-100 text-sm">AI-Powered</p>
                <p className="text-3xl font-bold mt-1">GPT-4</p>
              </div>
              <Zap className="h-12 w-12 text-green-200" />
            </div>
          </div>
        </div>

        {/* Tabs */}
        <div className="card mb-6">
          <div className="flex space-x-1 bg-gray-100 p-1 rounded-lg">
            <button
              onClick={() => setActiveTab('templates')}
              className={`flex-1 py-3 px-4 rounded-lg font-semibold transition-all duration-200 ${
                activeTab === 'templates'
                  ? 'bg-white text-blue-600 shadow-md'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              <div className="flex items-center justify-center space-x-2">
                <FileText className="h-5 w-5" />
                <span>Template Email</span>
              </div>
            </button>
            <button
              onClick={() => {
                setActiveTab('custom');
                setSelectedTemplate(null);
                setGeneratedEmail(null);
              }}
              className={`flex-1 py-3 px-4 rounded-lg font-semibold transition-all duration-200 ${
                activeTab === 'custom'
                  ? 'bg-white text-blue-600 shadow-md'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              <div className="flex items-center justify-center space-x-2">
                <Sparkles className="h-5 w-5" />
                <span>Custom Email</span>
              </div>
            </button>
          </div>
        </div>

        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Panel - Input Form */}
          <div className="lg:col-span-2">
            {activeTab === 'templates' ? (
              <div className="space-y-6">
                {/* Template Selection */}
                {!selectedTemplate ? (
                  <div className="card">
                    <h2 className="text-2xl font-bold text-gray-900 mb-6">
                      Choose Email Template
                    </h2>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {templates.map((template) => {
                        const Icon = templateIcons[template.name] || Mail;
                        return (
                          <button
                            key={template.name}
                            onClick={() => handleTemplateSelect(template)}
                            className="card hover:shadow-xl transition-all duration-200 hover:scale-105 text-left border-2 border-transparent hover:border-blue-500"
                          >
                            <div className="flex items-start space-x-4">
                              <div className="bg-blue-100 p-3 rounded-lg">
                                <Icon className="h-6 w-6 text-blue-600" />
                              </div>
                              <div className="flex-1">
                                <h3 className="font-bold text-lg text-gray-900 capitalize">
                                  {template.name.replace('_', ' ')}
                                </h3>
                                <p className="text-sm text-gray-500 mt-1">
                                  Type: {template.type}
                                </p>
                                <div className="mt-3 space-x-2">
                                  <span className="badge-blue">
                                    {template.format}
                                  </span>
                                  <span className="badge-purple">
                                    {template.required_fields.length} fields
                                  </span>
                                </div>
                              </div>
                            </div>
                          </button>
                        );
                      })}
                    </div>
                  </div>
                ) : (
                  /* Template Form */
                  <div className="card">
                    <div className="flex items-center justify-between mb-6">
                      <h2 className="text-2xl font-bold text-gray-900 capitalize">
                        {selectedTemplate.name.replace('_', ' ')} Email
                      </h2>
                      <button
                        onClick={() => setSelectedTemplate(null)}
                        className="text-gray-500 hover:text-gray-700"
                      >
                        ← Back to Templates
                      </button>
                    </div>

                    <div className="space-y-6">
                      {/* Required Fields */}
                      <div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-4">
                          Required Information
                        </h3>
                        <div className="space-y-4">
                          {selectedTemplate.required_fields.map((field) => (
                            <div key={field}>
                              <label className="label">
                                {field.replace('_', ' ').toUpperCase()}
                                <span className="text-red-500 ml-1">*</span>
                              </label>
                              <input
                                type="text"
                                className="input"
                                placeholder={`Enter ${field.replace('_', ' ')}`}
                                value={formData[field] || ''}
                                onChange={(e) => handleInputChange(field, e.target.value)}
                              />
                            </div>
                          ))}
                        </div>
                      </div>

                      {/* Optional Fields */}
                      {selectedTemplate.optional_fields?.length > 0 && (
                        <div>
                          <h3 className="text-lg font-semibold text-gray-900 mb-4">
                            Optional Information
                          </h3>
                          <div className="space-y-4">
                            {selectedTemplate.optional_fields.map((field) => (
                              <div key={field}>
                                <label className="label">
                                  {field.replace('_', ' ').toUpperCase()}
                                </label>
                                <input
                                  type="text"
                                  className="input"
                                  placeholder={`Enter ${field.replace('_', ' ')} (optional)`}
                                  value={formData[field] || ''}
                                  onChange={(e) => handleInputChange(field, e.target.value)}
                                />
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Generate Button */}
                      <button
                        onClick={generateEmail}
                        disabled={loading || selectedTemplate.required_fields.some(f => !formData[f])}
                        className="btn-primary w-full flex items-center justify-center space-x-2"
                      >
                        {loading ? (
                          <>
                            <Loader2 className="h-5 w-5 animate-spin" />
                            <span>Generating...</span>
                          </>
                        ) : (
                          <>
                            <Send className="h-5 w-5" />
                            <span>Generate Email</span>
                          </>
                        )}
                      </button>
                    </div>
                  </div>
                )}
              </div>
            ) : (
              /* Custom Email Form */
              <div className="card">
                <h2 className="text-2xl font-bold text-gray-900 mb-6">
                  Create Custom Email
                </h2>

                <div className="space-y-6">
                  <div>
                    <label className="label">
                      PURPOSE <span className="text-red-500">*</span>
                    </label>
                    <input
                      type="text"
                      className="input"
                      placeholder="e.g., Follow up on meeting"
                      value={customEmailData.purpose}
                      onChange={(e) => handleCustomInputChange('purpose', e.target.value)}
                    />
                  </div>

                  <div>
                    <label className="label">
                      CONTEXT <span className="text-red-500">*</span>
                    </label>
                    <textarea
                      className="input"
                      rows="4"
                      placeholder="Provide context and details for the email..."
                      value={customEmailData.context}
                      onChange={(e) => handleCustomInputChange('context', e.target.value)}
                    />
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="label">TONE</label>
                      <select
                        className="input"
                        value={customEmailData.tone}
                        onChange={(e) => handleCustomInputChange('tone', e.target.value)}
                      >
                        <option value="professional">Professional</option>
                        <option value="friendly">Friendly</option>
                        <option value="formal">Formal</option>
                        <option value="casual">Casual</option>
                      </select>
                    </div>

                    <div>
                      <label className="label">FORMAT</label>
                      <select
                        className="input"
                        value={customEmailData.format}
                        onChange={(e) => handleCustomInputChange('format', e.target.value)}
                      >
                        <option value="plain">Plain Text</option>
                        <option value="html">HTML</option>
                        <option value="markdown">Markdown</option>
                      </select>
                    </div>
                  </div>

                  <div>
                    <label className="label">
                      MAX LENGTH (words)
                    </label>
                    <input
                      type="number"
                      className="input"
                      min="100"
                      max="2000"
                      value={customEmailData.max_length}
                      onChange={(e) => handleCustomInputChange('max_length', parseInt(e.target.value))}
                    />
                  </div>

                  <button
                    onClick={generateCustomEmail}
                    disabled={loading || !customEmailData.purpose || !customEmailData.context}
                    className="btn-primary w-full flex items-center justify-center space-x-2"
                  >
                    {loading ? (
                      <>
                        <Loader2 className="h-5 w-5 animate-spin" />
                        <span>Generating...</span>
                      </>
                    ) : (
                      <>
                        <Sparkles className="h-5 w-5" />
                        <span>Generate Custom Email</span>
                      </>
                    )}
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* Right Panel - Preview */}
          <div className="lg:col-span-1">
            <div className="card sticky top-24">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-bold text-gray-900">Preview</h3>
                {generatedEmail && (
                  <div className="flex space-x-2">
                    <button
                      onClick={() => copyToClipboard(`Subject: ${generatedEmail.subject}\n\n${generatedEmail.body}`)}
                      className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
                      title="Copy to clipboard"
                    >
                      {copied ? (
                        <CheckCircle className="h-5 w-5 text-green-600" />
                      ) : (
                        <Copy className="h-5 w-5 text-gray-600" />
                      )}
                    </button>
                    <button
                      onClick={downloadEmail}
                      className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
                      title="Download email"
                    >
                      <Download className="h-5 w-5 text-gray-600" />
                    </button>
                  </div>
                )}
              </div>

              {loading && (
                <div className="flex flex-col items-center justify-center py-12 space-y-4">
                  <div className="spinner"></div>
                  <p className="text-gray-600 text-sm">Generating your email...</p>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div className="bg-blue-600 h-2 rounded-full animate-pulse" style={{ width: '60%' }}></div>
                  </div>
                </div>
              )}

              {error && (
                <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                  <div className="flex items-start space-x-3">
                    <XCircle className="h-5 w-5 text-red-600 mt-0.5" />
                    <div>
                      <h4 className="font-semibold text-red-800">Error</h4>
                      <p className="text-sm text-red-600 mt-1">{error}</p>
                    </div>
                  </div>
                </div>
              )}

              {generatedEmail && !loading && (
                <div className="email-preview space-y-4">
                  <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                    <div className="flex items-center space-x-2">
                      <CheckCircle className="h-5 w-5 text-green-600" />
                      <span className="font-semibold text-green-800">Successfully Generated!</span>
                    </div>
                  </div>

                  <div>
                    <label className="label">SUBJECT</label>
                    <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
                      <p className="font-semibold text-gray-900">{generatedEmail.subject}</p>
                    </div>
                  </div>

                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <label className="label mb-0">BODY</label>
                      <span className="badge-blue">{generatedEmail.format}</span>
                    </div>
                    <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 max-h-96 overflow-y-auto">
                      {generatedEmail.format === 'html' ? (
                        <div 
                          className="prose prose-sm max-w-none"
                          dangerouslySetInnerHTML={{ __html: generatedEmail.body }}
                        />
                      ) : (
                        <pre className="whitespace-pre-wrap text-sm text-gray-700 font-sans">
                          {generatedEmail.body}
                        </pre>
                      )}
                    </div>
                  </div>

                  <div className="pt-4 border-t border-gray-200">
                    <p className="text-xs text-gray-500">
                      Template: <span className="font-semibold">{generatedEmail.template_used}</span>
                    </p>
                  </div>
                </div>
              )}

              {!loading && !error && !generatedEmail && (
                <div className="flex flex-col items-center justify-center py-12 text-center">
                  <div className="bg-gray-100 p-4 rounded-full mb-4">
                    <Eye className="h-8 w-8 text-gray-400" />
                  </div>
                  <p className="text-gray-500">
                    {activeTab === 'templates' && !selectedTemplate
                      ? 'Select a template to get started'
                      : 'Your generated email will appear here'}
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Features Section */}
        <div className="mt-12 grid grid-cols-1 md:grid-cols-4 gap-6">
          <div className="text-center">
            <div className="bg-blue-100 w-12 h-12 rounded-lg flex items-center justify-center mx-auto mb-3">
              <Sparkles className="h-6 w-6 text-blue-600" />
            </div>
            <h4 className="font-semibold text-gray-900 mb-1">Structured Generation</h4>
            <p className="text-sm text-gray-600">Pre-built templates for common scenarios</p>
          </div>
          
          <div className="text-center">
            <div className="bg-purple-100 w-12 h-12 rounded-lg flex items-center justify-center mx-auto mb-3">
              <Code className="h-6 w-6 text-purple-600" />
            </div>
            <h4 className="font-semibold text-gray-900 mb-1">Format Consistency</h4>
            <p className="text-sm text-gray-600">Plain, HTML, and Markdown support</p>
          </div>
          
          <div className="text-center">
            <div className="bg-green-100 w-12 h-12 rounded-lg flex items-center justify-center mx-auto mb-3">
              <CheckCircle className="h-6 w-6 text-green-600" />
            </div>
            <h4 className="font-semibold text-gray-900 mb-1">Edge Case Handling</h4>
            <p className="text-sm text-gray-600">Handles long inputs & special characters</p>
          </div>
          
          <div className="text-center">
            <div className="bg-orange-100 w-12 h-12 rounded-lg flex items-center justify-center mx-auto mb-3">
              <Zap className="h-6 w-6 text-orange-600" />
            </div>
            <h4 className="font-semibold text-gray-900 mb-1">Template Validation</h4>
            <p className="text-sm text-gray-600">Complete validation system</p>
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="text-center text-sm text-gray-600">
            <p>Email Automation System • Powered by Azure OpenAI & GPT-4</p>
            <p className="mt-1 text-xs text-gray-500">Building reliable email generation systems</p>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
