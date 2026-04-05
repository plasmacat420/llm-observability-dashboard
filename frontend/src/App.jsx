import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Sidebar from './components/Sidebar'
import Dashboard from './pages/Dashboard'
import Traces from './pages/Traces'
import Analytics from './pages/Analytics'
import Alerts from './pages/Alerts'
import { useState } from 'react'
import { Calendar } from 'lucide-react'

const RANGES = [
  { label: 'Last 24h', days: 1 },
  { label: '7 days', days: 7 },
  { label: '30 days', days: 30 },
]

function getDateRange(days) {
  const end = new Date()
  const start = new Date()
  start.setDate(start.getDate() - days)
  return {
    start_date: start.toISOString().slice(0, 10),
    end_date: end.toISOString().slice(0, 10),
  }
}

export default function App() {
  const [rangeIdx, setRangeIdx] = useState(2)
  const dateRange = getDateRange(RANGES[rangeIdx].days)

  return (
    <BrowserRouter basename={import.meta.env.VITE_BASE_URL || '/'}>
      <div className="flex min-h-screen bg-slate-950">
        <Sidebar />
        <div className="flex-1 ml-60 flex flex-col min-h-screen">
          {/* Top bar */}
          <header className="sticky top-0 z-10 flex items-center justify-between px-6 py-3 bg-slate-950/80 backdrop-blur border-b border-slate-800/50">
            <div className="text-sm text-slate-500">LLM Observatory</div>
            <div className="flex items-center gap-1 bg-slate-800 rounded-lg p-1">
              <Calendar size={14} className="text-slate-500 ml-2" />
              {RANGES.map((r, i) => (
                <button
                  key={r.label}
                  onClick={() => setRangeIdx(i)}
                  className={`px-3 py-1 text-xs rounded-md transition-colors ${
                    i === rangeIdx
                      ? 'bg-violet-600 text-white font-medium'
                      : 'text-slate-400 hover:text-slate-200'
                  }`}
                >
                  {r.label}
                </button>
              ))}
            </div>
          </header>

          {/* Page content */}
          <main className="flex-1 p-6">
            <Routes>
              <Route path="/" element={<Dashboard dateRange={dateRange} />} />
              <Route path="/traces" element={<Traces dateRange={dateRange} />} />
              <Route path="/analytics" element={<Analytics dateRange={dateRange} />} />
              <Route path="/alerts" element={<Alerts />} />
            </Routes>
          </main>
        </div>
      </div>
    </BrowserRouter>
  )
}
