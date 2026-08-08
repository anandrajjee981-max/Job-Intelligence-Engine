
import { mockAiData } from './mockdata';
import React from 'react';
import { motion } from 'framer-motion';
import { 
  Sparkles, 
  CheckCircle2, 
  AlertTriangle, 
  Tag, 
  Briefcase, 
  GraduationCap, 
  Layers 
} from 'lucide-react';


// Animation Variants
const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: { staggerChildren: 0.1 }
  }
};

const cardVariants = {
  hidden: { y: 20, opacity: 0 },
  visible: { y: 0, opacity: 1, transition: { duration: 0.4, ease: "easeOut" } }
};

export default function AiIntelligenceView() {
  const {
    jobTitle,
    company,
    matchScore,
    jobSummary,
    requiredSkills,
    missingSkills,
    atsKeywords,
    responsibilities,
    experience,
    education
  } = mockAiData;

  // Circle Gauge Variables
  const radius = 36;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (matchScore / 100) * circumference;

  return (
    <motion.div 
      className="p-6 max-w-7xl mx-auto space-y-6 text-slate-100 font-sans"
      variants={containerVariants}
      initial="hidden"
      animate="visible"
    >
      
      {/* Top Banner Card */}
      <motion.div 
        variants={cardVariants}
        whileHover={{ y: -2, transition: { duration: 0.2 } }}
        className="relative overflow-hidden bg-slate-900/80 backdrop-blur-md p-6 rounded-2xl border border-indigo-500/20 shadow-xl shadow-indigo-950/20 flex flex-col md:flex-row justify-between items-start md:items-center gap-6"
      >
        {/* Glowing Background Blur Accent */}
        <div className="absolute -top-10 -left-10 w-40 h-40 bg-indigo-600/10 rounded-full blur-3xl pointer-events-none" />

        <div className="space-y-2 z-10 max-w-2xl">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-500/10 border border-indigo-500/30 text-indigo-400 text-xs font-semibold uppercase tracking-wider">
            <Sparkles size={14} className="animate-pulse" />
            AI Intelligence Analysis
          </div>
          <h1 className="text-3xl font-extrabold text-white tracking-tight">{jobTitle}</h1>
          <p className="text-indigo-400 font-medium text-sm">{company}</p>
          <p className="text-slate-400 text-sm leading-relaxed pt-1">{jobSummary}</p>
        </div>

        {/* Animated Score Gauge Ring */}
        <div className="z-10 flex-shrink-0 flex flex-col items-center justify-center p-5 bg-slate-950/60 rounded-xl border border-slate-800/80 w-full md:w-auto shadow-inner">
          <div className="relative flex items-center justify-center w-24 h-24">
            <svg className="w-full h-full -rotate-90" viewBox="0 0 86 86">
              <circle
                cx="43"
                cy="43"
                r={radius}
                className="text-slate-800"
                strokeWidth="7"
                stroke="currentColor"
                fill="transparent"
              />
              <motion.circle
                cx="43"
                cy="43"
                r={radius}
                className="text-indigo-500"
                strokeWidth="7"
                strokeLinecap="round"
                stroke="currentColor"
                fill="transparent"
                strokeDasharray={circumference}
                initial={{ strokeDashoffset: circumference }}
                animate={{ strokeDashoffset }}
                transition={{ duration: 1.2, ease: "easeOut" }}
              />
            </svg>
            <span className="absolute text-2xl font-black text-white">{matchScore}%</span>
          </div>
          <span className="text-xs font-semibold text-slate-400 tracking-wide mt-2 uppercase">Match Score</span>
        </div>
      </motion.div>

      {/* Grid Section: Skills & ATS Keywords */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        
        {/* Skills Intelligence Card */}
        <motion.div 
          variants={cardVariants}
          whileHover={{ y: -2 }}
          className="bg-slate-900/80 backdrop-blur-md p-6 rounded-2xl border border-slate-800/80 shadow-lg space-y-6"
        >
          <div className="flex items-center gap-2 text-indigo-400 font-semibold border-b border-slate-800/60 pb-3">
            <Layers size={20} />
            <h2 className="text-lg text-white">Skills Intelligence</h2>
          </div>

          {/* Required Skills */}
          <div className="space-y-3">
            <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Required Skills</h3>
            <div className="flex flex-wrap gap-2">
              {requiredSkills.map((skill, idx) => (
                <motion.span 
                  key={idx}
                  whileHover={{ scale: 1.05 }}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-indigo-500/10 hover:bg-indigo-500/20 text-indigo-300 text-xs font-medium rounded-lg border border-indigo-500/20 transition-all cursor-default"
                >
                  <CheckCircle2 size={13} className="text-indigo-400" />
                  {skill}
                </motion.span>
              ))}
            </div>
          </div>

          {/* Missing Skills */}
          <div className="space-y-3 pt-2">
            <h3 className="text-xs font-bold text-rose-400/90 uppercase tracking-wider">Missing Skills (Gap Analysis)</h3>
            <div className="flex flex-wrap gap-2">
              {missingSkills.map((skill, idx) => (
                <motion.span 
                  key={idx}
                  whileHover={{ scale: 1.05 }}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-rose-500/10 hover:bg-rose-500/20 text-rose-300 text-xs font-medium rounded-lg border border-rose-500/20 transition-all cursor-default"
                >
                  <AlertTriangle size={13} className="text-rose-400" />
                  {skill}
                </motion.span>
              ))}
            </div>
          </div>
        </motion.div>

        {/* ATS Keywords Card */}
        <motion.div 
          variants={cardVariants}
          whileHover={{ y: -2 }}
          className="bg-slate-900/80 backdrop-blur-md p-6 rounded-2xl border border-slate-800/80 shadow-lg space-y-4"
        >
          <div className="flex items-center gap-2 text-indigo-400 font-semibold border-b border-slate-800/60 pb-3">
            <Tag size={20} />
            <h2 className="text-lg text-white">Recommended ATS Keywords</h2>
          </div>

          <p className="text-xs text-slate-400 leading-relaxed">
            Highlight these high-frequency keywords in your resume experience section to improve shortlisting chances.
          </p>

          <div className="flex flex-wrap gap-2 pt-2">
            {atsKeywords.map((keyword, idx) => (
              <motion.span 
                key={idx}
                whileHover={{ scale: 1.05 }}
                className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700/80 text-slate-200 text-xs font-medium rounded-lg border border-slate-700/60 transition-all cursor-default shadow-sm"
              >
                #{keyword}
              </motion.span>
            ))}
          </div>
        </motion.div>

      </div>

      {/* Role Breakdown Card */}
      <motion.div 
        variants={cardVariants}
        whileHover={{ y: -2 }}
        className="bg-slate-900/80 backdrop-blur-md p-6 rounded-2xl border border-slate-800/80 shadow-lg space-y-6"
      >
        <div className="flex items-center gap-2 text-indigo-400 font-semibold border-b border-slate-800/60 pb-3">
          <Briefcase size={20} />
          <h2 className="text-lg text-white">Role Breakdown & Target Criteria</h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {/* Responsibilities */}
          <div className="space-y-3">
            <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Key Responsibilities</h3>
            <ul className="space-y-2 text-sm text-slate-300">
              {responsibilities.map((resp, idx) => (
                <li key={idx} className="flex items-start gap-2.5">
                  <span className="w-1.5 h-1.5 rounded-full bg-indigo-400 mt-2 flex-shrink-0" />
                  <span className="leading-relaxed">{resp}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Requirements Details */}
          <div className="space-y-5">
            <div className="space-y-1.5">
              <div className="flex items-center gap-2 text-xs font-bold text-slate-400 uppercase tracking-wider">
                <Briefcase size={14} className="text-indigo-400" />
                Experience Required
              </div>
              <p className="text-sm text-slate-300 bg-slate-950/40 p-3 rounded-xl border border-slate-800/60">{experience}</p>
            </div>

            <div className="space-y-1.5">
              <div className="flex items-center gap-2 text-xs font-bold text-slate-400 uppercase tracking-wider">
                <GraduationCap size={14} className="text-indigo-400" />
                Education Criteria
              </div>
              <p className="text-sm text-slate-300 bg-slate-950/40 p-3 rounded-xl border border-slate-800/60">{education}</p>
            </div>
          </div>
        </div>
      </motion.div>

    </motion.div>
  );
}
