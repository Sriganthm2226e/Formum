import React from 'react';
import { motion } from 'framer-motion';
import {
    TrendingUp,
    Users,
    BarChart,
    Zap,
    Globe,
    Search,
    Target,
    ChevronRight,
    ShieldCheck
} from 'lucide-react';
import {
    AreaChart,
    Area,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer
} from 'recharts';

const data = [
    { name: 'Jan', value: 400 },
    { name: 'Feb', value: 300 },
    { name: 'Mar', value: 600 },
    { name: 'Apr', value: 800 },
    { name: 'May', value: 700 },
    { name: 'Jun', value: 1100 },
    { name: 'Jul', value: 1560 },
];

const KPICard = ({ title, value, percentage, icon: Icon, color }) => (
    <motion.div
        whileHover={{ y: -5, scale: 1.02 }}
        className="bg-white/5 backdrop-blur-md border border-white/10 p-6 rounded-2xl relative overflow-hidden group"
    >
        <div className={`absolute top-0 right-0 w-24 h-24 bg-${color}/10 blur-3xl -mr-12 -mt-12 transition-all group-hover:bg-${color}/20`} />
        <div className="flex items-start justify-between mb-4">
            <div className={`p-3 rounded-xl bg-${color}/10 border border-${color}/20`}>
                <Icon className={`w-6 h-6 text-${color}`} />
            </div>
            <div className="flex items-center gap-1 text-cyber-lime text-xs font-bold leading-none">
                <TrendingUp className="w-3 h-3" />
                {percentage}%
            </div>
        </div>
        <div className="space-y-1">
            <h3 className="text-slate-400 text-xs font-bold uppercase tracking-widest">{title}</h3>
            <div className="text-3xl font-black text-white tracking-tighter">{value}</div>
        </div>
    </motion.div>
);

const Presentation = ({ onBack }) => {
    return (
        <div className="fixed inset-0 z-[100] bg-cyber-darker text-slate-100 overflow-y-auto selection:bg-cyber-blue selection:text-cyber-darker">
            {/* Cinematic Background */}
            <div className="fixed inset-0 pointer-events-none">
                <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_right,rgba(0,163,255,0.1),transparent_50%)]" />
                <div className="absolute inset-0 bg-[radial-gradient(circle_at_bottom_left,rgba(139,92,246,0.1),transparent_50%)]" />

                {/* Animated Nodes Mockup */}
                <div className="absolute inset-0 opacity-20">
                    <svg width="100%" height="100%" className="animate-pulse-slow">
                        <defs>
                            <pattern id="grid" width="100" height="100" patternUnits="userSpaceOnUse">
                                <circle cx="2" cy="2" r="1" fill="rgba(0,243,255,0.2)" />
                                <path d="M 100 0 L 0 0 0 100" fill="none" stroke="rgba(255,255,255,0.03)" strokeWidth="0.5" />
                            </pattern>
                        </defs>
                        <rect width="100%" height="100%" fill="url(#grid)" />
                    </svg>
                </div>
            </div>

            <div className="relative max-w-[1600px] mx-auto min-h-screen flex flex-col p-8 md:p-12 gap-12">

                {/* Top Header Section */}
                <header className="flex flex-col md:flex-row justify-between items-start md:items-end gap-6 pt-12">
                    <motion.div
                        initial={{ opacity: 0, x: -30 }}
                        animate={{ opacity: 1, x: 0 }}
                        className="space-y-4"
                    >
                        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-cyber-blue/10 border border-cyber-blue/30 text-[10px] font-black tracking-widest text-cyber-blue uppercase">
                            <span className="w-1.5 h-1.5 rounded-full bg-cyber-blue animate-pulse" />
                            Final Report Deployment
                        </div>
                        <div className="space-y-1">
                            <h1 className="text-5xl md:text-7xl font-black italic tracking-tighter uppercase leading-none">
                                <span className="text-white">FORUM:</span> <span className="text-cyber-blue neon-text-blue">AI-Powered</span><br />
                                <span className="text-cyber-purple neon-text-purple">Analytics</span>
                            </h1>
                            <p className="text-xl md:text-2xl text-slate-400 font-medium tracking-tight">
                                Target Prediction & Business Insights – <span className="text-white">Final Results</span>
                            </p>
                        </div>
                    </motion.div>

                    <motion.button
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        onClick={onBack}
                        className="group flex items-center gap-3 px-8 py-4 rounded-full bg-white/5 border border-white/10 hover:border-cyber-blue/50 transition-all"
                    >
                        <span className="text-xs font-black tracking-widest uppercase text-slate-400 group-hover:text-cyber-blue">Back to Core</span>
                        <ChevronRight className="w-4 h-4 text-slate-500 group-hover:text-cyber-blue transition-transform group-hover:translate-x-1" />
                    </motion.button>
                </header>

                {/* Main Interface Mockup Content */}
                <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-start">

                    {/* Left Panel: The Explanation */}
                    <motion.div
                        initial={{ opacity: 0, y: 40 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.2 }}
                        className="lg:col-span-4 space-y-10"
                    >
                        <div className="space-y-8">
                            <div className="flex gap-6">
                                <div className="flex-shrink-0 w-12 h-12 rounded-2xl bg-cyber-blue/10 border border-cyber-blue/20 flex items-center justify-center">
                                    <Target className="w-6 h-6 text-cyber-blue" />
                                </div>
                                <div className="space-y-2">
                                    <h3 className="text-lg font-bold text-white uppercase tracking-tight">Predictive ML Model</h3>
                                    <p className="text-sm text-slate-400 leading-relaxed font-medium">
                                        State-of-the-art Random Forest architecture trained on multi-source historical datasets to generate high-fidelity revenue forecasts.
                                    </p>
                                </div>
                            </div>

                            <div className="flex gap-6">
                                <div className="flex-shrink-0 w-12 h-12 rounded-2xl bg-cyber-purple/10 border border-cyber-purple/20 flex items-center justify-center">
                                    <Search className="w-6 h-6 text-cyber-purple" />
                                </div>
                                <div className="space-y-2">
                                    <h3 className="text-lg font-bold text-white uppercase tracking-tight">Social & Search Synergy</h3>
                                    <p className="text-sm text-slate-400 leading-relaxed font-medium">
                                        Unified analysis of search velocity and social media sentiment surges provides a 360-degree view of market demand.
                                    </p>
                                </div>
                            </div>

                            <div className="flex gap-6">
                                <div className="flex-shrink-0 w-12 h-12 rounded-2xl bg-cyber-blue/10 border border-cyber-blue/20 flex items-center justify-center">
                                    <Globe className="w-6 h-6 text-cyber-blue" />
                                </div>
                                <div className="space-y-2">
                                    <h3 className="text-lg font-bold text-white uppercase tracking-tight">Cultural Attention Metrics</h3>
                                    <p className="text-sm text-slate-400 leading-relaxed font-medium">
                                        Quantifying brand relevancy through proprietary cultural weight algorithms, identifying trends before they hit the mainstream.
                                    </p>
                                </div>
                            </div>
                        </div>

                        <div className="p-8 rounded-3xl bg-cyber-purple/5 border border-cyber-purple/20 relative overflow-hidden">
                            <div className="relative z-10 space-y-4">
                                <div className="flex items-center gap-2 text-cyber-purple font-black text-[10px] tracking-widest uppercase">
                                    <ShieldCheck className="w-4 h-4" />
                                    Strategic Accuracy
                                </div>
                                <p className="text-sm text-slate-300 font-medium italic">
                                    "The integration of FORUM analytics has shifted our decision-making logic from reactive to predictive, securing a consistent 92% accuracy rate in quarterly reporting."
                                </p>
                            </div>
                            <Zap className="absolute -bottom-6 -right-6 w-32 h-32 text-cyber-purple/5 rotate-12" />
                        </div>
                    </motion.div>

                    {/* Right Section: Large Visualizations */}
                    <div className="lg:col-span-8 space-y-12">

                        {/* Main Graph Card */}
                        <motion.div
                            initial={{ opacity: 0, scale: 0.95 }}
                            animate={{ opacity: 1, scale: 1 }}
                            transition={{ delay: 0.3 }}
                            className="bg-white/5 backdrop-blur-2xl border border-white/10 p-8 rounded-[32px] relative group"
                        >
                            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-8">
                                <div className="space-y-1">
                                    <h2 className="text-2xl font-black text-white italic uppercase tracking-tighter neon-text-blue">Predicted Business Outcomes</h2>
                                    <p className="text-xs text-slate-500 font-bold uppercase tracking-[0.3em]">H2 2026 Forecast Projection</p>
                                </div>
                                <div className="flex gap-2">
                                    <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-cyber-blue/10 border border-cyber-blue/20 text-[10px] font-black text-cyber-blue uppercase tracking-widest">
                                        Live Link
                                    </div>
                                    <div className="w-1.5 h-1.5 rounded-full bg-cyber-blue self-center animate-ping" />
                                </div>
                            </div>

                            <div className="h-[400px] w-full">
                                <ResponsiveContainer width="100%" height="100%">
                                    <AreaChart data={data}>
                                        <defs>
                                            <linearGradient id="colorValue" x1="0" y1="0" x2="0" y2="1">
                                                <stop offset="5%" stopColor="#00f3ff" stopOpacity={0.3} />
                                                <stop offset="95%" stopColor="#00f3ff" stopOpacity={0} />
                                            </linearGradient>
                                        </defs>
                                        <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="rgba(255,255,255,0.03)" />
                                        <XAxis
                                            dataKey="name"
                                            axisLine={false}
                                            tickLine={false}
                                            tick={{ fill: '#cbd5e1', fontSize: 10, fontWeight: 'bold' }}
                                            dy={10}
                                        />
                                        <YAxis hide />
                                        <Tooltip
                                            contentStyle={{ backgroundColor: '#050614', border: '1px solid rgba(0,243,255,0.3)', borderRadius: '12px' }}
                                            itemStyle={{ color: '#00f3ff', fontWeight: 'bold' }}
                                        />
                                        <Area
                                            type="monotone"
                                            dataKey="value"
                                            stroke="#00f3ff"
                                            strokeWidth={4}
                                            fillOpacity={1}
                                            fill="url(#colorValue)"
                                            animationDuration={2500}
                                        />
                                    </AreaChart>
                                </ResponsiveContainer>
                            </div>

                            {/* Data Overlay Mockup */}
                            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity">
                                <div className="w-24 h-24 border-2 border-cyber-blue/20 rounded-full animate-ping" />
                            </div>
                        </motion.div>

                        {/* KPI Row */}
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: 0.4 }}
                            className="grid grid-cols-1 md:grid-cols-3 gap-6"
                        >
                            <KPICard
                                title="Revenue Forecast"
                                value="$2.4M"
                                percentage="+24"
                                icon={BarChart}
                                color="cyber-blue"
                            />
                            <KPICard
                                title="Customer Growth"
                                value="18.5k"
                                percentage="+18"
                                icon={Users}
                                color="cyber-purple"
                            />
                            <KPICard
                                title="Brand Engagement"
                                value="98.2%"
                                percentage="+32"
                                icon={Zap}
                                color="cyber-magenta"
                            />
                        </motion.div>

                    </div>
                </div>

                {/* Footer Tagline Section */}
                <footer className="mt-auto py-12 border-t border-white/5 flex flex-col md:flex-row justify-between items-center gap-8">
                    <motion.div
                        initial={{ opacity: 0 }}
                        whileInView={{ opacity: 1 }}
                        className="flex items-center gap-4"
                    >
                        <div className="w-12 h-12 rounded-full border border-white/10 flex items-center justify-center p-2">
                            <ShieldCheck className="w-full h-full text-cyber-blue/50" />
                        </div>
                        <div className="text-xl md:text-2xl font-black text-white italic uppercase tracking-[0.2em]">
                            Empowering Business Decisions Based on <span className="text-cyber-blue">Predictive Intelligence.</span>
                        </div>
                    </motion.div>

                    <div className="flex gap-12 text-[10px] font-black text-slate-600 uppercase tracking-[0.3em]">
                        <span>Confidential Report</span>
                        <span>© 2026 Forum AI</span>
                    </div>
                </footer>

            </div>

            {/* Styles duplicated here to ensure no external dependencies if running in isolation */}
            <style dangerouslySetInnerHTML={{
                __html: `
        .neon-text-blue { text-shadow: 0 0 10px rgba(0, 243, 255, 0.5); }
        .neon-text-purple { text-shadow: 0 0 10px rgba(139, 92, 246, 0.5); }
        .animate-pulse-slow { animation: pulse 8s cubic-bezier(0.4, 0, 0.6, 1) infinite; }
        @keyframes pulse { 0%, 100% { opacity: 0.3; } 50% { opacity: 0.1; } }
      `}} />
        </div>
    );
};

export default Presentation;
