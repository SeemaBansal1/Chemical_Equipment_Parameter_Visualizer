import { Bar, Doughnut, Line } from 'react-chartjs-2';
import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    BarElement,
    ArcElement,
    PointElement,
    LineElement,
    Title,
    Tooltip,
    Legend,
    Filler,
} from 'chart.js';

ChartJS.register(
    CategoryScale,
    LinearScale,
    BarElement,
    ArcElement,
    PointElement,
    LineElement,
    Title,
    Tooltip,
    Legend,
    Filler
);

// Animated counter hook
import { useState, useEffect } from 'react';

const useAnimatedValue = (value, duration = 1000) => {
    const [displayValue, setDisplayValue] = useState(0);

    useEffect(() => {
        let startTime;
        let animationFrame;
        const startValue = displayValue;

        const animate = (timestamp) => {
            if (!startTime) startTime = timestamp;
            const progress = Math.min((timestamp - startTime) / duration, 1);
            const easeOut = 1 - Math.pow(1 - progress, 3);
            setDisplayValue(startValue + (value - startValue) * easeOut);

            if (progress < 1) {
                animationFrame = requestAnimationFrame(animate);
            }
        };

        animationFrame = requestAnimationFrame(animate);
        return () => cancelAnimationFrame(animationFrame);
    }, [value, duration]);

    return displayValue;
};

function Dashboard({ stats, typeDistribution, data }) {
    const animatedFlowrate = useAnimatedValue(stats.avg_flowrate || 0);
    const animatedPressure = useAnimatedValue(stats.avg_pressure || 0);
    const animatedTemp = useAnimatedValue(stats.avg_temperature || 0);

    // Enhanced gradient bar chart
    const statsData = {
        labels: ['Flowrate', 'Pressure', 'Temperature'],
        datasets: [
            {
                label: 'Average Values',
                data: [stats.avg_flowrate, stats.avg_pressure, stats.avg_temperature],
                backgroundColor: (context) => {
                    const chart = context.chart;
                    const { ctx, chartArea } = chart;
                    if (!chartArea) return null;

                    const gradients = [
                        { start: '#3b82f6', end: '#06b6d4' },
                        { start: '#10b981', end: '#34d399' },
                        { start: '#f59e0b', end: '#fbbf24' },
                    ];

                    const gradient = ctx.createLinearGradient(0, chartArea.bottom, 0, chartArea.top);
                    const colors = gradients[context.dataIndex] || gradients[0];
                    gradient.addColorStop(0, colors.start);
                    gradient.addColorStop(1, colors.end);
                    return gradient;
                },
                borderRadius: 12,
                borderSkipped: false,
                barThickness: 60,
            },
        ],
    };

    const typeLabels = Object.keys(typeDistribution);
    const typeValues = Object.values(typeDistribution);

    const vibrantColors = [
        { bg: 'rgba(99, 102, 241, 0.85)', border: '#818cf8' },
        { bg: 'rgba(236, 72, 153, 0.85)', border: '#f472b6' },
        { bg: 'rgba(34, 211, 238, 0.85)', border: '#67e8f9' },
        { bg: 'rgba(251, 146, 60, 0.85)', border: '#fb923c' },
        { bg: 'rgba(163, 230, 53, 0.85)', border: '#a3e635' },
        { bg: 'rgba(232, 121, 249, 0.85)', border: '#e879f9' },
        { bg: 'rgba(74, 222, 128, 0.85)', border: '#4ade80' },
        { bg: 'rgba(248, 113, 113, 0.85)', border: '#f87171' },
    ];

    const typeData = {
        labels: typeLabels,
        datasets: [
            {
                data: typeValues,
                backgroundColor: vibrantColors.slice(0, typeLabels.length).map(c => c.bg),
                borderColor: vibrantColors.slice(0, typeLabels.length).map(c => c.border),
                borderWidth: 3,
                hoverOffset: 20,
                spacing: 4,
            },
        ],
    };

    const chartOptions = {
        responsive: true,
        maintainAspectRatio: false,
        animation: {
            duration: 1500,
            easing: 'easeOutQuart',
        },
        plugins: {
            legend: { display: false },
            tooltip: {
                backgroundColor: 'rgba(15, 23, 42, 0.95)',
                titleColor: '#f1f5f9',
                bodyColor: '#cbd5e1',
                borderColor: '#475569',
                borderWidth: 1,
                padding: 16,
                cornerRadius: 12,
                titleFont: { size: 14, weight: 'bold' },
                bodyFont: { size: 13 },
                displayColors: true,
                boxPadding: 6,
            }
        },
        scales: {
            x: {
                ticks: {
                    color: '#94a3b8',
                    font: { size: 13, weight: '600' }
                },
                grid: { display: false },
                border: { display: false }
            },
            y: {
                ticks: {
                    color: '#64748b',
                    font: { size: 11 },
                    padding: 10
                },
                grid: {
                    color: 'rgba(71, 85, 105, 0.2)',
                    drawBorder: false
                },
                border: { display: false }
            }
        }
    };

    const doughnutOptions = {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '65%',
        animation: {
            animateRotate: true,
            animateScale: true,
            duration: 1500,
            easing: 'easeOutQuart',
        },
        plugins: {
            legend: {
                position: 'right',
                labels: {
                    color: '#e2e8f0',
                    font: { size: 12, weight: '500' },
                    padding: 20,
                    usePointStyle: true,
                    pointStyle: 'rectRounded',
                }
            },
            tooltip: {
                backgroundColor: 'rgba(15, 23, 42, 0.95)',
                titleColor: '#f1f5f9',
                bodyColor: '#cbd5e1',
                padding: 16,
                cornerRadius: 12,
                callbacks: {
                    label: (context) => {
                        const total = context.dataset.data.reduce((a, b) => a + b, 0);
                        const percentage = ((context.raw / total) * 100).toFixed(1);
                        return ` ${context.label}: ${context.raw} (${percentage}%)`;
                    }
                }
            }
        }
    };

    return (
        <div className="space-y-8">
            {/* Animated Stats Cards */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                {/* Flowrate Card */}
                <div className="group relative overflow-hidden bg-gradient-to-br from-blue-600/20 via-blue-700/10 to-cyan-600/20 border border-blue-500/30 rounded-2xl p-6 transition-all duration-500 hover:scale-[1.02] hover:shadow-2xl hover:shadow-blue-500/20">
                    <div className="absolute inset-0 bg-gradient-to-r from-blue-500/10 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
                    <div className="absolute -right-8 -top-8 w-32 h-32 bg-blue-500/10 rounded-full blur-2xl group-hover:bg-blue-500/20 transition-all duration-500"></div>
                    <div className="relative">
                        <div className="flex items-center gap-3 mb-3">
                            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-500 to-cyan-500 flex items-center justify-center shadow-lg shadow-blue-500/30">
                                <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
                                </svg>
                            </div>
                            <p className="text-blue-400 text-sm font-semibold tracking-wide uppercase">Avg Flowrate</p>
                        </div>
                        <p className="text-4xl font-bold text-white tracking-tight">
                            {animatedFlowrate.toFixed(2)}
                            <span className="text-lg text-blue-400 ml-2">m³/h</span>
                        </p>
                    </div>
                </div>

                {/* Pressure Card */}
                <div className="group relative overflow-hidden bg-gradient-to-br from-emerald-600/20 via-emerald-700/10 to-teal-600/20 border border-emerald-500/30 rounded-2xl p-6 transition-all duration-500 hover:scale-[1.02] hover:shadow-2xl hover:shadow-emerald-500/20">
                    <div className="absolute inset-0 bg-gradient-to-r from-emerald-500/10 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
                    <div className="absolute -right-8 -top-8 w-32 h-32 bg-emerald-500/10 rounded-full blur-2xl group-hover:bg-emerald-500/20 transition-all duration-500"></div>
                    <div className="relative">
                        <div className="flex items-center gap-3 mb-3">
                            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-emerald-500 to-teal-500 flex items-center justify-center shadow-lg shadow-emerald-500/30">
                                <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                                </svg>
                            </div>
                            <p className="text-emerald-400 text-sm font-semibold tracking-wide uppercase">Avg Pressure</p>
                        </div>
                        <p className="text-4xl font-bold text-white tracking-tight">
                            {animatedPressure.toFixed(2)}
                            <span className="text-lg text-emerald-400 ml-2">bar</span>
                        </p>
                    </div>
                </div>

                {/* Temperature Card */}
                <div className="group relative overflow-hidden bg-gradient-to-br from-amber-600/20 via-orange-700/10 to-yellow-600/20 border border-amber-500/30 rounded-2xl p-6 transition-all duration-500 hover:scale-[1.02] hover:shadow-2xl hover:shadow-amber-500/20">
                    <div className="absolute inset-0 bg-gradient-to-r from-amber-500/10 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
                    <div className="absolute -right-8 -top-8 w-32 h-32 bg-amber-500/10 rounded-full blur-2xl group-hover:bg-amber-500/20 transition-all duration-500"></div>
                    <div className="relative">
                        <div className="flex items-center gap-3 mb-3">
                            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-amber-500 to-orange-500 flex items-center justify-center shadow-lg shadow-amber-500/30">
                                <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707" />
                                </svg>
                            </div>
                            <p className="text-amber-400 text-sm font-semibold tracking-wide uppercase">Avg Temperature</p>
                        </div>
                        <p className="text-4xl font-bold text-white tracking-tight">
                            {animatedTemp.toFixed(2)}
                            <span className="text-lg text-amber-400 ml-2">°C</span>
                        </p>
                    </div>
                </div>
            </div>

            {/* Charts Grid */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Bar Chart */}
                <div className="relative overflow-hidden bg-gradient-to-br from-slate-800/80 to-slate-900/80 backdrop-blur-xl rounded-2xl border border-slate-700/50 p-6 shadow-2xl">
                    <div className="absolute inset-0 bg-gradient-to-br from-blue-500/5 via-transparent to-purple-500/5"></div>
                    <div className="relative">
                        <div className="flex items-center justify-between mb-6">
                            <div>
                                <h3 className="text-xl font-bold text-white">Parameter Analysis</h3>
                                <p className="text-slate-400 text-sm mt-1">Average values comparison</p>
                            </div>
                            <div className="px-3 py-1.5 bg-blue-500/20 rounded-full">
                                <span className="text-blue-400 text-xs font-semibold">LIVE</span>
                            </div>
                        </div>
                        <div className="h-72">
                            <Bar data={statsData} options={chartOptions} />
                        </div>
                    </div>
                </div>

                {/* Doughnut Chart */}
                <div className="relative overflow-hidden bg-gradient-to-br from-slate-800/80 to-slate-900/80 backdrop-blur-xl rounded-2xl border border-slate-700/50 p-6 shadow-2xl">
                    <div className="absolute inset-0 bg-gradient-to-br from-purple-500/5 via-transparent to-pink-500/5"></div>
                    <div className="relative">
                        <div className="flex items-center justify-between mb-6">
                            <div>
                                <h3 className="text-xl font-bold text-white">Type Distribution</h3>
                                <p className="text-slate-400 text-sm mt-1">Equipment categories breakdown</p>
                            </div>
                            <div className="px-3 py-1.5 bg-purple-500/20 rounded-full">
                                <span className="text-purple-400 text-xs font-semibold">{typeLabels.length} TYPES</span>
                            </div>
                        </div>
                        <div className="h-72">
                            <Doughnut data={typeData} options={doughnutOptions} />
                        </div>
                    </div>
                </div>
            </div>

            {/* Mini Stats Row */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="bg-slate-800/50 backdrop-blur rounded-xl border border-slate-700/50 p-4 text-center">
                    <p className="text-3xl font-bold text-white">{data?.length || 0}</p>
                    <p className="text-slate-400 text-sm">Total Equipment</p>
                </div>
                <div className="bg-slate-800/50 backdrop-blur rounded-xl border border-slate-700/50 p-4 text-center">
                    <p className="text-3xl font-bold text-white">{typeLabels.length}</p>
                    <p className="text-slate-400 text-sm">Equipment Types</p>
                </div>
                <div className="bg-slate-800/50 backdrop-blur rounded-xl border border-slate-700/50 p-4 text-center">
                    <p className="text-3xl font-bold text-emerald-400">{Math.max(...typeValues || [0])}</p>
                    <p className="text-slate-400 text-sm">Most Common Type</p>
                </div>
                <div className="bg-slate-800/50 backdrop-blur rounded-xl border border-slate-700/50 p-4 text-center">
                    <p className="text-3xl font-bold text-blue-400">100%</p>
                    <p className="text-slate-400 text-sm">Data Coverage</p>
                </div>
            </div>
        </div>
    );
}

export default Dashboard;
