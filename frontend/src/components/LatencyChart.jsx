import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
} from 'recharts'

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-slate-800 border border-slate-700 rounded-lg p-3 text-xs shadow-xl">
      <p className="text-slate-300 font-medium mb-2">{label}</p>
      {payload.map((p) => (
        <div key={p.dataKey} className="flex items-center gap-2 mb-1">
          <span style={{ color: p.color }} className="font-semibold">{p.name}:</span>
          <span className="text-slate-300">{p.value}ms</span>
        </div>
      ))}
    </div>
  )
}

export default function LatencyChart({ data = [] }) {
  const shortLabel = (model) => model.replace('gpt-', '').replace('claude-', 'cl-').replace('-sonnet', '-son')

  const formatted = data.map((d) => ({ ...d, name: shortLabel(d.model) }))

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
      <h3 className="text-sm font-semibold text-slate-300 mb-4">Latency Percentiles by Model</h3>
      {formatted.length === 0 ? (
        <div className="h-48 flex items-center justify-center text-slate-600 text-sm">No data</div>
      ) : (
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={formatted} margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
            <XAxis dataKey="name" tick={{ fill: '#64748b', fontSize: 11 }} axisLine={false} tickLine={false} />
            <YAxis tick={{ fill: '#64748b', fontSize: 11 }} axisLine={false} tickLine={false} tickFormatter={(v) => `${v}ms`} width={55} />
            <Tooltip content={<CustomTooltip />} />
            <Legend wrapperStyle={{ fontSize: 11, color: '#94a3b8' }} />
            <Bar dataKey="p50" name="P50" fill="#6d28d9" radius={[2, 2, 0, 0]} />
            <Bar dataKey="p95" name="P95" fill="#8b5cf6" radius={[2, 2, 0, 0]} />
            <Bar dataKey="p99" name="P99" fill="#a78bfa" radius={[2, 2, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      )}
    </div>
  )
}
