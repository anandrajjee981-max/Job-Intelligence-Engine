import React, { useState, useEffect } from 'react';
import { fetchJobs, toggleSaveJobApi } from '../../services/jobService';
import JobFilterBar from './JobFilterBar';
import JobCard from './JobCard';
import JobTable from './JobTable';
import JobDetailDrawer from './JobDetailDrawer';

const JobsPage = () => {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Filter & Pagination State
  const [filters, setFilters] = useState({
    search: '',
    type: '',
    location: '',
    sortBy: 'newest',
  });
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);

  // UI View & Selection State
  const [viewMode, setViewMode] = useState('grid'); // 'grid' or 'table'
  const [selectedJob, setSelectedJob] = useState(null);
  const [savedJobIds, setSavedJobIds] = useState([]);

  // Fetch Jobs from Backend API whenever filters or currentPage change
  useEffect(() => {
    const loadJobs = async () => {
      setLoading(true);
      setError(null);
      try {
        const queryParams = {
          ...filters,
          page: currentPage,
          limit: 9,
        };
        const data = await fetchJobs(queryParams);
        
        // Handle response payload flexible structure (array or paginated object)
        if (Array.isArray(data)) {
          setJobs(data);
          setTotalPages(1);
        } else {
          setJobs(data.jobs || data.data || []);
          setTotalPages(data.totalPages || 1);
        }
      } catch (err) {
        console.error('Failed to load jobs:', err);
        setError('Failed to load jobs from server. Please verify your backend API connection.');
      } finally {
        setLoading(false);
      }
    };

    const timeoutId = setTimeout(() => {
      loadJobs();
    }, 300); // 300ms debounce for search input typing

    return () => clearTimeout(timeoutId);
  }, [filters, currentPage]);

  // Handle Filter Change
  const handleFilterChange = (key, value) => {
    setFilters((prev) => ({ ...prev, [key]: value }));
    setCurrentPage(1); // Reset to page 1 on filter change
  };

  // Toggle Save Job
  const handleToggleSave = async (jobId) => {
    const isSaved = savedJobIds.includes(jobId);
    
    // Optimistic UI update
    setSavedJobIds((prev) =>
      isSaved ? prev.filter((id) => id !== jobId) : [...prev, jobId]
    );

    try {
      await toggleSaveJobApi(jobId, isSaved);
    } catch (err) {
      console.error('Failed to save/unsave job on server:', err);
      // Revert on failure
      setSavedJobIds((prev) =>
        isSaved ? [...prev, jobId] : prev.filter((id) => id !== jobId)
      );
    }
  };

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Explore Job Opportunities</h1>
        <p className="text-sm text-gray-500">
          Find and apply for roles matching your skills and preferences.
        </p>
      </div>

      {/* Filter and Search Bar */}
      <JobFilterBar
        filters={filters}
        onFilterChange={handleFilterChange}
        viewMode={viewMode}
        onViewChange={setViewMode}
      />

      {/* Content Area */}
      {loading ? (
        <div className="flex justify-center items-center py-20 text-blue-600 font-medium">
          Loading jobs...
        </div>
      ) : error ? (
        <div className="bg-red-50 text-red-700 p-4 rounded-lg text-sm text-center border border-red-200">
          {error}
        </div>
      ) : jobs.length === 0 ? (
        <div className="text-center py-16 bg-white rounded-lg border border-gray-200">
          <p className="text-gray-500 text-base">No jobs found matching your filters.</p>
        </div>
      ) : viewMode === 'grid' ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {jobs.map((job) => (
            <JobCard
              key={job.id || job._id}
              job={job}
              onSelectJob={setSelectedJob}
              onToggleSave={handleToggleSave}
              isSaved={savedJobIds.includes(job.id || job._id)}
            />
          ))}
        </div>
      ) : (
        <JobTable
          jobs={jobs}
          onSelectJob={setSelectedJob}
          onToggleSave={handleToggleSave}
          savedJobIds={savedJobIds}
        />
      )}

      {/* Pagination Bar */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between pt-4 border-t border-gray-200">
          <button
            disabled={currentPage === 1}
            onClick={() => setCurrentPage((prev) => Math.max(prev - 1, 1))}
            className="px-4 py-2 text-sm font-medium border rounded-md disabled:opacity-50 hover:bg-gray-50"
          >
            Previous
          </button>
          <span className="text-sm text-gray-600">
            Page {currentPage} of {totalPages}
          </span>
          <button
            disabled={currentPage === totalPages}
            onClick={() => setCurrentPage((prev) => Math.min(prev + 1, totalPages))}
            className="px-4 py-2 text-sm font-medium border rounded-md disabled:opacity-50 hover:bg-gray-50"
          >
            Next
          </button>
        </div>
      )}

      {/* Job Details Side Drawer */}
      <JobDetailDrawer
        job={selectedJob}
        onClose={() => setSelectedJob(null)}
        onToggleSave={handleToggleSave}
        isSaved={selectedJob && savedJobIds.includes(selectedJob.id || selectedJob._id)}
      />
    </div>
  );
};

export default JobsPage;