import React from 'react';

const JobFilterBar = ({ 
  filters, 
  onFilterChange, 
  viewMode, 
  onViewChange 
}) => {
  return (
    <div className="bg-white rounded-lg border border-gray-200 p-4 mb-6 shadow-sm space-y-4">
      {/* Top Row: Search Input & View Toggle */}
      <div className="flex flex-col sm:flex-row gap-3 items-center justify-between">
        <div className="relative flex-1 w-full">
          <span className="absolute inset-y-0 left-0 flex items-center pl-3 pointer-events-none text-gray-400">
            🔍
          </span>
          <input
            type="text"
            placeholder="Search by job title, company, or keyword..."
            value={filters.search || ''}
            onChange={(e) => onFilterChange('search', e.target.value)}
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        </div>

        {/* View Toggle Buttons */}
        <div className="flex items-center gap-1 bg-gray-100 p-1 rounded-lg self-end sm:self-auto">
          <button
            onClick={() => onViewChange('grid')}
            className={`px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
              viewMode === 'grid'
                ? 'bg-white text-blue-600 shadow-sm'
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            📱 Grid
          </button>
          <button
            onClick={() => onViewChange('table')}
            className={`px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
              viewMode === 'table'
                ? 'bg-white text-blue-600 shadow-sm'
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            📋 Table
          </button>
        </div>
      </div>

      {/* Bottom Row: Advanced Filters & Sorting */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-3 border-t border-gray-100">
        {/* Job Type Filter */}
        <select
          value={filters.type || ''}
          onChange={(e) => onFilterChange('type', e.target.value)}
          className="w-full py-2 px-3 border border-gray-300 rounded-lg text-xs text-gray-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="">All Job Types</option>
          <option value="Full-time">Full-time</option>
          <option value="Part-time">Part-time</option>
          <option value="Contract">Contract</option>
          <option value="Internship">Internship</option>
        </select>

        {/* Location / Remote Filter */}
        <select
          value={filters.location || ''}
          onChange={(e) => onFilterChange('location', e.target.value)}
          className="w-full py-2 px-3 border border-gray-300 rounded-lg text-xs text-gray-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="">All Locations</option>
          <option value="Remote">Remote</option>
          <option value="On-site">On-site</option>
          <option value="Hybrid">Hybrid</option>
        </select>

        {/* Sort By Option */}
        <select
          value={filters.sortBy || 'newest'}
          onChange={(e) => onFilterChange('sortBy', e.target.value)}
          className="w-full py-2 px-3 border border-gray-300 rounded-lg text-xs text-gray-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="newest">Sort by: Newest First</option>
          <option value="oldest">Sort by: Oldest First</option>
          <option value="title">Sort by: Title A-Z</option>
        </select>
      </div>
    </div>
  );
};

export default JobFilterBar;