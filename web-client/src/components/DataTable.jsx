import { useState, useMemo } from 'react';

function DataTable({ data }) {
    const [sortConfig, setSortConfig] = useState({ key: null, direction: 'asc' });
    const [searchTerm, setSearchTerm] = useState('');
    const [currentPage, setCurrentPage] = useState(1);
    const [itemsPerPage, setItemsPerPage] = useState(10);

    const sortedData = useMemo(() => {
        let sortableData = [...data];

        if (searchTerm) {
            sortableData = sortableData.filter(item =>
                Object.values(item).some(val =>
                    String(val).toLowerCase().includes(searchTerm.toLowerCase())
                )
            );
        }

        if (sortConfig.key) {
            sortableData.sort((a, b) => {
                const aVal = a[sortConfig.key];
                const bVal = b[sortConfig.key];

                if (typeof aVal === 'number' && typeof bVal === 'number') {
                    return sortConfig.direction === 'asc' ? aVal - bVal : bVal - aVal;
                }

                const aStr = String(aVal).toLowerCase();
                const bStr = String(bVal).toLowerCase();

                if (aStr < bStr) return sortConfig.direction === 'asc' ? -1 : 1;
                if (aStr > bStr) return sortConfig.direction === 'asc' ? 1 : -1;
                return 0;
            });
        }

        return sortableData;
    }, [data, sortConfig, searchTerm]);

    const paginatedData = useMemo(() => {
        if (itemsPerPage === 'all') {
            return sortedData;
        }
        const start = (currentPage - 1) * itemsPerPage;
        return sortedData.slice(start, start + itemsPerPage);
    }, [sortedData, currentPage, itemsPerPage]);

    const totalPages = itemsPerPage === 'all' ? 1 : Math.ceil(sortedData.length / itemsPerPage);

    const handleSort = (key) => {
        setSortConfig(prev => ({
            key,
            direction: prev.key === key && prev.direction === 'asc' ? 'desc' : 'asc'
        }));
    };

    const handleItemsPerPageChange = (value) => {
        if (value === 'all') {
            setItemsPerPage('all');
        } else {
            setItemsPerPage(parseInt(value));
        }
        setCurrentPage(1);
    };

    const columns = [
        { key: 'equipment_name', label: 'Equipment Name', icon: '🔧' },
        { key: 'type', label: 'Type', icon: '📋' },
        { key: 'flowrate', label: 'Flowrate', icon: '💧', unit: 'm³/h' },
        { key: 'pressure', label: 'Pressure', icon: '📊', unit: 'bar' },
        { key: 'temperature', label: 'Temp', icon: '🌡️', unit: '°C' },
    ];

    const getSortIcon = (key) => {
        if (sortConfig.key !== key) {
            return (
                <svg className="w-4 h-4 text-slate-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16V4m0 0L3 8m4-4l4 4m6 0v12m0 0l4-4m-4 4l-4-4" />
                </svg>
            );
        }
        return sortConfig.direction === 'asc' ? (
            <svg className="w-4 h-4 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 15l7-7 7 7" />
            </svg>
        ) : (
            <svg className="w-4 h-4 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
            </svg>
        );
    };

    const getTypeColor = (type) => {
        const colors = {
            'Centrifugal': 'from-blue-500/20 to-cyan-500/20 border-blue-500/30 text-blue-400',
            'Gate': 'from-emerald-500/20 to-teal-500/20 border-emerald-500/30 text-emerald-400',
            'Reciprocating': 'from-purple-500/20 to-pink-500/20 border-purple-500/30 text-purple-400',
            'Shell and Tube': 'from-amber-500/20 to-orange-500/20 border-amber-500/30 text-amber-400',
            'Ball': 'from-rose-500/20 to-red-500/20 border-rose-500/30 text-rose-400',
            'CSTR': 'from-indigo-500/20 to-violet-500/20 border-indigo-500/30 text-indigo-400',
            'Gravity': 'from-lime-500/20 to-green-500/20 border-lime-500/30 text-lime-400',
        };
        return colors[type] || 'from-slate-500/20 to-gray-500/20 border-slate-500/30 text-slate-400';
    };

    return (
        <div className="relative overflow-hidden bg-gradient-to-br from-slate-800/80 to-slate-900/80 backdrop-blur-xl rounded-2xl border border-slate-700/50 shadow-2xl">
            {/* Header */}
            <div className="p-6 border-b border-slate-700/50">
                <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                    <div>
                        <h3 className="text-xl font-bold text-white">Equipment Data</h3>
                        <p className="text-slate-400 text-sm mt-1">{sortedData.length} records found</p>
                    </div>

                    <div className="flex flex-col sm:flex-row gap-4">
                        {/* Items per page selector */}
                        <div className="flex items-center gap-2">
                            <span className="text-slate-400 text-sm">Show:</span>
                            <select
                                value={itemsPerPage}
                                onChange={(e) => handleItemsPerPageChange(e.target.value)}
                                className="px-4 py-2 bg-slate-900/50 border border-slate-600 rounded-lg text-slate-200 focus:outline-none focus:border-blue-500 cursor-pointer"
                            >
                                <option value="10">10</option>
                                <option value="25">25</option>
                                <option value="50">50</option>
                                <option value="100">100</option>
                                <option value="all">All Records</option>
                            </select>
                        </div>

                        {/* Search */}
                        <div className="relative">
                            <svg className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                            </svg>
                            <input
                                type="text"
                                placeholder="Search equipment..."
                                value={searchTerm}
                                onChange={(e) => { setSearchTerm(e.target.value); setCurrentPage(1); }}
                                className="w-full sm:w-72 pl-12 pr-4 py-3 bg-slate-900/50 border border-slate-600 rounded-xl text-slate-200 placeholder-slate-500 focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition-all"
                            />
                        </div>
                    </div>
                </div>
            </div>

            {/* Table */}
            <div className={`overflow-x-auto ${itemsPerPage === 'all' && sortedData.length > 20 ? 'max-h-[600px] overflow-y-auto' : ''}`}>
                <table className="w-full">
                    <thead className="sticky top-0 z-10">
                        <tr className="bg-slate-900/95 backdrop-blur">
                            {columns.map(col => (
                                <th
                                    key={col.key}
                                    onClick={() => handleSort(col.key)}
                                    className="px-6 py-4 text-left cursor-pointer hover:bg-slate-800/50 transition-colors group"
                                >
                                    <span className="flex items-center gap-2">
                                        <span className="text-sm">{col.icon}</span>
                                        <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider group-hover:text-slate-300 transition-colors">
                                            {col.label}
                                        </span>
                                        <span className="opacity-50 group-hover:opacity-100 transition-opacity">
                                            {getSortIcon(col.key)}
                                        </span>
                                    </span>
                                </th>
                            ))}
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-700/50">
                        {paginatedData.map((row, idx) => (
                            <tr
                                key={idx}
                                className="group hover:bg-gradient-to-r hover:from-blue-500/5 hover:to-purple-500/5 transition-all duration-300"
                            >
                                <td className="px-6 py-4">
                                    <span className="text-white font-medium group-hover:text-blue-400 transition-colors">
                                        {row.equipment_name}
                                    </span>
                                </td>
                                <td className="px-6 py-4">
                                    <span className={`inline-flex px-3 py-1.5 rounded-full text-xs font-semibold bg-gradient-to-r border ${getTypeColor(row.type)}`}>
                                        {row.type}
                                    </span>
                                </td>
                                <td className="px-6 py-4">
                                    <span className="text-slate-300 font-mono">{row.flowrate?.toFixed(2)}</span>
                                    <span className="text-slate-500 text-xs ml-1">m³/h</span>
                                </td>
                                <td className="px-6 py-4">
                                    <span className="text-slate-300 font-mono">{row.pressure?.toFixed(2)}</span>
                                    <span className="text-slate-500 text-xs ml-1">bar</span>
                                </td>
                                <td className="px-6 py-4">
                                    <span className="text-slate-300 font-mono">{row.temperature?.toFixed(2)}</span>
                                    <span className="text-slate-500 text-xs ml-1">°C</span>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            {/* Footer / Pagination */}
            <div className="p-6 border-t border-slate-700/50 flex flex-col sm:flex-row items-center justify-between gap-4">
                <p className="text-sm text-slate-500">
                    {itemsPerPage === 'all' ? (
                        <>Showing <span className="text-slate-300 font-medium">all {sortedData.length}</span> records</>
                    ) : (
                        <>
                            Showing <span className="text-slate-300 font-medium">{Math.min((currentPage - 1) * itemsPerPage + 1, sortedData.length)}</span> to{' '}
                            <span className="text-slate-300 font-medium">{Math.min(currentPage * itemsPerPage, sortedData.length)}</span> of{' '}
                            <span className="text-slate-300 font-medium">{sortedData.length}</span> results
                        </>
                    )}
                </p>

                {itemsPerPage !== 'all' && totalPages > 1 && (
                    <div className="flex items-center gap-2">
                        <button
                            onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
                            disabled={currentPage === 1}
                            className="px-4 py-2 bg-slate-800 hover:bg-slate-700 disabled:opacity-50 disabled:cursor-not-allowed text-white rounded-lg transition-all font-medium"
                        >
                            Previous
                        </button>

                        <div className="flex items-center gap-1">
                            {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                                let page;
                                if (totalPages <= 5) {
                                    page = i + 1;
                                } else if (currentPage <= 3) {
                                    page = i + 1;
                                } else if (currentPage >= totalPages - 2) {
                                    page = totalPages - 4 + i;
                                } else {
                                    page = currentPage - 2 + i;
                                }

                                return (
                                    <button
                                        key={page}
                                        onClick={() => setCurrentPage(page)}
                                        className={`w-10 h-10 rounded-lg font-medium transition-all ${currentPage === page
                                                ? 'bg-gradient-to-r from-blue-500 to-purple-500 text-white shadow-lg shadow-blue-500/30'
                                                : 'bg-slate-800 text-slate-400 hover:bg-slate-700 hover:text-white'
                                            }`}
                                    >
                                        {page}
                                    </button>
                                );
                            })}
                        </div>

                        <button
                            onClick={() => setCurrentPage(p => Math.min(totalPages, p + 1))}
                            disabled={currentPage === totalPages}
                            className="px-4 py-2 bg-slate-800 hover:bg-slate-700 disabled:opacity-50 disabled:cursor-not-allowed text-white rounded-lg transition-all font-medium"
                        >
                            Next
                        </button>
                    </div>
                )}
            </div>
        </div>
    );
}

export default DataTable;
