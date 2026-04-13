import { useState, useEffect } from 'react';
import FileUpload from './components/FileUpload';
import DataTable from './components/DataTable';
import Dashboard from './components/Dashboard';
import { getHistory, downloadReport } from './api';

function App() {
  const [data, setData] = useState(null);
  const [history, setHistory] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('upload');

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      const historyData = await getHistory();
      setHistory(historyData);
    } catch (err) {
      console.error('Failed to fetch history:', err);
    }
  };

  const handleUploadSuccess = (result) => {
    setData(result);
    setActiveTab('dashboard');
    fetchHistory();
  };

  const handleLoadHistory = (historyItem) => {
    setData({
      id: historyItem.id,
      filename: historyItem.filename,
      record_count: historyItem.record_count,
      stats: {
        avg_flowrate: historyItem.avg_flowrate,
        avg_pressure: historyItem.avg_pressure,
        avg_temperature: historyItem.avg_temperature,
      },
      type_distribution: historyItem.type_distribution,
      data: historyItem.raw_data,
    });
    setActiveTab('dashboard');
  };

  const handleDownloadPDF = async (id) => {
    try {
      await downloadReport(id);
    } catch (err) {
      console.error('Failed to download report:', err);
    }
  };

  const tabs = [
    { id: 'upload', label: 'Upload', icon: '📤' },
    { id: 'dashboard', label: 'Dashboard', icon: '📊' },
    { id: 'data', label: 'Data', icon: '📋' },
    { id: 'history', label: 'History', icon: '🕐' },
  ];

  return (
    <div className="min-h-screen">
      {/* Header */}
      <header className="sticky top-0 z-50 backdrop-blur-xl bg-slate-900/80 border-b border-slate-800/50">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            {/* Logo */}
            <div className="flex items-center gap-4">
              <div className="relative">
                <div className="absolute inset-0 bg-gradient-to-br from-blue-500 to-purple-600 rounded-xl blur-lg opacity-50"></div>
                <div className="relative w-12 h-12 rounded-xl bg-gradient-to-br from-blue-500 via-purple-500 to-pink-500 flex items-center justify-center shadow-lg">
                  <svg className="w-7 h-7 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                  </svg>
                </div>
              </div>
              <div>
                <h1 className="text-xl font-bold bg-gradient-to-r from-white to-slate-400 bg-clip-text text-transparent">
                  Chemical Equipment Visualizer
                </h1>
                <p className="text-xs text-slate-500">Parameter Analysis Dashboard</p>
              </div>
            </div>

            {/* Navigation */}
            <nav className="hidden md:flex items-center gap-1 p-1.5 bg-slate-800/50 rounded-2xl border border-slate-700/50">
              {tabs.map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  disabled={tab.id !== 'upload' && tab.id !== 'history' && !data}
                  className={`flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-medium transition-all duration-300
                    ${activeTab === tab.id
                      ? 'bg-gradient-to-r from-blue-500 to-purple-500 text-white shadow-lg shadow-blue-500/25'
                      : 'text-slate-400 hover:text-white hover:bg-slate-700/50'
                    }
                    ${tab.id !== 'upload' && tab.id !== 'history' && !data ? 'opacity-40 cursor-not-allowed' : ''}
                  `}
                >
                  <span>{tab.icon}</span>
                  <span>{tab.label}</span>
                </button>
              ))}
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-10">
        {/* Upload Tab */}
        {activeTab === 'upload' && (
          <div className="animate-fadeIn">
            <div className="text-center mb-12">
              <h2 className="text-4xl font-bold bg-gradient-to-r from-white via-blue-200 to-purple-200 bg-clip-text text-transparent mb-4">
                Upload Equipment Data
              </h2>
              <p className="text-slate-400 max-w-lg mx-auto">
                Upload a CSV file with your chemical equipment parameters for instant analysis and visualization
              </p>
            </div>
            <FileUpload
              onUploadSuccess={handleUploadSuccess}
              isLoading={isLoading}
              setIsLoading={setIsLoading}
            />
          </div>
        )}

        {/* Dashboard Tab */}
        {activeTab === 'dashboard' && data && (
          <div className="animate-fadeIn">
            <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 mb-8">
              <div>
                <h2 className="text-3xl font-bold text-white flex items-center gap-3">
                  <span className="text-2xl">📊</span>
                  {data.filename}
                </h2>
                <p className="text-slate-400 mt-1">
                  {data.record_count} equipment records analyzed
                </p>
              </div>
              <button
                onClick={() => handleDownloadPDF(data.id)}
                className="group flex items-center gap-3 px-6 py-3 bg-gradient-to-r from-blue-500 via-purple-500 to-pink-500 text-white rounded-xl font-semibold shadow-lg shadow-blue-500/25 hover:shadow-xl hover:shadow-blue-500/30 hover:scale-[1.02] transition-all duration-300"
              >
                <svg className="w-5 h-5 group-hover:animate-bounce" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                Download PDF Report
              </button>
            </div>
            <Dashboard stats={data.stats} typeDistribution={data.type_distribution} data={data.data} />
          </div>
        )}

        {/* Data Tab */}
        {activeTab === 'data' && data && (
          <div className="animate-fadeIn">
            <div className="mb-8">
              <h2 className="text-3xl font-bold text-white flex items-center gap-3">
                <span className="text-2xl">📋</span>
                Equipment Data
              </h2>
              <p className="text-slate-400 mt-1">
                Browse and search through all equipment records
              </p>
            </div>
            <DataTable data={data.data} />
          </div>
        )}

        {/* History Tab */}
        {activeTab === 'history' && (
          <div className="animate-fadeIn">
            <div className="mb-8">
              <h2 className="text-3xl font-bold text-white flex items-center gap-3">
                <span className="text-2xl">🕐</span>
                Upload History
              </h2>
              <p className="text-slate-400 mt-1">
                View and load your previous analysis sessions
              </p>
            </div>

            {history.length === 0 ? (
              <div className="text-center py-20">
                <div className="w-24 h-24 mx-auto mb-6 rounded-full bg-slate-800/50 flex items-center justify-center">
                  <span className="text-4xl">📭</span>
                </div>
                <p className="text-slate-400 text-lg">No uploads yet</p>
                <p className="text-slate-500 mt-2">Upload a CSV file to get started</p>
                <button
                  onClick={() => setActiveTab('upload')}
                  className="mt-6 px-6 py-3 bg-gradient-to-r from-blue-500 to-purple-500 text-white rounded-xl font-semibold hover:scale-[1.02] transition-all"
                >
                  Go to Upload
                </button>
              </div>
            ) : (
              <div className="grid gap-4">
                {history.map((item, idx) => (
                  <div
                    key={item.id}
                    className="group relative overflow-hidden bg-gradient-to-r from-slate-800/80 to-slate-900/80 backdrop-blur-xl border border-slate-700/50 rounded-2xl p-6 hover:border-blue-500/30 transition-all duration-300 hover:shadow-lg hover:shadow-blue-500/10"
                    style={{ animationDelay: `${idx * 100}ms` }}
                  >
                    <div className="absolute inset-0 bg-gradient-to-r from-blue-500/5 to-purple-500/5 opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>

                    <div className="relative flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                      <div className="flex items-center gap-4">
                        <div className="w-14 h-14 rounded-xl bg-gradient-to-br from-blue-500/20 to-purple-500/20 border border-blue-500/30 flex items-center justify-center">
                          <span className="text-2xl">📄</span>
                        </div>
                        <div>
                          <h3 className="font-bold text-white text-lg group-hover:text-blue-400 transition-colors">
                            {item.filename}
                          </h3>
                          <div className="flex items-center gap-4 mt-1">
                            <span className="text-sm text-slate-500">
                              {new Date(item.uploaded_at).toLocaleDateString('en-US', {
                                month: 'short',
                                day: 'numeric',
                                year: 'numeric',
                                hour: '2-digit',
                                minute: '2-digit'
                              })}
                            </span>
                            <span className="px-2 py-0.5 bg-blue-500/20 text-blue-400 rounded-full text-xs font-medium">
                              {item.record_count} records
                            </span>
                          </div>
                        </div>
                      </div>

                      <div className="flex gap-3">
                        <button
                          onClick={() => handleLoadHistory(item)}
                          className="px-5 py-2.5 bg-slate-700 hover:bg-slate-600 text-white rounded-xl text-sm font-medium transition-all"
                        >
                          View Analysis
                        </button>
                        <button
                          onClick={() => handleDownloadPDF(item.id)}
                          className="px-5 py-2.5 bg-gradient-to-r from-blue-500 to-purple-500 hover:from-blue-600 hover:to-purple-600 text-white rounded-xl text-sm font-medium transition-all shadow-lg shadow-blue-500/20"
                        >
                          PDF
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-800/50 mt-20">
        <div className="max-w-7xl mx-auto px-6 py-8">
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
            <p className="text-slate-500 text-sm">
              Chemical Equipment Visualizer © 2026
            </p>
            <div className="flex items-center gap-6 text-sm text-slate-500">
              <span>Built with React + Django</span>
              <span className="w-1 h-1 rounded-full bg-slate-600"></span>
              <span>Chart.js + Tailwind CSS</span>
            </div>
          </div>
        </div>
      </footer>

      <style>{`
        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(20px); }
          to { opacity: 1; transform: translateY(0); }
        }
        .animate-fadeIn {
          animation: fadeIn 0.5s ease-out forwards;
        }
      `}</style>
    </div>
  );
}

export default App;
