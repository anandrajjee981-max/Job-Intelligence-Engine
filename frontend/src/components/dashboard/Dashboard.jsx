import React, { useState, useEffect } from "react";
import {
  Briefcase,
  Sparkles,
  CheckCircle2,
  Clock,
  TrendingUp,
  Plus,
  Send,
  FileText,
} from "lucide-react";

// Import real backend filtered job data
import filteredJobsData from "../../data/filtered_jobs.json";

export default function Dashboard() {
  const [jobs, setJobs] = useState([]);
  const [metrics, setMetrics] = useState({
    totalJobs: 0,
    avgScore: 0,
    applicationsSent: 0,
  });

  useEffect(() => {
    // Process real backend data
    const realJobs = Array.isArray(filteredJobsData) ? filteredJobsData : [];
    setJobs(realJobs);

    if (realJobs.length > 0) {
      // Compute accurate average match score from backend calculations
      const totalScore = realJobs.reduce(
        (acc, job) => acc + (job.match_score || 0),
        0,
      );
      const avg = Math.round(totalScore / realJobs.length);

      setMetrics({
        totalJobs: realJobs.length,
        avgScore: avg,
        applicationsSent:
          realJobs.filter((j) => j.status === "Applied").length || 0,
      });
    }
  }, []);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">
            Dashboard Overview
          </h2>
          <p className="text-sm text-slate-500">
            Welcome back, Gauri! Live summary powered by backend data engine.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 font-medium text-sm transition-colors shadow-sm">
            <Plus className="w-4 h-4" /> Quick Action
          </button>
        </div>
      </div>

      {/* Accurate Statistics Cards from Backend */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="p-5 bg-white rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs text-slate-500 font-medium">
              Total Shortlisted Jobs
            </p>
            <p className="text-2xl font-bold text-slate-900 mt-1">
              {metrics.totalJobs}
            </p>
            <p className="text-xs text-emerald-600 mt-1 flex items-center gap-1 font-medium">
              <TrendingUp className="w-3 h-3" /> Filtered by backend engine
            </p>
          </div>
          <div className="p-3 bg-blue-50 text-blue-600 rounded-lg">
            <Briefcase className="w-6 h-6" />
          </div>
        </div>

        <div className="p-5 bg-white rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs text-slate-500 font-medium">
              AI Match Score Avg.
            </p>
            <p className="text-2xl font-bold text-slate-900 mt-1">
              {metrics.avgScore}%
            </p>
            <p className="text-xs text-emerald-600 mt-1 flex items-center gap-1 font-medium">
              <Sparkles className="w-3 h-3" /> Computed algorithmically
            </p>
          </div>
          <div className="p-3 bg-purple-50 text-purple-600 rounded-lg">
            <Sparkles className="w-6 h-6" />
          </div>
        </div>

        <div className="p-5 bg-white rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs text-slate-500 font-medium">
              Applications Sent
            </p>
            <p className="text-2xl font-bold text-slate-900 mt-1">
              {metrics.applicationsSent}
            </p>
            <p className="text-xs text-slate-500 mt-1">Real-time status</p>
          </div>
          <div className="p-3 bg-emerald-50 text-emerald-600 rounded-lg">
            <Send className="w-6 h-6" />
          </div>
        </div>

        <div className="p-5 bg-white rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs text-slate-500 font-medium">Engine Status</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">Active</p>
            <p className="text-xs text-emerald-600 mt-1 font-medium">
              Pipeline execution ready
            </p>
          </div>
          <div className="p-3 bg-amber-50 text-amber-600 rounded-lg">
            <Clock className="w-6 h-6" />
          </div>
        </div>
      </div>

      {/* Real Jobs List from Backend */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-white rounded-xl border border-slate-200 shadow-sm p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-slate-900">
              Recent Processed Jobs
            </h3>
            <span className="text-xs font-medium text-slate-400">
              Total: {jobs.length}
            </span>
          </div>

          <div className="space-y-3">
            {jobs.length > 0 ? (
              jobs.slice(0, 5).map((job, idx) => (
                <div
                  key={job.id || idx}
                  className="flex items-center justify-between p-3.5 rounded-lg border border-slate-100 hover:border-slate-200 bg-slate-50/50 transition-all"
                >
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-lg bg-indigo-100 text-indigo-700 font-bold flex items-center justify-center text-sm uppercase">
                      {job.company
                        ? job.company[0]
                        : job.title
                          ? job.title[0]
                          : "J"}
                    </div>
                    <div>
                      <h4 className="text-sm font-medium text-slate-800">
                        {job.title || "Job Opening"}
                      </h4>
                      <p className="text-xs text-slate-500">
                        {job.company || "Unknown Company"} •{" "}
                        {job.location || "Remote"} • Role:{" "}
                        <span className="font-semibold text-slate-700">
                          {job.role || "Unassigned"}
                        </span>
                      </p>
                    </div>
                  </div>
                  <div className="text-right">
                    <span className="inline-block px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-700">
                      {job.match_score !== undefined
                        ? `${Math.round(job.match_score)}% Match`
                        : "N/A"}
                    </span>
                  </div>
                </div>
              ))
            ) : (
              <p className="text-sm text-slate-500 text-center py-4">
                No filtered jobs found.
              </p>
            )}
          </div>
        </div>

        {/* AI Analysis Sidebar */}
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5 space-y-4">
          <h3 className="font-semibold text-slate-900">Backend Logic Config</h3>
          <div className="p-4 bg-indigo-50 border border-indigo-100 rounded-lg space-y-2">
            <div className="flex items-center gap-2 text-indigo-900 font-medium text-sm">
              <Sparkles className="w-4 h-4 text-indigo-600" />
              <span>Keyword & Relevance Scorer</span>
            </div>
            <p className="text-xs text-indigo-700 leading-relaxed">
              Jobs are filtered through `filtering/keyword_filter.py` and scored
              using `filtering/scorer.py` against taxonomy roles.
            </p>
          </div>

          <h4 className="text-xs font-semibold uppercase text-slate-400 tracking-wider pt-2">
            Quick Actions
          </h4>
          <div className="space-y-2">
            <button className="w-full flex items-center gap-3 p-2.5 rounded-lg border border-slate-200 hover:bg-slate-50 text-xs font-medium text-slate-700 transition-colors">
              <FileText className="w-4 h-4 text-slate-500" /> Upload New Resume
            </button>
            <button className="w-full flex items-center gap-3 p-2.5 rounded-lg border border-slate-200 hover:bg-slate-50 text-xs font-medium text-slate-700 transition-colors">
              <CheckCircle2 className="w-4 h-4 text-slate-500" /> Run Skill Gap
              Analysis
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
