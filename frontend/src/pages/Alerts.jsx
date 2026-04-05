import { useState } from 'react'
import { Bell, Plus, Trash2, AlertTriangle, CheckCircle, ToggleLeft, ToggleRight } from 'lucide-react'
import { useAlerts } from '../hooks/useAlerts'
import AlertForm from '../components/AlertForm'
import clsx from 'clsx'

const METRIC_LABELS = {
  cost_per_hour: 'Cost / Hour',
  error_rate: 'Error Rate',
  latency_p95: 'P95 Latency',
  total_tokens: 'Total Tokens',
}

const OP_LABELS = { gt: '>', lt: '<', gte: '≥', lte: '≤' }

export default function Alerts() {
  const { alerts, evaluation, loading, createAlert, deleteAlert, updateAlert } = useAlerts()
  const [showForm, setShowForm] = useState(false)

  const getEval = (id) => evaluation.find((e) => e.id === id)

  const handleCreate = async (rule) => {
    await createAlert(rule)
    setShowForm(false)
  }

  const toggleEnabled = async (alert) => {
    await updateAlert(alert.id, { ...alert, enabled: !alert.enabled })
  }

  return (
    <div className="space-y-6">
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-xl font-semibold text-slate-100">Alerts</h1>
          <p className="text-sm text-slate-500 mt-0.5">Rule-based alerting on cost, latency, and error rate</p>
        </div>
        <button
          onClick={() => setShowForm(true)}
          className="flex items-center gap-2 px-4 py-2 bg-violet-600 hover:bg-violet-500 text-white text-sm font-medium rounded-lg transition-colors"
        >
          <Plus size={14} />
          New Alert
        </button>
      </div>

      {loading ? (
        <div className="py-16 text-center text-slate-600">Loading…</div>
      ) : alerts.length === 0 ? (
        <div className="bg-slate-900 border border-slate-800 rounded-xl py-16 text-center">
          <Bell size={32} className="text-slate-700 mx-auto mb-3" />
          <p className="text-slate-500 text-sm">No alert rules yet</p>
          <button
            onClick={() => setShowForm(true)}
            className="mt-4 text-violet-400 hover:text-violet-300 text-sm"
          >
            Create your first alert
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {alerts.map((alert) => {
            const ev = getEval(alert.id)
            const triggered = ev?.triggered
            return (
              <div
                key={alert.id}
                className={clsx(
                  'bg-slate-900 border rounded-xl p-5 transition-colors',
                  triggered ? 'border-red-700/60' : 'border-slate-800',
                  !alert.enabled && 'opacity-60',
                )}
              >
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center gap-2">
                    {triggered ? (
                      <AlertTriangle size={16} className="text-red-400 flex-shrink-0" />
                    ) : (
                      <CheckCircle size={16} className={alert.enabled ? 'text-emerald-400 flex-shrink-0' : 'text-slate-600 flex-shrink-0'} />
                    )}
                    <div>
                      <h3 className="text-sm font-semibold text-slate-200">{alert.name}</h3>
                      {triggered && (
                        <span className="text-xs text-red-400 font-medium">TRIGGERED</span>
                      )}
                    </div>
                  </div>
                  <div className="flex items-center gap-1">
                    <button
                      onClick={() => toggleEnabled(alert)}
                      className="p-1.5 rounded hover:bg-slate-800 text-slate-500 hover:text-slate-300"
                      title={alert.enabled ? 'Disable' : 'Enable'}
                    >
                      {alert.enabled ? <ToggleRight size={16} className="text-violet-400" /> : <ToggleLeft size={16} />}
                    </button>
                    <button
                      onClick={() => deleteAlert(alert.id)}
                      className="p-1.5 rounded hover:bg-red-900/30 text-slate-500 hover:text-red-400"
                    >
                      <Trash2 size={14} />
                    </button>
                  </div>
                </div>

                <div className="space-y-2 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="text-slate-500">Condition</span>
                    <span className="text-slate-300 font-mono">
                      {METRIC_LABELS[alert.metric] || alert.metric} {OP_LABELS[alert.operator] || alert.operator} {alert.threshold}
                    </span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-slate-500">Window</span>
                    <span className="text-slate-300">{alert.window_minutes}min</span>
                  </div>
                  {ev && (
                    <div className="flex items-center justify-between">
                      <span className="text-slate-500">Current Value</span>
                      <span className={clsx('font-medium tabular-nums', triggered ? 'text-red-400' : 'text-emerald-400')}>
                        {ev.current_value?.toFixed(4)}
                      </span>
                    </div>
                  )}
                  <div className="flex items-center justify-between">
                    <span className="text-slate-500">Status</span>
                    <span className={clsx('px-2 py-0.5 rounded text-xs font-medium', {
                      'bg-emerald-900/40 text-emerald-400 border border-emerald-800/50': alert.enabled && !triggered,
                      'bg-red-900/40 text-red-400 border border-red-800/50': triggered,
                      'bg-slate-800 text-slate-500 border border-slate-700': !alert.enabled,
                    })}>
                      {!alert.enabled ? 'disabled' : triggered ? 'triggered' : 'active'}
                    </span>
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      )}

      {showForm && <AlertForm onSubmit={handleCreate} onClose={() => setShowForm(false)} />}
    </div>
  )
}
