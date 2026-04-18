import { useEffect, useState } from 'react';
import api from '../services/api';
import { useNavigate } from 'react-router-dom';
import { BookOpen, Book, FileSearch, ArrowRight, Zap, Target, Database, Bell, ExternalLink, Info, Gavel, ShieldCheck } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import CaseDetailModal from '../components/CaseDetailModal';
import LawImpactModal from '../components/LawImpactModal';

const Laws = () => {
    const navigate = useNavigate();
    const [laws, setLaws] = useState([]);
    const [selectedLaw, setSelectedLaw] = useState(null);
    const [selectedCase, setSelectedCase] = useState(null);
    const [emailLoading, setEmailLoading] = useState(false);
    const user = JSON.parse(localStorage.getItem('user'));

    useEffect(() => {
        const fetchLaws = async () => {
            try {
                const config = {};
                const token = localStorage.getItem('token');
                if (token) config.headers = { Authorization: `Bearer ${token}` };
                
                const { data } = await api.get('/api/laws', config);
                setLaws(data || []);
            } catch (err) {
                console.error("Error fetching statutes:", err);
                setLaws([]);
            }
        };
        fetchLaws();
    }, []);

    const handleEmailReport = async (lawId) => {
        try {
            setEmailLoading(true);
            const config = { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } };
            await api.post(`/api/laws/${lawId}/email`, {}, config);
            alert("✅ Judicial report dispatched to your verified email.");
        } catch (err) {
            console.error(err);
            alert("❌ Dispatch failed. Please verify your connection.");
        } finally {
            setEmailLoading(false);
        }
    };

    const containerVariants = {
        hidden: { opacity: 0 },
        visible: { opacity: 1, transition: { staggerChildren: 0.1 } }
    };

    const itemVariants = {
        hidden: { y: 20, opacity: 0 },
        visible: { y: 0, opacity: 1 }
    };

    return (
        <motion.div
            initial="hidden"
            animate="visible"
            variants={containerVariants}
            className="flex flex-col gap-8"
        >
            <header className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6 px-2">
                <motion.div variants={itemVariants}>
                    <h1 className="font-serif text-3xl font-bold text-navy-deep dark:text-white">
                        Judicary <span className="text-primary italic">Law Impact Analysis</span>
                    </h1>
                    <p className="text-slate-500 mt-1 text-sm italic flex items-center gap-2">
                        <span className="material-symbols-outlined text-primary text-sm">history_edu</span>
                        Law Impact Intelligence Dashboard
                    </p>
                </motion.div>
                <motion.div variants={itemVariants} className="flex gap-4">
                    <div className="bg-white dark:bg-slate-900 px-4 py-2 rounded-lg flex items-center gap-3 border border-slate-200 dark:border-slate-800 shadow-sm">
                        <span className="material-symbols-outlined text-slate-400 text-sm">database</span>
                        <span className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Act Sync: 100%</span>
                    </div>
                </motion.div>
            </header>

            <motion.div variants={itemVariants} className="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 shadow-xl overflow-hidden">
                <div className="px-8 py-6 border-b border-slate-100 dark:border-slate-800 bg-cream/30 flex flex-col md:flex-row justify-between items-center gap-6">
                    <div className="flex items-center gap-4">
                        <div className="bg-navy-deep p-2 rounded-lg">
                            <span className="material-symbols-outlined text-primary text-2xl">gavel</span>
                        </div>
                        <h3 className="font-serif text-lg font-bold text-navy-deep dark:text-white">
                            Active Statutory Monitor
                        </h3>
                    </div>
                </div>

                <div className="overflow-x-auto overflow-y-hidden custom-scrollbar">
                    <table className="w-full text-left border-collapse">
                        <thead>
                            <tr className="text-[10px] uppercase tracking-[0.2em] text-slate-500 bg-slate-50 dark:bg-slate-800/50 font-bold">
                                <th className="px-8 py-5 border-b border-slate-100 dark:border-slate-800">Enactment Title</th>
                                <th className="px-8 py-5 border-b border-slate-100 dark:border-slate-800">Category</th>
                                <th className="px-8 py-5 border-b border-slate-100 dark:border-slate-800 text-center">Affected Cases</th>
                                <th className="px-8 py-5 border-b border-slate-100 dark:border-slate-800">Legal Source</th>
                                <th className="px-8 py-5 border-b border-slate-100 dark:border-slate-800 text-right">Action</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                            {laws.map((l, idx) => (
                                <tr
                                    key={l.id}
                                    onClick={async () => {
                                        try {
                                            const { data } = await api.get(`/api/laws/${l.id}`, {
                                                headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
                                            });
                                            setSelectedLaw(data);
                                        } catch (err) {
                                            console.error(err);
                                            setSelectedLaw(l); // Fallback to list data
                                        }
                                    }}
                                    className={`hover:bg-cream/40 dark:hover:bg-slate-800/40 transition-all duration-300 cursor-pointer group ${idx % 2 === 1 ? 'bg-cream/20 dark:bg-slate-800/10' : ''}`}
                                >
                                    <td className="px-8 py-6">
                                        <div className="flex items-center gap-5">
                                            <div className="bg-primary/10 p-3 rounded-xl text-primary group-hover:bg-primary group-hover:text-white transition-all shadow-sm group-hover:shadow-primary/30">
                                                <Book size={20} />
                                            </div>
                                            <div>
                                                <p className="font-bold text-slate-900 dark:text-slate-100 text-sm group-hover:text-primary transition-colors">{l.title}</p>
                                                <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest mt-1 italic flex items-center gap-1">
                                                    <ShieldCheck size={10} className="text-emerald-500" /> Section 4A Compliance Check
                                                </p>
                                            </div>
                                        </div>
                                    </td>
                                    <td className="px-8 py-6">
                                        <span className="text-[10px] font-bold bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 px-3 py-1.5 rounded-lg uppercase tracking-widest border border-slate-200 dark:border-slate-700">
                                            {l.category}
                                        </span>
                                    </td>
                                    <td className="px-8 py-6 text-center">
                                        <div className="flex flex-col items-center">
                                            <span className="text-sm font-black text-primary bg-primary/5 px-4 py-1.5 rounded-full border border-primary/10 shadow-sm">
                                                {l.affected_count || 0}
                                            </span>
                                            <span className="text-[8px] font-bold text-slate-400 uppercase tracking-tighter mt-1.5">Pending Matters</span>
                                        </div>
                                    </td>
                                    <td className="px-8 py-6">
                                        <div className="flex flex-col gap-0.5">
                                            <span className="text-xs font-bold text-slate-800 dark:text-slate-200">{l.scraped_source || 'Government Gazette'}</span>
                                            <span className="text-[9px] font-bold text-slate-400 uppercase tracking-widest flex items-center gap-1 italic">
                                                <div className="w-1 h-1 bg-emerald-500 rounded-full"></div> Verified Repository
                                            </span>
                                        </div>
                                    </td>
                                    <td className="px-8 py-6 text-right">
                                        <button className="text-primary font-bold text-[10px] uppercase tracking-widest flex items-center gap-2 ml-auto bg-primary/10 px-5 py-2.5 rounded-xl group-hover:bg-primary group-hover:text-white transition-all border border-primary/20 hover:shadow-xl hover:shadow-primary/20">
                                            Impact Detail <ArrowRight size={14} className="group-hover:translate-x-1 transition-transform" />
                                        </button>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </motion.div>

            <LawImpactModal 
                selectedLaw={selectedLaw} 
                setSelectedLaw={setSelectedLaw} 
                setSelectedCase={setSelectedCase}
            />
            
            <CaseDetailModal 
                selectedCase={selectedCase} 
                setSelectedCase={setSelectedCase} 
            />
        </motion.div>
    );
};

export default Laws;
