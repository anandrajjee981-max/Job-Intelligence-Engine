import React from 'react';
import { Sun, Bell, User, Search } from 'lucide-react';

export default function Navbar() {
  return (
    <header className="h-16 bg-white border-b border-slate-200 fixed top-0 right-0 left-64 z-20 px-6 flex items-center justify-between">
      {/* Search Bar */}
      <div className="relative w-80">
        <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
        <input
          type="text"
          placeholder="Search jobs, skills, or analytics..."
          className="w-full pl-9 pr-4 py-2 bg-slate-100 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
        />
      </div>

      {/* Right Controls */}
      <div className="flex items-center gap-4">
        {/* Theme Toggle */}
        <button 
          className="p-2 text-slate-600 hover:bg-slate-100 rounded-lg transition-colors"
          title="Toggle Theme"
        >
          <Sun className="w-5 h-5" />
        </button>

        {/* Notifications */}
        <button 
          className="p-2 text-slate-600 hover:bg-slate-100 rounded-lg transition-colors relative"
          title="Notifications"
        >
          <Bell className="w-5 h-5" />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-indigo-600 rounded-full"></span>
        </button>

        <div className="h-6 w-px bg-slate-200"></div>

        {/* User Profile Dropdown */}
        <div className="flex items-center gap-3 cursor-pointer hover:opacity-80 transition-opacity">
          <div className="w-9 h-9 rounded-full bg-indigo-600 text-white flex items-center justify-center font-semibold text-sm">
            G
          </div>
          <div className="text-left hidden sm:block">
            <p className="text-sm font-medium text-slate-800">Gauri</p>
            <p className="text-xs text-slate-500">Team Lead</p>
          </div>
        </div>
      </div>
    </header>
  );
}