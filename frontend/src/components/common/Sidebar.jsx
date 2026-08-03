import React from 'react';
import { 
  LayoutDashboard, 
  Briefcase, 
  Sparkles, 
  FileText, 
  MessageSquare, 
  Users, 
  BarChart3 
} from 'lucide-react';

const navigation = [
  { name: 'Dashboard', icon: LayoutDashboard, active: true },
  { name: 'Jobs', icon: Briefcase, active: false },
  { name: 'AI Intelligence', icon: Sparkles, active: false },
  { name: 'Resume Studio', icon: FileText, active: false },
  { name: 'AI Chatbot', icon: MessageSquare, active: false },
  { name: 'Recruiters & Outreach', icon: Users, active: false },
  { name: 'Applications & Analytics', icon: BarChart3, active: false },
];

export default function Sidebar() {
  return (
    <aside className="w-64 bg-slate-900 text-slate-100 flex flex-col h-screen fixed left-0 top-0 z-30 border-r border-slate-800">
      <div className="p-6 border-b border-slate-800">
        <h1 className="text-xl font-bold bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent">
          Job Engine
        </h1>
        <p className="text-xs text-slate-400 mt-1">Intelligence Platform</p>
      </div>

      <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
        {navigation.map((item) => {
          const Icon = item.icon;
          return (
            <button
              key={item.name}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                item.active
                  ? 'bg-indigo-600 text-white'
                  : 'text-slate-400 hover:bg-slate-800 hover:text-slate-200'
              }`}
            >
              <Icon className="w-5 h-5" />
              <span>{item.name}</span>
            </button>
          );
        })}
      </nav>

      <div className="p-4 border-t border-slate-800 text-xs text-slate-500 text-center">
        v1.0.0 • Develop Branch
      </div>
    </aside>
  );
}