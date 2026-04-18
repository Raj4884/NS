import { motion, AnimatePresence } from 'framer-motion';
import { useState } from 'react';
import { ChevronDown, ExternalLink, Info, Zap, Gavel, Shield, Layers } from 'lucide-react';

const LawImpactModal = ({ selectedLaw, setSelectedLaw, setSelectedCase }) => {
    const user = JSON.parse(localStorage.getItem('user'));
    const [expandedCaseId, setExpandedCaseId] = useState(null);
    
    if (!selectedLaw) return null;

    const toggleCaseExpansion = (caseId) => {
        setExpandedCaseId(expandedCaseId === caseId ? null : caseId);
    };

    return (
        <AnimatePresence>
            <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 md:p-6">
                <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    onClick={() => setSelectedLaw(null)}
                    className="fixed inset-0 bg-navy-deep/80 backdrop-blur-md"
                />
                <motion.div
                    initial={{ scale: 0.9, opacity: 0, y: 30 }}
                    animate={{ scale: 1, opacity: 1, y: 0 }}
                    exit={{ scale: 0.9, opacity: 0, y: 30 }}
                    className="bg-white dark:bg-slate-950 rounded-[2rem] max-w-5xl w-full max-h-[92vh] shadow-[0_32px_128px_-32px_rgba(0,0,0,0.5)] overflow-hidden relative z-10 border border-white/10 flex flex-col"
                >
                    {/* Header with Visual Polish */}
                    <div className="p-8 bg-gradient-to-br from-navy-deep to-slate-900 text-white relative flex-shrink-0">
                        <div className="absolute top-0 right-0 w-96 h-96 bg-primary/20 blur-[100px] rounded-full -mr-48 -mt-48 animate-pulse"></div>
                        <div className="flex justify-between items-start relative z-10">
                            <div className="flex-grow">
                                <div className="flex items-center gap-3 mb-4">
                                    <div className="bg-primary/20 p-2 rounded-xl backdrop-blur-sm border border-primary/20">
                                        <Gavel className="text-primary w-5 h-5" />
                                    </div>
                                    <span className="text-[11px] font-bold uppercase tracking-[0.4em] text-primary/80">Statutory Intelligence Hub</span>
                                </div>
                                <h2 className="font-serif text-4xl font-bold tracking-tight mb-3 selection:bg-primary selection:text-white">{selectedLaw.title}</h2>
                                <div className="flex items-center gap-5">
                                    <span className="text-white/60 text-[10px] font-black uppercase tracking-widest px-3 py-1 bg-white/5 rounded-full border border-white/10">Ref: {selectedLaw.id?.slice(-6).toUpperCase() || 'NEW-ACT'}</span>
                                    <span className="text-emerald-400 text-[10px] font-black uppercase tracking-widest flex items-center gap-2">
                                        <div className="w-2 h-2 bg-emerald-500 rounded-full animate-ping"></div>
                                        Active Impact Scan
                                    </span>
                                </div>
                            </div>
                            <button 
                                onClick={() => setSelectedLaw(null)} 
                                className="p-3 hover:bg-white/10 rounded-2xl transition-all text-white/40 hover:text-white"
                            >
                                <span className="material-symbols-outlined text-2xl">close</span>
                            </button>
                        </div>
                    </div>

                    {/* Content Body */}
                    <div className="p-8 md:p-12 space-y-12 overflow-y-auto custom-scrollbar flex-grow bg-slate-50/30 dark:bg-slate-900/40">
                        
                        {/* Section 1: Simple Language Summary */}
                        <section className="space-y-6">
                            <div className="flex items-center gap-4">
                                <div className="h-[1px] flex-grow bg-slate-200 dark:bg-slate-800"></div>
                                <h3 className="text-[10px] font-black text-slate-400 uppercase tracking-[0.4em]">01. Plain English Synthesis</h3>
                                <div className="h-[1px] w-12 bg-slate-200 dark:bg-slate-800"></div>
                            </div>
                            
                            <div className="bg-white dark:bg-slate-900 p-8 md:p-10 rounded-[2rem] border border-slate-200 dark:border-slate-800 shadow-xl shadow-slate-200/50 dark:shadow-none relative group hover:border-primary/50 transition-all duration-500 overflow-hidden">
                                <div className="absolute top-0 right-0 p-6 opacity-[0.03] text-[10rem] font-serif pointer-events-none select-none">"</div>
                                <div className="relative z-10">
                                    <div className="flex items-center gap-3 mb-6">
                                        <div className="bg-emerald-500/10 p-2 rounded-lg">
                                            <Info className="text-emerald-500 w-4 h-4" />
                                        </div>
                                        <h4 className="text-xs font-black text-navy-deep dark:text-white uppercase tracking-widest">Understand This Law</h4>
                                    </div>
                                    <p className="text-lg md:text-xl text-slate-700 dark:text-slate-300 leading-relaxed font-serif italic selection:bg-emerald-100 dark:selection:bg-emerald-900/30">
                                        {selectedLaw.citizen_summary || selectedLaw.description}
                                    </p>
                                    
                                    {selectedLaw.lawyer_summary && user?.role === 'lawyer' && (
                                        <div className="mt-8 pt-8 border-t border-slate-100 dark:border-slate-800">
                                            <h4 className="text-[9px] font-black text-primary uppercase tracking-widest mb-3">Legal Translation</h4>
                                            <p className="text-sm text-slate-500 dark:text-slate-400 leading-relaxed">
                                                {selectedLaw.lawyer_summary}
                                            </p>
                                        </div>
                                    )}
                                </div>
                            </div>
                        </section>

                        {/* Section 2: Case Impact Breakdown */}
                        <section className="space-y-6">
                            <div className="flex justify-between items-center px-2">
                                <div className="flex items-center gap-4 flex-grow">
                                    <div className="h-[1px] flex-grow bg-slate-200 dark:bg-slate-800"></div>
                                    <h3 className="text-[10px] font-black text-slate-400 uppercase tracking-[0.4em]">02. Case Correlation Vectors</h3>
                                    <div className="h-[1px] w-12 bg-slate-200 dark:bg-slate-800"></div>
                                </div>
                                <div className="ml-4 bg-primary text-white text-[10px] font-black px-4 py-2 rounded-full uppercase tracking-tighter shadow-lg shadow-primary/20">
                                    {selectedLaw.affecting_cases?.length || 0} Affected Matters
                                </div>
                            </div>

                            <div className="grid gap-5">
                                {selectedLaw.affecting_cases?.length > 0 ? (
                                    selectedLaw.affecting_cases.map(caseItem => (
                                        <div 
                                            key={caseItem.id}
                                            className={`rounded-3xl border transition-all duration-500 overflow-hidden ${
                                                expandedCaseId === caseItem.id 
                                                ? 'bg-white dark:bg-slate-900 border-primary shadow-2xl shadow-primary/10' 
                                                : 'bg-white/50 dark:bg-slate-900/50 border-slate-100 dark:border-slate-800 hover:border-slate-300 dark:hover:border-slate-700'
                                            }`}
                                        >
                                            {/* Summary Row */}
                                            <div 
                                                onClick={() => toggleCaseExpansion(caseItem.id)}
                                                className="p-6 cursor-pointer flex flex-col md:flex-row items-start md:items-center justify-between gap-6"
                                            >
                                                <div className="flex items-center gap-5">
                                                    <div className={`p-4 rounded-2xl transition-colors ${expandedCaseId === caseItem.id ? 'bg-primary text-white' : 'bg-slate-100 dark:bg-slate-800 text-slate-400'}`}>
                                                        <Layers className="w-6 h-6" />
                                                    </div>
                                                    <div>
                                                        <div className="flex items-center gap-3 mb-1">
                                                            <span className="text-[10px] font-bold text-primary px-2 py-0.5 bg-primary/10 rounded uppercase tracking-tighter">
                                                                {caseItem.case_number}
                                                            </span>
                                                            <span className="text-[10px] font-bold text-slate-400 uppercase">Priority: {caseItem.priority || 'Medium'}</span>
                                                        </div>
                                                        <h5 className="font-bold text-navy-deep dark:text-white group-hover:text-primary transition-colors">
                                                            {caseItem.title}
                                                        </h5>
                                                    </div>
                                                </div>
                                                <div className="flex items-center gap-3 w-full md:w-auto">
                                                    <button className="flex-grow md:flex-none px-5 py-2.5 bg-slate-50 dark:bg-slate-800 text-[10px] font-black uppercase tracking-widest text-slate-600 dark:text-slate-300 rounded-xl hover:bg-primary hover:text-white transition-all flex items-center justify-center gap-2">
                                                        {expandedCaseId === caseItem.id ? 'Hide Impact' : 'Review Impact'}
                                                        <ChevronDown className={`w-3 h-3 transition-transform duration-500 ${expandedCaseId === caseItem.id ? 'rotate-180' : ''}`} />
                                                    </button>
                                                </div>
                                            </div>

                                            {/* Expansion Section */}
                                            <AnimatePresence>
                                                {expandedCaseId === caseItem.id && (
                                                    <motion.div
                                                        initial={{ height: 0, opacity: 0 }}
                                                        animate={{ height: 'auto', opacity: 1 }}
                                                        exit={{ height: 0, opacity: 0 }}
                                                        transition={{ duration: 0.4, ease: [0.16, 1, 0.3, 1] }}
                                                    >
                                                        <div className="px-6 pb-6 border-t border-slate-50 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/20">
                                                            <div className="pt-8 grid md:grid-cols-[1fr_auto] gap-8 items-end">
                                                                <div className="space-y-4">
                                                                    <div className="flex items-center gap-2">
                                                                        <Zap className="text-primary w-4 h-4" />
                                                                        <span className="text-[9px] font-black text-primary uppercase tracking-[0.2em]">Impact Reasoning</span>
                                                                    </div>
                                                                    <p className="text-sm text-slate-700 dark:text-slate-300 leading-relaxed font-serif italic">
                                                                        "{caseItem.how_it_affects || 'Computational analysis highlights this statute as a primary legal framework governing the case merits.'}"
                                                                    </p>
                                                                </div>
                                                                <button 
                                                                    onClick={(e) => {
                                                                        e.stopPropagation();
                                                                        if (setSelectedCase) setSelectedCase(caseItem);
                                                                    }}
                                                                    className="px-6 py-3 bg-navy-deep text-white rounded-xl text-[10px] font-black uppercase tracking-widest hover:bg-primary transition-all flex items-center gap-2 shadow-xl shadow-navy-deep/20"
                                                                >
                                                                    View Full Records
                                                                    <ExternalLink className="w-3 h-3" />
                                                                </button>
                                                            </div>
                                                        </div>
                                                    </motion.div>
                                                )}
                                            </AnimatePresence>
                                        </div>
                                    ))
                                ) : (
                                    <div className="text-center py-12 space-y-4">
                                        <div className="bg-slate-100 dark:bg-slate-800 w-16 h-16 rounded-full flex items-center justify-center mx-auto">
                                            <Shield className="text-slate-400 w-8 h-8" />
                                        </div>
                                        <p className="text-slate-500 font-bold text-sm tracking-tight uppercase">No High-Confidence Impacts Detected</p>
                                    </div>
                                )}
                            </div>
                        </section>
                    </div>

                    {/* Footer */}
                    <div className="p-8 bg-white dark:bg-slate-950 border-t border-slate-100 dark:border-slate-800 flex justify-end flex-shrink-0">
                        <button 
                            onClick={() => setSelectedLaw(null)} 
                            className="px-10 py-4 bg-navy-deep text-white rounded-2xl font-black text-[10px] uppercase tracking-[0.2em] hover:bg-primary transition-all shadow-[0_20px_40px_-10px_rgba(30,41,59,0.3)] flex items-center gap-3"
                        >
                            Complete Review
                        </button>
                    </div>
                </motion.div>
            </div>
        </AnimatePresence>
    );
};

export default LawImpactModal;
