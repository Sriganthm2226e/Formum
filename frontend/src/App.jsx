import React, { useState, useEffect, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Activity,
  Search,
  MessageSquare,
  TrendingUp,
  Cpu,
  ShieldAlert,
  Zap,
  Power,
  Globe,
  BarChart3,
  Target,
  Trophy,
  Wifi,
  Terminal,
  Presentation as PresentationIcon
} from 'lucide-react';
import CountUp from 'react-countup';
import Presentation from './Presentation';
import {
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer
} from 'recharts';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

function cn(...inputs) {
  return twMerge(clsx(inputs));
}

const API_BASE = ''; // Unified API base

// --- Components ---

const CyberPanel = ({ children, className, title, icon: Icon }) => (
  <motion.div
    initial={{ opacity: 0, y: 20 }}
    animate={{ opacity: 1, y: 0 }}
    className={cn("cyber-glass relative overflow-hidden group", className)}
  >
    {/* Decorative corner lines */}
    <div className="absolute top-0 left-0 w-4 h-4 border-t-2 border-l-2 border-cyber-blue opacity-50 group-hover:opacity-100 transition-opacity" />
    <div className="absolute top-0 right-0 w-4 h-4 border-t-2 border-r-2 border-cyber-blue opacity-50 group-hover:opacity-100 transition-opacity" />
    <div className="absolute bottom-0 left-0 w-4 h-4 border-b-2 border-l-2 border-cyber-blue opacity-50 group-hover:opacity-100 transition-opacity" />
    <div className="absolute bottom-0 right-0 w-4 h-4 border-b-2 border-r-2 border-cyber-blue opacity-50 group-hover:opacity-100 transition-opacity" />

    <div className="p-1 px-4 border-b border-white/5 bg-white/5 flex items-center justify-between">
      <div className="flex items-center gap-2">
        {Icon && <Icon className="w-4 h-4 text-cyber-blue" />}
        <span className="text-[10px] uppercase tracking-widest font-bold text-cyber-blue/80">{title}</span>
      </div>
      <div className="flex gap-1">
        <div className="w-1 h-1 rounded-full bg-cyber-blue/30" />
        <div className="w-1 h-1 rounded-full bg-cyber-blue/30" />
      </div>
    </div>

    <div className="p-6">
      {children}
    </div>
  </motion.div>
);

const EnergySlider = ({ label, value, min, max, onChange, icon: Icon, unit = "", step = 1 }) => (
  <div className="space-y-3 mb-6">
    <div className="flex justify-between items-center px-1">
      <div className="flex items-center gap-2">
        {Icon && <Icon className="w-4 h-4 text-slate-200" />}
        <span className="text-sm font-medium text-slate-200 uppercase tracking-wider">{label}</span>
      </div>
      <span className="text-cyber-blue font-bold font-mono tracking-tighter text-lg">
        {typeof value === 'number' && !Number.isInteger(value) ? value.toFixed(2) : value}{unit}
      </span>
    </div>
    <div className="relative h-4 bg-cyber-darker/80 rounded-sm border border-white/5 overflow-hidden group">
      <div
        className="absolute top-0 left-0 h-full bg-gradient-to-r from-cyber-blue/40 to-cyber-blue transition-all duration-300 shadow-[0_0_15px_rgba(0,243,255,0.4)]"
        style={{ width: `${((value - min) / (max - min)) * 100}%` }}
      />
      {/* Power bars mockup */}
      <div className="absolute inset-0 flex justify-between px-1 opacity-20 pointer-events-none">
        {Array.from({ length: 20 }).map((_, i) => (
          <div key={i} className="w-[1px] h-full bg-white/20" />
        ))}
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(parseFloat(e.target.value))}
        className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10"
      />
    </div>
  </div>
);

const App = () => {
  const [javaEvents, setJavaEvents] = useState([]);
  const [javaConnected, setJavaConnected] = useState(false);

  useEffect(() => {
    const pollJava = async () => {
      try {
        const res = await fetch('/api/java/events');
        if (res.ok) {
          const events = await res.json();
          setJavaEvents(events);
          setJavaConnected(true);
        } else {
          setJavaConnected(false);
        }
      } catch (e) {
        setJavaConnected(false);
      }
    };
    const interval = setInterval(pollJava, 3000);
    return () => clearInterval(interval);
  }, []);
  const [metrics, setMetrics] = useState({
    social_volume: 500000,
    search_volume: 500000,
    sentiment_score: 500000,
    competitor_mentions: 500000
  });

  const [data, setData] = useState(null);
  const [modelInfo, setModelInfo] = useState(null);
  const [loading, setLoading] = useState(false);
  const [userLevel, setUserLevel] = useState(14);
  const [xp, setXp] = useState(2450);
  const [showPresentation, setShowPresentation] = useState(false);

  // Derived state for zero-enforcement
  const isLiveZero = useMemo(() => {
    return Object.values(metrics).every(v => Number(v) === 0);
  }, [metrics]);

  const isRevenueZero = isLiveZero; // Panel visibility now depends on live input state

  const fetchModelInfo = async () => {
    try {
      const response = await fetch(`${API_BASE}/api/model/info`);
      const result = await response.json();
      setModelInfo(result);
    } catch (e) {
      console.error("Link Failure (Model Info):", e);
    }
  };

  // Real-time deterministic logic calculation (Frontend)
  const stats = useMemo(() => {
    const s = Number(metrics.social_volume) || 0;
    const q = Number(metrics.search_volume) || 0;
    const st = Number(metrics.sentiment_score) || 0;
    const c = Number(metrics.competitor_mentions) || 0;

    const totalInput = s + q + st + c;

    if (totalInput === 0) return { liveScore: 0, attribution: [], isLiveZero: true };

    const SYSTEM_MAX_INPUT = 1000000;
    const s_norm = Math.min(s, SYSTEM_MAX_INPUT) / SYSTEM_MAX_INPUT;
    const q_norm = Math.min(q, SYSTEM_MAX_INPUT) / SYSTEM_MAX_INPUT;
    const st_norm = Math.min(st, SYSTEM_MAX_INPUT) / SYSTEM_MAX_INPUT;
    const c_norm = Math.min(c, SYSTEM_MAX_INPUT) / SYSTEM_MAX_INPUT;

    // Weights: Social (30%), Search (35%), Sentiment (20%), Comp (15%)
    const signal = (s_norm * 0.30) + (q_norm * 0.35) + (st_norm * 0.20) + (c_norm * 0.15);
    const liveScore = Math.min(100, Math.max(0, signal * 100));

    // Attribution Logic
    const att_social = s_norm;
    const att_organic = q_norm;
    const att_influencer = st_norm;
    const att_paid = Math.max(0, (SYSTEM_MAX_INPUT - c) / SYSTEM_MAX_INPUT);

    const attTotal = att_social + att_organic + att_influencer + att_paid;

    const attribution = attTotal === 0 ? [] : [
      { name: 'Organic', value: (att_organic / attTotal) * 100, color: '#00f3ff' },
      { name: 'Social', value: (att_social / attTotal) * 100, color: '#8b5cf6' },
      { name: 'Influencer', value: (att_influencer / attTotal) * 100, color: '#ff00ff' },
      { name: 'Paid', value: (att_paid / attTotal) * 100, color: '#39ff14' }
    ];

    return {
      liveScore: parseFloat(liveScore.toFixed(2)),
      attribution,
      isLiveZero: false
    };
  }, [metrics]);

  const fetchData = async (currentMetrics) => {
    setLoading(true);
    try {
      const response = await fetch(`${API_BASE}/api/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(currentMetrics)
      });
      const result = await response.json();
      setData(result);
    } catch (e) {
      console.error("Link Failure:", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData(metrics);
    fetchModelInfo();
  }, []);

  const handleMetricChange = (key, val) => {
    const newMetrics = { ...metrics, [key]: val };
    setMetrics(newMetrics);
    // Real-time synchronization
    fetchData(newMetrics);
  };

  if (showPresentation) {
    return <Presentation onBack={() => setShowPresentation(false)} />;
  }

  return (
    <div className="min-h-screen p-4 md:p-8 font-sans selection:bg-cyber-blue selection:text-cyber-darker">
      {/* Background light streaks */}
      <div className="fixed inset-0 pointer-events-none overflow-hidden">
        <div className="absolute top-[-10%] left-[20%] w-[1px] h-[120%] bg-gradient-to-b from-transparent via-cyber-blue/20 to-transparent rotate-[35deg]" />
        <div className="absolute top-[-20%] right-[30%] w-[1px] h-[140%] bg-gradient-to-b from-transparent via-cyber-purple/20 to-transparent rotate-[35deg]" />
      </div>

      <div className="max-w-[1400px] mx-auto space-y-8 relative z-10">

        {/* --- Header --- */}
        <header className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
          <div className="space-y-2">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-cyber-blue/10 rounded-lg border border-cyber-blue/30 shadow-[0_0_15px_rgba(0,243,255,0.2)]">
                <Cpu className="w-8 h-8 text-cyber-blue animate-pulse-slow" />
              </div>
              <h1 className="text-3xl md:text-4xl font-black tracking-tighter uppercase italic neon-text-blue">
                Cultural Attention <span className="text-cyber-purple neon-text-purple">Predictor</span>
              </h1>
            </div>
            <div className="flex items-center gap-4 text-xs font-mono tracking-widest text-slate-400">
              <span className="flex items-center gap-1.5">
                <span className="w-2 h-2 rounded-full bg-cyber-lime shadow-[0_0_10px_#39ff14]" />
                SYSTEM ONLINE
              </span>
              <span className="opacity-30">|</span>
              <span className="flex items-center gap-1.5 text-slate-200">
                <Wifi className="w-3 h-3" />
                D-LINK SECURE
              </span>
              <span className="opacity-30">|</span>
              <span className="text-cyber-purple drop-shadow-[0_0_5px_rgba(139,92,246,0.5)]">MISSION: REVENUE MAXIMIZATION</span>
            </div>
          </div>

          <div className="flex items-center gap-6">
            <motion.button
              whileHover={{ scale: 1.05, boxShadow: "0 0 15px rgba(0,243,255,0.3)" }}
              whileTap={{ scale: 0.95 }}
              onClick={() => setShowPresentation(true)}
              className="flex items-center gap-2 px-6 py-2 rounded-full border border-cyber-blue/50 bg-cyber-blue/10 text-cyber-blue text-xs font-black tracking-widest uppercase hover:bg-cyber-blue hover:text-white transition-all duration-300"
            >
              <PresentationIcon className="w-4 h-4" />
              Final Report
            </motion.button>

            <div className="flex flex-col items-end">
              <div className="flex items-center gap-2 text-[10px] font-bold text-slate-500 tracking-[0.2em]">
                OPERATOR STATUS
              </div>
              <div className="flex items-center gap-3">
                <div className="text-right">
                  <div className="text-xs font-mono text-slate-400">LVL {userLevel}</div>
                  <div className="h-1 w-24 bg-white/5 rounded-full overflow-hidden mt-1">
                    <div className="h-full bg-cyber-purple w-[60%] shadow-[0_0_10px_rgba(139,92,246,0.5)]" />
                  </div>
                </div>
                <div className="w-10 h-10 rounded-full border-2 border-cyber-purple/50 bg-cyber-purple/10 flex items-center justify-center">
                  <Terminal className="w-5 h-5 text-cyber-purple" />
                </div>
              </div>
            </div>

            <motion.button
              whileHover={{ scale: 1.05, boxShadow: "0 0 20px rgba(255,0,255,0.4)" }}
              whileTap={{ scale: 0.95 }}
              onClick={() => window.location.href = '/logout'}
              className="px-6 py-2 rounded-full border border-cyber-magenta/50 bg-cyber-magenta/10 text-cyber-magenta text-xs font-black tracking-widest uppercase hover:bg-cyber-magenta hover:text-white transition-all duration-300"
            >
              Terminate
            </motion.button>
          </div>
        </header>

        {/* --- Main Grid --- */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">

          {/* Left: Inputs */}
          <div className="lg:col-span-4 space-y-8">
            <CyberPanel title="Neural Inputs" icon={Zap}>
              <div className="space-y-2">
                <EnergySlider
                  label="Social Media Surge"
                  value={metrics.social_volume}
                  min={0} max={1000000}
                  step={1000}
                  onChange={(v) => handleMetricChange('social_volume', v)}
                  icon={Activity}
                  unit=""
                />
                <EnergySlider
                  label="Search Velocity"
                  value={metrics.search_volume}
                  min={0} max={1000000}
                  step={1000}
                  onChange={(v) => handleMetricChange('search_volume', v)}
                  icon={Search}
                  unit=""
                />
                <EnergySlider
                  label="Aether Sentiment"
                  value={metrics.sentiment_score}
                  min={0} max={1000000}
                  step={1000}
                  onChange={(v) => handleMetricChange('sentiment_score', v)}
                  icon={Globe}
                  unit=""
                />
                <EnergySlider
                  label="Rival Flux"
                  value={metrics.competitor_mentions}
                  min={0} max={1000000}
                  step={1000}
                  onChange={(v) => handleMetricChange('competitor_mentions', v)}
                  icon={ShieldAlert}
                  unit=""
                />
              </div>

              <motion.button
                whileHover={{ scale: 1.02, rotate: [-1, 1, -1, 0], transition: { duration: 0.2 } }}
                whileTap={{ scale: 0.98 }}
                onClick={() => fetchData(metrics)}
                className="w-full mt-6 py-4 rounded-xl relative group overflow-hidden"
              >
                <div className="absolute inset-0 bg-gradient-to-r from-cyber-blue to-cyber-purple transition-transform duration-500 group-hover:scale-110" />
                <div className="absolute inset-0 bg-black/20 group-hover:bg-transparent transition-colors" />
                <div className="relative flex items-center justify-center gap-3 font-black tracking-[0.3em] uppercase text-white neon-text-blue">
                  {loading ? <Wifi className="animate-spin w-5 h-5" /> : <Power className="w-5 h-5" />}
                  Synchronize
                </div>
                <div className="absolute top-0 left-[-100%] w-full h-full bg-white/20 skew-x-[-20deg] group-hover:left-[100%] transition-all duration-1000" />
              </motion.button>
            </CyberPanel>

            <AnimatePresence>
              {!isRevenueZero && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: 'auto' }}
                  exit={{ opacity: 0, height: 0 }}
                >
                  <CyberPanel title="Confidence Matrix" icon={Target}>
                    <div className="flex flex-col items-center justify-center py-2">
                      <div className="relative w-28 h-28">
                        <svg className="w-full h-full" viewBox="0 0 100 100">
                          <circle cx="50" cy="50" r="45" fill="none" stroke="rgba(255,255,255,0.05)" strokeWidth="8" />
                          <motion.circle
                            cx="50" cy="50" r="45"
                            fill="none"
                            stroke="url(#blue-gradient)"
                            strokeWidth="8"
                            strokeDasharray="283"
                            initial={{ strokeDashoffset: 283 }}
                            animate={{ strokeDashoffset: 283 - (283 * (stats.liveScore / 100)) }}
                            strokeLinecap="round"
                          />
                          <defs>
                            <linearGradient id="blue-gradient" x1="0%" y1="0%" x2="100%" y2="100%">
                              <stop offset="0%" stopColor="#00f3ff" />
                              <stop offset="100%" stopColor="#8b5cf6" />
                            </linearGradient>
                          </defs>
                        </svg>
                        <div className="absolute inset-0 flex flex-col items-center justify-center">
                          <span className="text-xl font-black neon-text-blue">
                            {stats.liveScore}%
                          </span>
                          <span className="text-[8px] font-bold text-slate-100 uppercase tracking-widest">Accuracy</span>
                        </div>
                      </div>

                      {modelInfo && (
                        <div className="mt-4 w-full grid grid-cols-2 gap-2">
                          <div className="p-2 border border-white/10 bg-white/10 rounded-lg text-center">
                            <div className="text-[8px] text-slate-300 uppercase font-black mb-1">RMSE</div>
                            <div className="text-xs font-mono text-cyber-purple font-bold">{modelInfo.metrics.rmse.toFixed(1)}</div>
                          </div>
                          <div className="p-2 border border-white/10 bg-white/10 rounded-lg text-center">
                            <div className="text-[8px] text-slate-300 uppercase font-black mb-1">MAE</div>
                            <div className="text-xs font-mono text-cyber-blue font-bold">{modelInfo.metrics.mae.toFixed(1)}</div>
                          </div>
                        </div>
                      )}
                    </div>
                  </CyberPanel>
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          {/* Center/Right: Results */}
          <div className="lg:col-span-8 space-y-8">

            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              {/* Score Display */}
              <motion.div
                className="cyber-glass p-8 relative flex flex-col items-center justify-center border-2 border-cyber-blue/40 bg-cyber-blue/10 overflow-hidden"
                style={{ boxShadow: 'inset 0 0 50px rgba(0,243,255,0.2)' }}
              >
                <div className="absolute top-2 left-4 text-[10px] font-black text-cyber-blue tracking-[0.5em] uppercase">Forecast Engine</div>
                <div className="text-slate-100 text-sm font-bold uppercase tracking-[0.2em] mb-4">Estimated Yield</div>
                <div className="relative">
                  <div className="absolute -inset-10 bg-cyber-blue/10 blur-[60px] rounded-full animate-pulse" />
                  <div className="text-6xl md:text-7xl font-black text-white tracking-tighter neon-text-blue relative flex items-start">
                    <span className="text-2xl mt-4 mr-2 opacity-50">$</span>
                    <CountUp
                      end={data?.predicted_revenue || 0}
                      decimals={2}
                      duration={1.5}
                      separator=","
                    />
                  </div>
                </div>
                <div className="mt-8 flex gap-4 w-full h-1">
                  <div className="flex-1 bg-cyber-blue h-full shadow-[0_0_10px_#00f3ff]" />
                  <div className="flex-1 bg-cyber-purple h-full shadow-[0_0_10px_#8b5cf6]" />
                  <div className="flex-1 bg-cyber-magenta h-full shadow-[0_0_10px_#ff00ff]" />
                </div>
              </motion.div>

              {/* Attention Score */}
              {!isRevenueZero && (
                <motion.div
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ opacity: 1, x: 0 }}
                  className="cyber-glass p-8 relative flex flex-col items-center justify-center border-2 border-cyber-purple/40 bg-cyber-purple/10"
                >
                  <div className="absolute top-2 left-4 text-[10px] font-black text-cyber-purple tracking-[0.5em] uppercase">Attention Logic</div>
                  <div className="text-slate-100 text-sm font-bold uppercase tracking-[0.2em] mb-4">Cultural Influence</div>
                  <div className="relative w-28 h-28 flex items-center justify-center">
                    <svg className="absolute inset-0 w-full h-full -rotate-90" viewBox="0 0 100 100">
                      <circle cx="50" cy="50" r="45" fill="none" stroke="rgba(255,255,255,0.05)" strokeWidth="8" />
                      <motion.circle
                        cx="50" cy="50" r="45"
                        fill="none"
                        stroke="#8b5cf6"
                        strokeWidth="8"
                        strokeDasharray="283"
                        initial={{ strokeDashoffset: 283 }}
                        animate={{ strokeDashoffset: 283 - (283 * (stats.liveScore / 100)) }}
                        strokeLinecap="round"
                        className="drop-shadow-[0_0_8px_rgba(139,92,246,0.6)]"
                      />
                    </svg>
                    <div className="text-5xl font-black neon-text-purple">
                      <CountUp
                        end={stats.liveScore}
                        decimals={2}
                        duration={0.5}
                      />
                    </div>
                  </div>
                  <div className="mt-6 flex flex-col items-center">
                    <span className="text-[10px] text-slate-500 font-bold uppercase tracking-widest">Target Driver</span>
                    <span className="text-sm font-black text-white neon-text-purple uppercase animate-flicker">
                      {isRevenueZero ? "Awaiting Data..." : (data?.impacts?.[0]?.Feature || "Synchronizing...")}
                    </span>
                  </div>
                </motion.div>
              )}
            </div>

            {/* Tactical Breakdown & Marketing Attribution */}
            {!isRevenueZero && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                <CyberPanel title="Tactical Breakdown" icon={BarChart3}>
                  <div className="h-[280px] w-full mt-4">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={data?.impacts || []} layout="vertical" margin={{ left: 0, right: 40 }}>
                        <XAxis type="number" hide />
                        <YAxis
                          dataKey="Feature"
                          type="category"
                          width={140}
                          axisLine={false}
                          tickLine={false}
                          tick={{ fill: '#cbd5e1', fontSize: 10, fontWeight: '900' }}
                        />
                        <Tooltip
                          cursor={{ fill: 'rgba(255,255,255,0.05)' }}
                          content={({ active, payload }) => {
                            if (active && payload && payload.length) {
                              return (
                                <div className="cyber-glass p-3 border-cyber-blue !bg-cyber-darker/90 py-2">
                                  <div className="text-[10px] text-cyber-blue font-black tracking-widest uppercase mb-1">{payload[0].payload.Feature}</div>
                                  <div className="text-xl font-mono text-white">{(payload[0].value).toFixed(1)}%</div>
                                </div>
                              );
                            }
                            return null;
                          }}
                        />
                        <Bar dataKey="Impact" radius={[0, 4, 4, 0]} barSize={24}>
                          {data?.impacts?.map((entry, index) => (
                            <Cell
                              key={`cell-${index}`}
                              fill={index === 0 ? '#00f3ff' : '#8b5cf6'}
                              className="shadow-[0_0_20px_rgba(0,243,255,0.5)]"
                            />
                          ))}
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </CyberPanel>

                <CyberPanel title="Marketing Attribution" icon={Globe}>
                  <div className="h-[280px] w-full mt-4 flex flex-col items-center justify-center">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={stats.attribution}
                          cx="50%"
                          cy="50%"
                          innerRadius={60}
                          outerRadius={80}
                          paddingAngle={5}
                          dataKey="value"
                          animationDuration={1000}
                        >
                          {stats.attribution.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={entry.color} />
                          ))}
                        </Pie>
                        <Tooltip
                          content={({ active, payload }) => {
                            if (active && payload && payload.length) {
                              return (
                                <div className="cyber-glass p-3 border-cyber-blue !bg-cyber-darker/90 py-2">
                                  <div className="text-[10px] text-white font-black tracking-widest uppercase mb-1">{payload[0].name}</div>
                                  <div className="text-xl font-mono" style={{ color: payload[0].payload.color }}>
                                    {payload[0].value.toFixed(1)}%
                                  </div>
                                </div>
                              );
                            }
                            return null;
                          }}
                        />
                      </PieChart>
                    </ResponsiveContainer>
                    <div className="flex flex-wrap justify-center gap-4 mt-2">
                      {stats.attribution.map((item) => (
                        <div key={item.name} className="flex items-center gap-1.5">
                          <div className="w-2 h-2 rounded-full" style={{ backgroundColor: item.color }} />
                          <span className="text-[9px] font-black text-slate-400 uppercase tracking-tighter">{item.name}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </CyberPanel>
              </div>
            )}

            {/* Strategic Briefing */}
            {!isRevenueZero && (
              <div className="space-y-4">
                <div className="flex items-center gap-2">
                  <Wifi className="w-4 h-4 text-cyber-purple" />
                  <h3 className="text-xs font-black tracking-[0.4em] uppercase text-slate-500">AI Strategic Briefing</h3>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <AnimatePresence mode="popLayout">
                    {data?.insights?.map((insight, idx) => {
                      const type = insight.includes('🔴') ? 'risk' : insight.includes('🟢') ? 'advantage' : 'neutral';
                      const colors = {
                        risk: 'border-red-500/30 bg-red-500/10 text-red-200',
                        advantage: 'border-cyber-lime/30 bg-cyber-lime/10 text-cyber-lime/90',
                        neutral: 'border-cyber-blue/30 bg-cyber-blue/10 text-slate-300'
                      };
                      return (
                        <motion.div
                          key={idx}
                          layout
                          initial={{ opacity: 0, scale: 0.9 }}
                          animate={{ opacity: 1, scale: 1 }}
                          exit={{ opacity: 0, scale: 0.9 }}
                          className={cn("p-4 rounded-xl border-t-2 relative overflow-hidden flex flex-col gap-3", colors[type])}
                        >
                          <div className="flex items-center justify-between">
                            <div className={cn("w-2 h-2 rounded-full",
                              type === 'risk' ? 'bg-red-500' : type === 'advantage' ? 'bg-cyber-lime' : 'bg-cyber-blue'
                            )} />
                            <TrendingUp className="w-4 h-4 opacity-30" />
                          </div>
                          <p className="text-[11px] leading-relaxed font-medium uppercase tracking-tight">
                            {insight.replace(/[*🟢🔴🟡]/g, '').trim()}
                          </p>
                          <div className="absolute bottom-[-10px] right-[-10px] w-20 h-20 bg-white/5 blur-2xl rounded-full" />
                        </motion.div>
                      );
                    })}
                  </AnimatePresence>
                </div>
              </div>
            )}

          </div>
        </div>

        {/* --- Footer --- */}
        <footer className="pt-8 border-t border-white/5 flex flex-col md:flex-row justify-between items-center gap-4 text-[10px] font-bold tracking-[0.3em] text-slate-600 uppercase">
          <div className="flex items-center gap-4">
            <span>© 2026 CULTURAL AI CORE</span>
            <span className="opacity-30">/</span>
            <span>BUILD 8.4.2_PREDICTION</span>
          </div>
          <div className="flex items-center gap-6">
            <span className="flex items-center gap-1.5 text-cyber-blue">
              <div className="w-1.5 h-1.5 rounded-full bg-cyber-blue" />
              SECURE DATA LINK
            </span>
            <span className="flex items-center gap-1.5">
              <div className="w-1.5 h-1.5 rounded-full bg-slate-800" />
              ENCRYPTED
            </span>
          </div>
        </footer>
      </div>
    </div>
  );
};

export default App;
