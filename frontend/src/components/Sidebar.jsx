import { NavLink } from 'react-router-dom'
import { BarChart2, FileText, Layers, MapPin, Database } from 'lucide-react'
import { useEffect, useState } from 'react'
import { fetchStats } from '../api'

const NAV = [
  { path: '/overview', icon: BarChart2, label: 'Overview' },
  { path: '/analysis', icon: FileText, label: 'Text Analysis' },
  { path: '/topics', icon: Layers, label: 'Topic Explorer' },
  { path: '/entities', icon: MapPin, label: 'Entity Map' },
]

const SENTIMENT_COLOR = {
  positive: '#22c55e',
  neutral: '#64748b',
  negative: '#ef4444',
}

export default function Sidebar() {
  const [stats, setStats] = useState(null)

  useEffect(() => {
    fetchStats().then(setStats).catch(() => {})
  }, [])

  return (
    <aside className="w-60 bg-slate-900 flex flex-col flex-shrink-0 overflow-y-auto">
      {/* Header */}
      <div className="p-5 border-b border-slate-700/60">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center flex-shrink-0">
            <Database size={15} className="text-white" />
          </div>
          <div>
            <p className="text-white text-sm font-semibold leading-tight">NLP Analytics</p>
            <p className="text-slate-400 text-xs">Text Intelligence</p>
          </div>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 p-3 space-y-0.5">
        <p className="text-slate-500 text-xs font-semibold uppercase tracking-wider px-3 py-2">
          Pages
        </p>
        {NAV.map(({ path, icon: Icon, label }) => (
          <NavLink
            key={path}
            to={path}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-all duration-150 ${
                isActive
                  ? 'bg-indigo-600 text-white font-medium'
                  : 'text-slate-400 hover:text-white hover:bg-slate-800'
              }`
            }
          >
            <Icon size={15} />
            {label}
          </NavLink>
        ))}
      </nav>

      {/* Dataset stats */}
      <div className="p-3 border-t border-slate-700/60">
        <p className="text-slate-500 text-xs font-semibold uppercase tracking-wider px-3 py-2">
          Dataset
        </p>
        {stats ? (
          <div className="space-y-1 px-3">
            <StatRow label="Reviews" value={stats.total_reviews.toLocaleString()} />
            <StatRow label="Range" value={`${stats.date_min} – ${stats.date_max}`} />
            <StatRow label="Avg Rating" value={`${stats.avg_rating} ★`} />
            <div className="mt-3 space-y-1">
              {Object.entries(stats.sentiment_counts).map(([s, count]) => (
                <div key={s} className="flex items-center gap-2">
                  <div
                    className="w-2 h-2 rounded-full flex-shrink-0"
                    style={{ backgroundColor: SENTIMENT_COLOR[s] }}
                  />
                  <span className="text-slate-400 text-xs capitalize flex-1">{s}</span>
                  <span className="text-slate-300 text-xs font-medium">{count}</span>
                </div>
              ))}
            </div>
          </div>
        ) : (
          <p className="text-slate-600 text-xs px-3">Run preprocess.py first</p>
        )}
      </div>
    </aside>
  )
}

function StatRow({ label, value }) {
  return (
    <div className="flex justify-between items-baseline">
      <span className="text-slate-500 text-xs">{label}</span>
      <span className="text-slate-300 text-xs font-medium text-right">{value}</span>
    </div>
  )
}
