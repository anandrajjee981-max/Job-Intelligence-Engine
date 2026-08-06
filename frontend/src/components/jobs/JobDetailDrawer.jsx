import React from 'react';
import { X, MapPin, Briefcase, ExternalLink, Bookmark } from 'lucide-react';

const JobDetailDrawer = ({ job, onClose, onToggleSave, isSaved }) => {
  if (!job) return null;

  // Safe apply URL formatting
  const getApplyUrl = (url) => {
    if (!url || url === '#' || url.trim() === '') return null;
    if (!url.startsWith('http://') && !url.startsWith('https://')) {
      return `https://${url}`;
    }
    return url;
  };

  const applyUrl = getApplyUrl(job.apply_url || job.url || job.link);

  return (
    <>
      {/* Semi-transparent Backdrop - Closing drawer when background is clicked */}
      <div 
        className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm z-40 transition-opacity"
        onClick={onClose}
      />

      {/* Sliding Right Drawer */}
      <div className="fixed top-0 right-0 h-full w-full max-w-lg bg-white shadow-2xl z-50 flex flex-col justify-between overflow-y-auto transition-transform">
        {/* Drawer Header */}
        <div className="p-6 border-b border-slate-100 flex items-start justify-between">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 bg-indigo-50 border border-indigo-100 rounded-xl flex items-center justify-center font-bold text-indigo-600 text-xl">
              {job.company ? job.company.charAt(0) : 'J'}
            </div>
            <div>
              <h2 className="text-xl font-bold text-slate-900">{job.title || 'Job Overview'}</h2>
              <p className="text-sm text-slate-500 font-medium">{job.company || 'Unknown Company'}</p>
            </div>
          </div>
          <button 
            onClick={onClose}
            className="p-2 text-slate-400 hover:text-slate-600 rounded-lg hover:bg-slate-100 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Drawer Body Content */}
        <div className="p-6 space-y-6 flex-1">
          {/* Metadata Badges */}
          <div className="flex flex-wrap gap-2">
            {job.location && (
              <span className="inline-flex items-center gap-1 px-3 py-1 bg-slate-100 text-slate-700 text-xs font-semibold rounded-full">
                <MapPin className="w-3.5 h-3.5" />
                {job.location}
              </span>
            )}
            {job.type && (
              <span className="inline-flex items-center gap-1 px-3 py-1 bg-indigo-50 text-indigo-700 text-xs font-semibold rounded-full">
                <Briefcase className="w-3.5 h-3.5" />
                {job.type}
              </span>
            )}
            {job.match_score && (
              <span className="inline-flex items-center gap-1 px-3 py-1 bg-emerald-50 text-emerald-700 text-xs font-semibold rounded-full">
                Match Score: {job.match_score}%
              </span>
            )}
          </div>

          {/* Job Description */}
          <div>
            <h3 className="text-sm font-bold text-slate-900 uppercase tracking-wider mb-2">
              Job Description
            </h3>
            <p className="text-slate-600 text-sm leading-relaxed whitespace-pre-line">
              {job.description || 'No detailed description provided for this role.'}
            </p>
          </div>

          {/* About Company */}
          <div>
            <h3 className="text-sm font-bold text-slate-900 uppercase tracking-wider mb-2">
              About {job.company || 'Company'}
            </h3>
            <p className="text-slate-600 text-sm leading-relaxed">
              {job.company || 'This employer'} is actively recruiting for this position.
            </p>
          </div>
        </div>

        {/* Drawer Footer Actions */}
        <div className="p-6 border-t border-slate-100 flex items-center gap-3 bg-slate-50">
          <button
            onClick={() => onToggleSave && onToggleSave(job.id || job._id)}
            className={`flex-1 flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg text-sm font-semibold border transition-colors ${
              isSaved
                ? 'bg-amber-50 text-amber-700 border-amber-300'
                : 'bg-white text-slate-700 border-slate-300 hover:bg-slate-100'
            }`}
          >
            <Bookmark className={`w-4 h-4 ${isSaved ? 'fill-amber-500 text-amber-500' : ''}`} />
            {isSaved ? 'Saved' : 'Save Job'}
          </button>

          {applyUrl ? (
            <a
              href={applyUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="flex-1 flex items-center justify-center gap-2 px-4 py-2.5 bg-indigo-600 text-white rounded-lg text-sm font-semibold hover:bg-indigo-700 transition-colors shadow-sm"
            >
              Apply Now <ExternalLink className="w-4 h-4" />
            </a>
          ) : (
            <button
              disabled
              className="flex-1 px-4 py-2.5 bg-slate-200 text-slate-400 rounded-lg text-sm font-semibold cursor-not-allowed text-center"
            >
              No Link Available
            </button>
          )}
        </div>
      </div>
    </>
  );
};

export default JobDetailDrawer;