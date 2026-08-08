import React, { useState } from 'react';
import Sidebar from './components/common/Sidebar';
import Navbar from './components/common/Navbar';
import Dashboard from './components/dashboard/Dashboard';
import JobsPage from './components/jobs/JobsPage';
import AiIntelligenceView from './features/AiInteelligence';

export default function App() {
  // 1. Declare state to keep track of active page ('dashboard' or 'jobs')
  const [activePage, setActivePage] = useState('dashboard');

  return (
    <div className="min-h-screen bg-slate-50 font-sans">
      {/* 2. Pass activePage and setActivePage as props into Sidebar */}
      <Sidebar activePage={activePage} setActivePage={setActivePage} />

      {/* Main Wrapper */}
      <div className="pl-64">
        {/* Fixed Top Navbar */}
        <Navbar />

        3. Conditionally render JobsPage or Dashboard depending on state
        <main className="pt-20 px-8 pb-12">
          {activePage === 'jobs' ? (
            <JobsPage />
          ) : activePage === 'ai-intelligence' ? (
            <AiIntelligenceView />
          ) : (
            <Dashboard />
          )}
        </main>
      </div>
    </div>
  );
}