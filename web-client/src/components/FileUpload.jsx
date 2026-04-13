import { useState, useRef } from 'react';
import { uploadCSV } from '../api';

function FileUpload({ onUploadSuccess, isLoading, setIsLoading }) {
    const [dragActive, setDragActive] = useState(false);
    const [error, setError] = useState(null);
    const [uploadProgress, setUploadProgress] = useState(0);
    const fileInputRef = useRef(null);

    const handleDrag = (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === 'dragenter' || e.type === 'dragover') {
            setDragActive(true);
        } else if (e.type === 'dragleave') {
            setDragActive(false);
        }
    };

    const handleDrop = async (e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);

        const file = e.dataTransfer.files[0];
        if (file) {
            await handleUpload(file);
        }
    };

    const handleFileSelect = async (e) => {
        const file = e.target.files[0];
        if (file) {
            await handleUpload(file);
        }
    };

    const handleUpload = async (file) => {
        if (!file.name.endsWith('.csv')) {
            setError('Please upload a CSV file');
            return;
        }

        setError(null);
        setIsLoading(true);
        setUploadProgress(0);

        // Simulate progress
        const progressInterval = setInterval(() => {
            setUploadProgress(prev => Math.min(prev + 10, 90));
        }, 100);

        try {
            const result = await uploadCSV(file);
            setUploadProgress(100);
            setTimeout(() => {
                onUploadSuccess(result);
                setUploadProgress(0);
            }, 300);
        } catch (err) {
            setError(err.response?.data?.error || 'Failed to upload file');
            setUploadProgress(0);
        } finally {
            clearInterval(progressInterval);
            setIsLoading(false);
        }
    };

    return (
        <div className="w-full max-w-2xl mx-auto">
            {/* Upload Area */}
            <div
                className={`relative overflow-hidden border-2 border-dashed rounded-3xl p-12 text-center transition-all duration-500 cursor-pointer group
          ${dragActive
                        ? 'border-blue-400 bg-blue-500/10 scale-[1.02]'
                        : 'border-slate-600 hover:border-blue-500/50 bg-slate-800/30'
                    }
          ${isLoading ? 'pointer-events-none' : ''}
        `}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
                onClick={() => !isLoading && fileInputRef.current?.click()}
            >
                {/* Animated background gradients */}
                <div className="absolute inset-0 bg-gradient-to-br from-blue-500/5 via-transparent to-purple-500/5 opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
                <div className={`absolute -inset-1 bg-gradient-to-r from-blue-500 via-purple-500 to-pink-500 rounded-3xl blur-xl opacity-0 transition-opacity duration-500 ${dragActive ? 'opacity-20' : 'group-hover:opacity-10'}`}></div>

                <input
                    ref={fileInputRef}
                    type="file"
                    accept=".csv"
                    onChange={handleFileSelect}
                    className="hidden"
                />

                <div className="relative flex flex-col items-center gap-6">
                    {/* Animated icon */}
                    <div className={`relative transition-transform duration-500 ${dragActive ? 'scale-110' : 'group-hover:scale-105'}`}>
                        <div className="absolute inset-0 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full blur-2xl opacity-30 animate-pulse"></div>
                        <div className="relative w-24 h-24 rounded-full bg-gradient-to-br from-blue-500 via-purple-500 to-pink-500 flex items-center justify-center shadow-2xl shadow-blue-500/30">
                            {isLoading ? (
                                <svg className="w-10 h-10 text-white animate-spin" fill="none" viewBox="0 0 24 24">
                                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                                </svg>
                            ) : (
                                <svg className="w-12 h-12 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                                </svg>
                            )}
                        </div>
                    </div>

                    {/* Text content */}
                    <div className="space-y-2">
                        <h3 className="text-2xl font-bold text-white">
                            {isLoading ? 'Processing your data...' : 'Drop your CSV file here'}
                        </h3>
                        <p className="text-slate-400">
                            {isLoading ? 'Analyzing equipment parameters' : 'or click anywhere to browse'}
                        </p>
                    </div>

                    {/* Progress bar */}
                    {isLoading && (
                        <div className="w-full max-w-xs">
                            <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
                                <div
                                    className="h-full bg-gradient-to-r from-blue-500 via-purple-500 to-pink-500 rounded-full transition-all duration-300 ease-out"
                                    style={{ width: `${uploadProgress}%` }}
                                ></div>
                            </div>
                            <p className="text-sm text-slate-500 mt-2">{uploadProgress}% complete</p>
                        </div>
                    )}

                    {/* Supported format */}
                    {!isLoading && (
                        <div className="flex items-center gap-2 px-4 py-2 bg-slate-800/50 rounded-full border border-slate-700">
                            <svg className="w-4 h-4 text-emerald-400" fill="currentColor" viewBox="0 0 20 20">
                                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                            </svg>
                            <span className="text-xs text-slate-400">
                                Equipment Name, Type, Flowrate, Pressure, Temperature
                            </span>
                        </div>
                    )}
                </div>
            </div>

            {/* Error message */}
            {error && (
                <div className="mt-6 p-4 bg-red-500/10 border border-red-500/30 rounded-2xl flex items-center gap-3">
                    <div className="w-10 h-10 rounded-full bg-red-500/20 flex items-center justify-center flex-shrink-0">
                        <svg className="w-5 h-5 text-red-400" fill="currentColor" viewBox="0 0 20 20">
                            <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                        </svg>
                    </div>
                    <div>
                        <p className="text-red-400 font-medium">Upload Failed</p>
                        <p className="text-red-400/70 text-sm">{error}</p>
                    </div>
                </div>
            )}

            {/* Quick tips */}
            <div className="mt-8 grid grid-cols-3 gap-4">
                {[
                    { icon: '📊', text: 'Auto Analysis' },
                    { icon: '📈', text: 'Live Charts' },
                    { icon: '📄', text: 'PDF Reports' },
                ].map((tip, idx) => (
                    <div key={idx} className="text-center p-4 bg-slate-800/30 rounded-xl border border-slate-700/50">
                        <span className="text-2xl">{tip.icon}</span>
                        <p className="text-slate-400 text-sm mt-2">{tip.text}</p>
                    </div>
                ))}
            </div>
        </div>
    );
}

export default FileUpload;
