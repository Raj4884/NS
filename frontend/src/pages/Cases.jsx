import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import api from '../services/api';
import CaseDetailModal from '../components/CaseDetailModal';

// ChartJS removed from here (now in CaseDetailModal)

const Cases = () => {
    const [cases, setCases] = useState([]);
    // ... existing state ...
    const [loading, setLoading] = useState(true);
    const [page, setPage] = useState(1);
    const [statusFilter, setStatusFilter] = useState('');
    const [searchTerm, setSearchTerm] = useState('');
    const [selectedCase, setSelectedCase] = useState(null);
    const [showCreateModal, setShowCreateModal] = useState(false);
    const [formLoading, setFormLoading] = useState(false);
    const [formData, setFormData] = useState({
        case_number: '',
        case_type: 'Civil',
        title: '',
        description: '',
        filing_date: new Date().toISOString().split('T')[0],
        court_type: 'District Court',
        court_name: '',
        urgency: 'Medium',
        number_of_evidence: 0,
        hearing_count: 0,
        stage: 'Trial',
        social_sensitivity: 0,
        high_impact: false
    });

    // ... existing fetchCases and handlers ...
    const fetchCases = async (pageNum = 1, shouldAppend = false, status = '', search = '') => {
        try {
            setLoading(true);
            const token = localStorage.getItem('token');
            const params = new URLSearchParams();
            params.append('page', pageNum);
            params.append('per_page', 12);
            if (status) params.append('status', status);
            if (search) params.append('search', search);

            const { data } = await api.get(`/api/cases?${params.toString()}`, {
                headers: {
                    'Authorization': `Bearer ${token}`
                }
            });
            
            if (shouldAppend) {
                setCases(prev => [...prev, ...data]);
            } else {
                setCases(data);
            }
        } catch (err) {
            console.error("Fetch Cases Error:", err);
            setCases([]);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchCases(1, false, statusFilter, searchTerm);
    }, []);

    const handleSearchChange = (e) => {
        const val = e.target.value;
        setSearchTerm(val);
        setPage(1);
        fetchCases(1, false, statusFilter, val);
    };

    const handleStatusFilterChange = (status) => {
        setStatusFilter(status);
        setPage(1);
        fetchCases(1, false, status, searchTerm);
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setFormLoading(true);
        try {
            await api.post('/api/cases', formData);
            setShowCreateModal(false);
            fetchCases(1, false, statusFilter, searchTerm);
        } catch (err) {
            console.error("Create Error:", err);
        } finally {
            setFormLoading(false);
        }
    };

    // Chart Configuration moved to CaseDetailModal

    return (
        <div className="min-h-screen bg-[#0f172a] text-slate-200 font-inter pb-20">
            {/* ... Navigation and Table ... */}
            <div className="max-w-7xl mx-auto px-8 pt-12 pb-8">
                <div className="flex items-center justify-between mb-8">
                    <div>
                        <h1 className="text-4xl font-black text-white mb-2 flex items-center gap-3">
                            Judicial <span className="text-transparent bg-clip-text bg-gradient-to-r from-cream to-amber-200 italic font-serif">Case Prioritization</span>
                        </h1>
                        <p className="text-slate-400 text-sm font-medium flex items-center gap-2">
                             <span className="material-symbols-outlined text-amber-200 text-xs">auto_awesome</span>
                             AI-Augmented Ranking: Highest Priority Matters
                        </p>
                    </div>
                    <div className="flex items-center gap-4">
                        <button 
                            onClick={() => {
                                const csv = [
                                    ['Case ID', 'Title', 'Type', 'Priority', 'Score'],
                                    ...cases.map(c => [c.case_number, c.title, c.case_type, c.predicted_priority, c.priority_score])
                                ].map(e => e.join(",")).join("\n");
                                const blob = new Blob([csv], { type: 'text/csv' });
                                const url = window.URL.createObjectURL(blob);
                                const a = document.createElement('a');
                                a.setAttribute('href', url);
                                a.setAttribute('download', 'judicial_priority_docket.csv');
                                a.click();
                            }}
                            className="px-6 py-2.5 bg-white text-navy-deep font-bold rounded-lg text-xs uppercase tracking-widest hover:bg-cream transition-all flex items-center gap-2 shadow-xl shadow-white/5"
                        >
                            <span className="material-symbols-outlined text-sm">download</span> Export
                        </button>
                        <button 
                            onClick={() => setShowCreateModal(true)}
                            className="px-6 py-2.5 bg-gradient-to-r from-amber-200 to-cream text-navy-deep font-black rounded-lg text-xs uppercase tracking-widest hover:scale-105 active:scale-95 transition-all flex items-center gap-2 shadow-xl shadow-amber-200/20"
                        >
                            <span className="material-symbols-outlined text-sm">add</span> File New Case
                        </button>
                    </div>
                </div>

                <motion.div 
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="bg-slate-900/40 backdrop-blur-xl border border-slate-800 rounded-3xl overflow-hidden shadow-2xl"
                >
                    <div className="p-8 border-b border-slate-800 flex items-center justify-between">
                        <div className="flex items-center gap-6">
                            <div className="h-10 w-10 bg-primary/10 rounded-xl flex items-center justify-center border border-primary/20">
                                <span className="material-symbols-outlined text-primary">filter_list</span>
                            </div>
                            <h2 className="text-lg font-bold text-white tracking-tight">Master Priority Matrix</h2>
                        </div>
                        
                        <div className="flex items-center gap-4">
                            <div className="flex bg-slate-800/50 p-1 rounded-xl border border-slate-700">
                                {['', 'Pending', 'Processed'].map((status) => (
                                    <button 
                                        key={status}
                                        onClick={() => handleStatusFilterChange(status)}
                                        className={`px-5 py-2 rounded-lg text-[10px] font-black uppercase tracking-widest transition-all ${
                                            statusFilter === status 
                                            ? 'bg-amber-200 text-navy-deep shadow-lg shadow-amber-200/20' 
                                            : 'text-slate-400 hover:text-white'
                                        }`}
                                    >
                                        {status || 'All Cases'}
                                    </button>
                                ))}
                            </div>
                            <div className="relative w-72">
                                <span className="material-symbols-outlined absolute left-4 top-1/2 -translate-y-1/2 text-slate-500 text-sm">search</span>
                                <input 
                                    className="w-full bg-slate-800/30 border border-slate-700 rounded-xl pl-12 pr-4 py-2.5 text-xs text-white placeholder:text-slate-500 outline-none focus:ring-1 focus:ring-amber-200 transition-all font-medium" 
                                    placeholder="Search CNR, Title or Court..." 
                                    value={searchTerm}
                                    onChange={handleSearchChange}
                                />
                            </div>
                        </div>
                    </div>

                    <div className="overflow-x-auto">
                        <table className="w-full text-left">
                            <thead>
                                <tr className="text-[10px] uppercase tracking-[0.2em] text-slate-500 bg-slate-800/30 font-bold border-b border-slate-800">
                                    <th className="px-8 py-5">Case ID</th>
                                    <th className="px-8 py-5">Description</th>
                                    <th className="px-8 py-5 text-center">Evidence</th>
                                    <th className="px-8 py-5">Registration Date</th>
                                    <th className="px-8 py-5">Category</th>
                                    <th className="px-8 py-5">AI Priority</th>
                                    <th className="px-8 py-5 text-right">Action</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-800">
                                {loading && cases.length === 0 ? (
                                    <tr>
                                        <td colSpan="7" className="py-20 text-center">
                                            <div className="w-12 h-12 border-2 border-amber-200 border-t-transparent rounded-full animate-spin mx-auto mb-6"></div>
                                            <p className="text-[10px] font-black text-slate-500 tracking-[0.3em] uppercase animate-pulse">Synchronizing Judicial Dockets...</p>
                                        </td>
                                    </tr>
                                ) : (
                                    cases.map((c, idx) => (
                                        <tr 
                                            key={c.id} 
                                            onClick={() => setSelectedCase(c)}
                                            className="hover:bg-slate-800/40 transition-all cursor-pointer group"
                                        >
                                            <td className="px-8 py-6 text-xs font-mono font-bold text-amber-200">{c.case_number}</td>
                                            <td className="px-8 py-6">
                                                <p className="text-sm font-bold text-white group-hover:text-amber-200 transition-colors">{c.title}</p>
                                                <div className="flex items-center gap-2 mt-1.5">
                                                    <span className="text-[9px] font-black text-slate-500 uppercase tracking-widest">{c.court_type}</span>
                                                    <span className="text-slate-700">•</span>
                                                    <span className="text-[9px] font-medium text-slate-500 italic">{c.court_name}</span>
                                                </div>
                                            </td>
                                            <td className="px-8 py-6 text-center">
                                                <div className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full border ${c.number_of_evidence > 10 ? 'bg-amber-400/10 border-amber-400/30 text-amber-400' : 'bg-slate-800/30 border-slate-700 text-slate-500'}`}>
                                                    <span className="material-symbols-outlined text-xs">description</span>
                                                    <span className="text-[10px] font-black">{c.number_of_evidence || 0}</span>
                                                    {c.number_of_evidence > 10 && <span className="w-1 h-1 bg-amber-400 rounded-full animate-ping"></span>}
                                                </div>
                                            </td>
                                            <td className="px-8 py-6 text-xs text-slate-400 font-medium">
                                                {new Date(c.registration_date || c.filing_date).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' })}
                                            </td>
                                            <td className="px-8 py-6">
                                                <span className="text-[10px] font-black text-slate-500 uppercase tracking-widest border border-slate-800 px-2.5 py-1 rounded-md bg-slate-800/20">{c.case_type}</span>
                                            </td>
                                            <td className="px-8 py-6">
                                                <div className="flex items-center gap-3">
                                                    <div className="h-1.5 w-16 bg-slate-800 rounded-full overflow-hidden">
                                                        <motion.div 
                                                            initial={{ width: 0 }}
                                                            animate={{ width: `${Math.min(100, (c.priority_score || 0))}%` }}
                                                            className={`h-full ${c.predicted_priority === 'High' ? 'bg-red-500' : 'bg-primary'}`}
                                                        />
                                                    </div>
                                                    <span className={`text-[10px] font-black ${c.predicted_priority === 'High' ? 'text-red-500' : 'text-primary'}`}>
                                                        {Math.round(c.priority_score || 0)}%
                                                    </span>
                                                </div>
                                            </td>
                                            <td className="px-8 py-6 text-right">
                                                <button className="h-8 w-8 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white transition-all">
                                                    <span className="material-symbols-outlined text-sm">visibility</span>
                                                </button>
                                            </td>
                                        </tr>
                                    ))
                                )}
                            </tbody>
                        </table>
                    </div>

                    <div className="px-8 py-6 border-t border-slate-800 flex items-center justify-between bg-slate-900/20">
                        <p className="text-[10px] text-slate-600 font-bold tracking-[0.2em] uppercase italic">Master Judicial Index | High Definition AI Priority Ranking</p>
                        
                        <div className="flex items-center gap-2">
                            <button 
                                onClick={() => {
                                    const prev = Math.max(1, page - 1);
                                    if (prev !== page) { setPage(prev); fetchCases(prev, false, statusFilter, searchTerm); }
                                }}
                                disabled={page === 1}
                                className={`w-8 h-8 flex items-center justify-center rounded-lg border border-slate-800 transition-colors ${page === 1 ? 'opacity-20 cursor-not-allowed' : 'text-slate-400 hover:text-amber-200 hover:border-amber-200/30'}`}
                            >
                                <span className="material-symbols-outlined text-sm">chevron_left</span>
                            </button>
                            
                            {[...Array(5)].map((_, i) => {
                                const pageNum = Math.max(1, page - 2) + i;
                                if (pageNum < 1) return null;
                                return (
                                    <button 
                                        key={pageNum}
                                        onClick={() => { setPage(pageNum); fetchCases(pageNum, false, statusFilter, searchTerm); }}
                                        className={`w-8 h-8 flex items-center justify-center rounded-lg border transition-all text-[10px] font-bold ${page === pageNum ? 'bg-amber-200 border-amber-200 text-navy-deep shadow-lg shadow-amber-200/20' : 'border-slate-800 text-slate-500 hover:border-slate-600 hover:text-white'}`}
                                    >
                                        {pageNum}
                                    </button>
                                );
                            })}

                            <button 
                                onClick={() => {
                                    const next = page + 1;
                                    setPage(next);
                                    fetchCases(next, false, statusFilter, searchTerm);
                                }}
                                className="w-8 h-8 flex items-center justify-center rounded-lg border border-slate-800 text-slate-400 hover:text-amber-200 hover:border-amber-200/30 transition-colors"
                            >
                                <span className="material-symbols-outlined text-sm">chevron_right</span>
                            </button>
                        </div>
                    </div>
                </motion.div>
            </div>

            {/* New Case Modal */}
            <AnimatePresence>
                {showCreateModal && (
                    <motion.div 
                        initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                        className="fixed inset-0 z-[110] flex items-center justify-center p-6 bg-slate-950/90 backdrop-blur-md"
                    >
                        <motion.div 
                            initial={{ scale: 0.9, y: 20 }} animate={{ scale: 1, y: 0 }}
                            className="bg-slate-900 border border-slate-800 w-full max-w-2xl rounded-3xl overflow-hidden p-10 shadow-2xl"
                        >
                            <h3 className="text-2xl font-black text-white mb-6 uppercase tracking-tight">Manual Docket Entry</h3>
                            <form onSubmit={handleSubmit} className="space-y-4">
                                <div className="grid grid-cols-2 gap-4">
                                    <input placeholder="CNR / Case Number" className="bg-slate-800 border-slate-700 p-3 rounded-xl text-white outline-none w-full" onChange={e => setFormData({...formData, case_number: e.target.value})} required/>
                                    <input placeholder="Short Title" className="bg-slate-800 border-slate-700 p-3 rounded-xl text-white outline-none w-full" onChange={e => setFormData({...formData, title: e.target.value})} required/>
                                </div>
                                <select className="bg-slate-800 border-slate-700 p-3 rounded-xl text-white outline-none w-full" onChange={e => setFormData({...formData, case_type: e.target.value})}>
                                    <option>Criminal</option><option>Civil</option><option>Writ</option><option>Bail</option>
                                </select>
                                <textarea placeholder="Matter Description & Facts" className="bg-slate-800 border-slate-700 p-3 rounded-xl text-white outline-none w-full h-32" onChange={e => setFormData({...formData, description: e.target.value})} required/>
                                <div className="flex justify-end gap-3 pt-6">
                                    <button type="button" onClick={() => setShowCreateModal(false)} className="px-6 py-3 text-slate-400 font-bold uppercase text-[10px]">Cancel</button>
                                    <button type="submit" disabled={formLoading} className="px-10 py-3 bg-amber-200 text-navy-deep font-black rounded-xl uppercase text-[10px]">
                                        {formLoading ? 'Indexing...' : 'Analyze & Prioritize'}
                                    </button>
                                </div>
                            </form>
                        </motion.div>
                    </motion.div>
                )}
            </AnimatePresence>

            {/* Reasoning Modal */}
            <CaseDetailModal selectedCase={selectedCase} setSelectedCase={setSelectedCase} />
        </div>
    );
};

export default Cases;
