import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Bar } from 'react-chartjs-2';

// Register ChartJS
ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
);

const CaseDetailModal = ({ selectedCase, setSelectedCase }) => {
    if (!selectedCase) return null;

    const getChartData = (c) => ({
        labels: ['Evidence', 'Hearings', 'Pending Days'],
        datasets: [
            {
                label: 'Case Metrics',
                data: [c.number_of_evidence || 0, c.hearing_count || 0, c.pending_days || 0],
                backgroundColor: [
                    'rgba(251, 191, 36, 0.6)', 
                    'rgba(59, 130, 246, 0.6)', 
                    'rgba(239, 68, 68, 0.6)'
                ],
                borderColor: [
                    'rgba(251, 191, 36, 1)', 
                    'rgba(59, 130, 246, 1)', 
                    'rgba(239, 68, 68, 1)'
                ],
                borderWidth: 1,
            },
        ],
    });

    const chartOptions = {
        responsive: true,
        plugins: {
            legend: {
                display: false,
            },
            title: {
                display: false,
            },
        },
        scales: {
            y: {
                beginAtZero: true,
                grid: {
                    color: 'rgba(255, 255, 255, 0.05)',
                },
                ticks: {
                    color: '#64748b',
                }
            },
            x: {
                grid: {
                    display: false,
                },
                ticks: {
                    color: '#94a3b8',
                    font: {
                        family: 'Inter',
                        weight: 'bold',
                        size: 10
                    }
                }
            }
        },
    };

    return (
        <AnimatePresence>
            {selectedCase && (
                <motion.div 
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    className="fixed inset-0 z-[100] flex items-center justify-center p-6 bg-slate-950/90 backdrop-blur-md"
                    onClick={() => setSelectedCase(null)}
                >
                    <motion.div 
                        initial={{ scale: 0.9, opacity: 0, y: 40 }}
                        animate={{ scale: 1, opacity: 1, y: 0 }}
                        exit={{ scale: 0.9, opacity: 0, y: 40 }}
                        className="bg-[#0f172a] border border-slate-800 w-full max-w-5xl h-[85vh] rounded-[2.5rem] overflow-hidden shadow-[0_0_100px_rgba(0,0,0,0.5)] flex flex-col"
                        onClick={e => e.stopPropagation()}
                    >
                        <div className="p-10 border-b border-slate-800 bg-slate-900/50 flex items-center justify-between">
                            <div className="flex-1">
                                <div className="flex items-center gap-4 mb-4">
                                    <span className={`px-4 py-1.5 rounded-full text-[11px] font-black uppercase tracking-[0.2em] shadow-lg ${selectedCase.predicted_priority === 'High' ? 'bg-red-500/20 text-red-500 border border-red-500/30' : 'bg-primary/20 text-primary border border-primary/30'}`}>
                                        {selectedCase.predicted_priority} Priority Analysis
                                    </span>
                                    <div className="h-px w-12 bg-slate-800"></div>
                                    <span className="text-slate-500 text-[10px] font-mono tracking-widest">{selectedCase.case_number}</span>
                                </div>
                                <h3 className="text-4xl font-black text-white leading-none tracking-tight">Matter: <span className="text-transparent bg-clip-text bg-gradient-to-r from-white to-slate-500">{selectedCase.title}</span></h3>
                            </div>
                            <button onClick={() => setSelectedCase(null)} className="h-12 w-12 rounded-2xl bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white transition-all flex items-center justify-center border border-slate-700">
                                <span className="material-symbols-outlined">close</span>
                            </button>
                        </div>

                        <div className="flex-1 overflow-y-auto p-10 custom-scrollbar">
                            <div className="grid grid-cols-12 gap-10">
                                {/* Left Content - Rationale and Details */}
                                <div className="col-span-12 lg:col-span-7 space-y-10">
                                    <div className="p-8 bg-slate-900/40 border border-slate-800 rounded-[2rem] relative overflow-hidden group">
                                        <div className="absolute top-0 right-0 p-8 opacity-5 group-hover:opacity-10 transition-opacity">
                                            <span className="material-symbols-outlined text-8xl">balance</span>
                                        </div>
                                        <div className="flex items-center gap-4 mb-6 relative z-10">
                                            <div className="h-10 w-10 bg-amber-200/10 rounded-xl flex items-center justify-center border border-amber-200/20">
                                                <span className="material-symbols-outlined text-amber-200">psychology</span>
                                            </div>
                                            <h4 className="text-base font-black text-white uppercase tracking-[0.2em]">Judicial Rationale</h4>
                                        </div>
                                        <p className="text-slate-300 text-lg leading-relaxed font-serif italic relative z-10 antialiased">
                                            "{selectedCase.rationale || selectedCase.priority_reasoning}"
                                        </p>
                                    </div>

                                     <div className="grid grid-cols-2 gap-6">
                                        <div className="p-6 bg-slate-900/40 border border-slate-800 rounded-2xl flex items-center gap-5">
                                            <div className="h-12 w-12 bg-slate-800 rounded-xl flex items-center justify-center text-slate-400">
                                                <span className="material-symbols-outlined">account_balance</span>
                                            </div>
                                            <div>
                                                <p className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-1">Court Jurisdiction</p>
                                                <p className="text-sm font-bold text-white">{selectedCase.court_name}</p>
                                            </div>
                                        </div>
                                        <div className="p-6 bg-slate-900/40 border border-slate-800 rounded-2xl flex items-center gap-5">
                                            <div className="h-12 w-12 bg-slate-800 rounded-xl flex items-center justify-center text-slate-400">
                                                <span className="material-symbols-outlined">event</span>
                                            </div>
                                            <div>
                                                <p className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-1">Registration Date</p>
                                                <p className="text-sm font-bold text-white">
                                                    {new Date(selectedCase.registration_date || selectedCase.filing_date).toLocaleDateString('en-IN', { day: '2-digit', month: 'long', year: 'numeric' })}
                                                </p>
                                            </div>
                                        </div>
                                    </div>

                                    {selectedCase.how_it_affects && (
                                        <motion.div 
                                            initial={{ opacity: 0, x: -20 }}
                                            animate={{ opacity: 1, x: 0 }}
                                            className="p-8 bg-gradient-to-br from-primary/10 to-transparent border border-primary/20 rounded-[2rem] relative overflow-hidden group shadow-2xl shadow-primary/5"
                                        >
                                            <div className="absolute top-0 right-0 p-6 opacity-10">
                                                <span className="material-symbols-outlined text-4xl text-primary">hub</span>
                                            </div>
                                            <div className="flex items-center gap-4 mb-4">
                                                <div className="h-8 w-8 bg-primary/20 rounded-lg flex items-center justify-center border border-primary/30">
                                                    <span className="material-symbols-outlined text-primary text-sm">auto_awesome</span>
                                                </div>
                                                <h4 className="text-[11px] font-black text-primary uppercase tracking-[0.2em]">Contextual Statutory Influence</h4>
                                            </div>
                                            <p className="text-slate-200 text-base leading-relaxed font-serif italic antialiased">
                                                "{selectedCase.how_it_affects}"
                                            </p>
                                        </motion.div>
                                    )}
                                </div>

                                {/* Right Content - Analytics */}
                                <div className="col-span-12 lg:col-span-5 space-y-8">
                                    <div className="p-8 bg-slate-900/40 border border-slate-800 rounded-[2rem] h-full flex flex-col">
                                        <div className="flex items-center justify-between mb-8">
                                            <div className="flex items-center gap-4">
                                                <div className="h-10 w-10 bg-blue-500/10 rounded-xl flex items-center justify-center border border-blue-500/20">
                                                    <span className="material-symbols-outlined text-blue-400">insights</span>
                                                </div>
                                                <h4 className="text-base font-black text-white uppercase tracking-[0.2em]">Case Analytics</h4>
                                            </div>
                                        </div>
                                        
                                        <div className="flex-1 flex items-center justify-center">
                                            <Bar data={getChartData(selectedCase)} options={chartOptions} />
                                        </div>

                                        <div className="grid grid-cols-3 gap-4 mt-8 pt-8 border-t border-slate-800">
                                            <div className="text-center">
                                                <p className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-1">Evidence</p>
                                                <p className="text-xl font-black text-amber-200">{selectedCase.number_of_evidence || 0}</p>
                                            </div>
                                            <div className="text-center border-x border-slate-800 px-4">
                                                <p className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-1">Hearings</p>
                                                <p className="text-xl font-black text-blue-400">{selectedCase.hearing_count || 0}</p>
                                            </div>
                                            <div className="text-center">
                                                <p className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-1">Days</p>
                                                <p className="text-xl font-black text-red-400">{selectedCase.pending_days || 0}</p>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </motion.div>
                </motion.div>
            )}
        </AnimatePresence>
    );
};

export default CaseDetailModal;
