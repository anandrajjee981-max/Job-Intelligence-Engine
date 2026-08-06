import localJobs from '../data/filtered_jobs.json';

/**
 * Reads directly from the automatically generated filtered_jobs.json
 * handles client-side filtering, searching, and sorting automatically.
 */
export const fetchJobs = async (params = {}) => {
  try {
    let result = [...localJobs];

    // Search filter (title, company, or role)
    if (params.search) {
      const query = params.search.toLowerCase();
      result = result.filter(
        (job) =>
          (job.title && job.title.toLowerCase().includes(query)) ||
          (job.company && job.company.toLowerCase().includes(query)) ||
          (job.role && job.role.toLowerCase().includes(query))
      );
    }

    // Job Type filter
    if (params.type) {
      result = result.filter((job) => job.type === params.type);
    }

    // Location filter
    if (params.location) {
      result = result.filter((job) => job.location === params.location);
    }

    // Sort options
    if (params.sortBy === 'title') {
      result.sort((a, b) => (a.title || '').localeCompare(b.title || ''));
    }

    return result;
  } catch (error) {
    console.error('Error reading filtered_jobs.json:', error);
    throw error;
  }
};

export const fetchJobById = async (jobId) => {
  return localJobs.find((j) => (j.id || j._id) === jobId) || null;
};

export const toggleSaveJobApi = async (jobId, isSaved) => {
  return { success: true };
};