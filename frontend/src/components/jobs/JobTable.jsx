import React from 'react';

const JobTable = ({ jobs, onSelectJob, onToggleSave, savedJobIds }) => {
  return (
    <div className="bg-white rounded-lg border border-gray-200 shadow-sm overflow-x-auto">
      <table className="w-full text-left text-sm text-gray-700">
        <thead className="bg-gray-50 border-b border-gray-200 text-xs text-gray-500 uppercase font-semibold">
          <tr>
            <th className="px-6 py-3">Job Title & Company</th>
            <th className="px-6 py-3">Location</th>
            <th className="px-6 py-3">Type</th>
            <th className="px-6 py-3">Salary</th>
            <th className="px-6 py-3 text-center">Save</th>
            <th className="px-6 py-3 text-right">Action</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-100">
          {jobs.map((job) => {
            const isSaved = savedJobIds.includes(job.id);
            return (
              <tr key={job.id} className="hover:bg-gray-50 transition-colors">
                <td className="px-6 py-4 font-medium text-gray-900 flex items-center gap-3">
                  {job.logo ? (
                    <img src={job.logo} alt={job.company} className="w-8 h-8 rounded object-cover" />
                  ) : (
                    <div className="w-8 h-8 rounded bg-blue-100 text-blue-600 flex items-center justify-center font-bold text-xs">
                      {job.company ? job.company[0] : 'C'}
                    </div>
                  )}
                  <div>
                    <div className="font-semibold text-gray-900">{job.title}</div>
                    <div className="text-xs text-gray-500">{job.company}</div>
                  </div>
                </td>
                <td className="px-6 py-4 text-xs text-gray-600">
                  {job.location || 'Remote'}
                </td>
                <td className="px-6 py-4">
                  <span className="inline-block bg-blue-50 text-blue-700 text-xs px-2.5 py-0.5 rounded-full font-medium">
                    {job.type || 'Full-time'}
                  </span>
                </td>
                <td className="px-6 py-4 text-xs font-medium text-green-700">
                  {job.salary || '—'}
                </td>
                <td className="px-6 py-4 text-center">
                  <button
                    onClick={() => onToggleSave(job.id)}
                    className="text-lg text-gray-400 hover:text-amber-500 transition-colors"
                  >
                    {isSaved ? '★' : '☆'}
                  </button>
                </td>
                <td className="px-6 py-4 text-right">
                  <button
                    onClick={() => onSelectJob(job)}
                    className="text-xs text-blue-600 font-medium hover:underline"
                  >
                    View Details →
                  </button>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
};

export default JobTable;