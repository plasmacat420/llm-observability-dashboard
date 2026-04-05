import { useState } from 'react'
import { X } from 'lucide-react'

const METRICS = [
  { value: 'cost_per_hour', label: 'Cost per Hour ($)' },
  { value: 'error_rate', label: 'Error Rate (%)' },
  { value: 'latency_p95', label: 'P95 Latency (ms)' },
  { value: 'total_tokens', label: 'Total Tokens' },
]

const OPERATORS = [
  { value: 'gt', label: '> Greater than' },
  { value: 'gte', label: '>= Greater or equal' },
  { value: 'lt', label: '< Less than' },
  { value: 'lte', label: '<= Less or equal' },
]

const WINDOWS = [
  { value: 15, label: '15 minutes' },
  { value: 30, label: '30 minutes' },
  { value: 60, label: '1 hour' },
  { value: 120, label: '2 hours' },
  { value: 1440, label: '24 hours' },
]

const inputCls = 'w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-violet-500 focus:ring-1 focus:ring-violet-500/50'

export default function AlertForm({ onSubmit, onClose }) {
  const [form, setForm] = useState({
    name: '',
    metric: 'cost_per_hour',
    operator: 'gt',
    threshold: '',
    window_minutes: 60,
    enabled: true,
  })

  const set = (k, v) => setForm((f) => ({ ...f, [k]: v }))

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!form.name || !form.threshold) return
    onSubmit({ ...form, threshold: parseFloat(form.threshold) })
  }

  return (
    <>
      <div className="fixed inset-0 bg-black/60 z-40" onClick={onClose} />
      <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
        <div className="bg-slate-900 border border-slate-700 rounded-xl w-full max-w-md shadow-2xl">
          <div className="flex items-center justify-between px-5 py-4 border-b border-slate-800">
            <h2 className="text-sm font-semibold text-slate-200">New Alert Rule</h2>
            <button onClick={onClose} className="p-1 rounded hover:bg-slate-800 text-slate-400">
              <X size={16} />
            </button>
          </div>

          <form onSubmit={handleSubmit} className="p-5 space-y-4">
            <div>
              <label className="block text-xs text-slate-500 mb-1.5">Rule Name</label>
              <input
                className={inputCls}
                placeholder="e.g. High cost alert"
                value={form.name}
                onChange={(e) => set('name', e.target.value)}
                required
              />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs text-slate-500 mb-1.5">Metric</label>
                <select className={inputCls} value={form.metric} onChange={(e) => set('metric', e.target.value)}>
                  {METRICS.map((m) => <option key={m.value} value={m.value}>{m.label}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-xs text-slate-500 mb-1.5">Operator</label>
                <select className={inputCls} value={form.operator} onChange={(e) => set('operator', e.target.value)}>
                  {OPERATORS.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
                </select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs text-slate-500 mb-1.5">Threshold</label>
                <input
                  className={inputCls}
                  type="number"
                  step="any"
                  placeholder="0.00"
                  value={form.threshold}
                  onChange={(e) => set('threshold', e.target.value)}
                  required
                />
              </div>
              <div>
                <label className="block text-xs text-slate-500 mb-1.5">Time Window</label>
                <select className={inputCls} value={form.window_minutes} onChange={(e) => set('window_minutes', parseInt(e.target.value))}>
                  {WINDOWS.map((w) => <option key={w.value} value={w.value}>{w.label}</option>)}
                </select>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={() => set('enabled', !form.enabled)}
                className={`relative w-10 h-5 rounded-full transition-colors ${form.enabled ? 'bg-violet-600' : 'bg-slate-700'}`}
              >
                <span className={`absolute top-0.5 left-0.5 w-4 h-4 bg-white rounded-full transition-transform ${form.enabled ? 'translate-x-5' : ''}`} />
              </button>
              <span className="text-sm text-slate-400">Enable alert</span>
            </div>

            <div className="flex gap-3 pt-2">
              <button type="button" onClick={onClose} className="flex-1 px-4 py-2 text-sm text-slate-400 bg-slate-800 hover:bg-slate-700 rounded-lg transition-colors">
                Cancel
              </button>
              <button type="submit" className="flex-1 px-4 py-2 text-sm text-white bg-violet-600 hover:bg-violet-500 rounded-lg transition-colors font-medium">
                Create Alert
              </button>
            </div>
          </form>
        </div>
      </div>
    </>
  )
}
