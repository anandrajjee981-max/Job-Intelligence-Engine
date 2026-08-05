import React from 'react';
import Sidebar from './components/common/Sidebar';
import Navbar from './components/common/Navbar';
import Dashboard from './components/dashboard/Dashboard';

export default function App() {
  return (
    <div className="min-h-screen bg-slate-50 font-sans">
      {/* Fixed Sidebar */}
      <Sidebar />

      {/* Main Wrapper */}
      <div className="pl-64">
        {/* Fixed Top Navbar */}
        <Navbar />

        {/* Dynamic Page Content */}
        <main className="pt-20 px-8 pb-12">
          <Dashboard />
        </main>
      </div>
    </div>
  );
}