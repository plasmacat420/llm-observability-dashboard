import { DollarSign, Zap, AlertTriangle, Layers, Activity, Cpu } from 'lucide-react'
import { Link } from 'react-router-dom'
import MetricCard from '../components/MetricCard'
import CostChart from '../components/CostChart'
import ModelPieChart from '../components/ModelPieChart'
import TraceTable from '../components/TraceTable'
import TraceDrawer from '../components/TraceDrawer'
import { useSummary, useCostData, useModelsData } from '../hooks/useAnalytics'
import { useLogs } from '../hooks/useLogs'
import { useState } from 'react'

function fmt(n, prefix = '', suffix = '') {
  if (n == null) return '—'
  if (n >= 1_000_000) return `${prefix}${(n / 1_000_000).toFixed(1)}M${suffix}`
  if (n >= 1_000) return `${prefix}${(n / 1_000).toFixed(1)}k${suffix}`
  return `${prefix}${(n % 1 !== 0) ? n.toFixed(2) : n}${suffix}`
}

export default function Dashboard({ dateRange }) {
  const { data: summary, loading: sLoading } = useSummary(dateRange)
  const { data: costData } = useCostData(dateRange)
  const { data: modelsData } = useModelsData(dateRange)
  const { logs, loading: logsLoading } = useLogs({ ...dateRange, page_size: 10 })
  const [selectedLog, setSelectedLog] = useState(null)

  const metrics = summary || {}

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-100">Dashboard</h1>
        <p className="text-sm text-slate-500 mt-0.5">Overview of your LLM usage and performance</p>
      </div>

      {/* Metric cards */}
      <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        <MetricCard
          label="Total Calls"
          value={sLoading ? '…' : (metrics.calls_today?.toLocaleString() ?? '0')}
          change={metrics.calls_change_pct}
          icon={Activity}
          color="violet"
        />
        <MetricCard
          label="Total Cost"
          value={sLoading ? '…' : `$${(metrics.cost_today ?? 0).toFixed(3)}`}
          change={metrics.cost_change_pct}
          icon={DollarSign}
          color="emerald"
        />
        <MetricCard
          label="Avg Latency"
          value={sLoading ? '…' : `${Math.round(metrics.avg_latency_ms ?? 0)}ms`}
          icon={Zap}
          color="amber"
        />
        <MetricCard
          label="Error Rate"
          value={sLoading ? '…' : `${(metrics.error_rate_pct ?? 0).toFixed(1)}%`}
          icon={AlertTriangle}
          color="red"
        />
        <MetricCard
          label="Total Tokens"
          value={sLoading ? '…' : fmt(metrics.total_tokens)}
          icon={Layers}
          color="blue"
        />
        <MetricCard
          label="All-time Calls"
          value={sLoading ? '…' : (metrics.total_calls?.toLocaleString() ?? '0')}
          icon={Cpu}
          color="cyan"
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <CostChart data={costData} />
        <ModelPieChart data={modelsData} />
      </div>

      {/* Recent traces */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl">
        <div className="flex items-center justify-between px-5 py-4 border-b border-slate-800">
          <h3 className="text-sm font-semibold text-slate-300">Recent Traces</h3>
          <Link to="/traces" className="text-xs text-violet-400 hover:text-violet-300">View all →</Link>
        </div>
        {logsLoading ? (
          <div className="py-12 text-center text-slate-600 text-sm">Loading…</div>
        ) : (
          <TraceTable logs={logs} compact onRowClick={setSelectedLog} />
        )}
      </div>

      {selectedLog && <TraceDrawer log={selectedLog} onClose={() => setSelectedLog(null)} />}
    </div>
  )
}
