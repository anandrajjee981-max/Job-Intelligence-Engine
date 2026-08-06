import React from 'react';

const JobCard = ({ job, onSelectJob, onToggleSave, isSaved }) => {
  return (
    <div className="bg-white rounded-lg border border-gray-200 p-5 shadow-sm hover:shadow-md transition-shadow flex flex-col justify-between">
      <div>
        <div className="flex justify-between items-start mb-3">
          <div className="flex items-center gap-3">
            {job.logo ? (
              <img src={job.logo} alt={job.company} className="w-10 h-10 rounded-md object-cover" />
            ) : (
              <div className="w-10 h-10 rounded-md bg-blue-100 text-blue-600 flex items-center justify-center font-bold text-lg">
                {job.company ? job.company[0] : 'C'}
              </div>
            )}
            <div>
              <h3 className="font-semibold text-lg text-gray-900 leading-tight">{job.title}</h3>
              <p className="text-sm text-gray-600">{job.company}</p>
            </div>
          </div>
          
          <button
            onClick={(e) => {
              e.stopPropagation();
              onToggleSave(job.id);
            }}
            className="text-gray-400 hover:text-amber-500 transition-colors p-1"
            title={isSaved ? "Unsave Job" : "Save Job"}
          >
            {isSaved ? '★' : '☆'}
          </button>
        </div>

        <div className="flex flex-wrap gap-2 my-3">
          <span className="inline-flex items-center text-xs bg-gray-100 text-gray-700 px-2.5 py-1 rounded-full">
            📍 {job.location || 'Remote'}
          </span>
          <span className="inline-flex items-center text-xs bg-blue-50 text-blue-700 px-2.5 py-1 rounded-full">
            💼 {job.type || 'Full-time'}
          </span>
          {job.salary && (
            <span className="inline-flex items-center text-xs bg-green-50 text-green-700 px-2.5 py-1 rounded-full">
              💰 {job.salary}
            </span>
          )}
        </div>

        <p className="text-sm text-gray-600 line-clamp-2 my-2">
          {job.description}
        </p>
      </div>

      <div className="mt-4 pt-3 border-t border-gray-100 flex items-center justify-between">
        <span className="text-xs text-gray-400">
          Posted {job.postedDate || 'Recently'}
        </span>
        <button
          onClick={() => onSelectJob(job)}
          className="text-sm text-blue-600 font-medium hover:underline flex items-center gap-1"
        >
          View Details →
        </button>
      </div>
    </div>
  );
};

export default JobCard;