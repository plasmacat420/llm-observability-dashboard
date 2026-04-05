import CostChart from '../components/CostChart'
import LatencyChart from '../components/LatencyChart'
import ErrorRateChart from '../components/ErrorRateChart'
import { useCostData, useLatencyData, useModelsData, useErrorsData, useTokensData } from '../hooks/useAnalytics'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
} from 'recharts'

function TokenChart({ data = [] }) {
  const formatted = data.map((d) => ({ ...d, date: d.date?.slice(5) }))
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
      <h3 className="text-sm font-semibold text-slate-300 mb-4">Token Usage by Day</h3>
      {formatted.length === 0 ? (
        <div className="h-48 flex items-center justify-center text-slate-600 text-sm">No data</div>
      ) : (
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={formatted} margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
            <XAxis dataKey="date" tick={{ fill: '#64748b', fontSize: 11 }} axisLine={false} tickLine={false} />
            <YAxis tick={{ fill: '#64748b', fontSize: 11 }} axisLine={false} tickLine={false} tickFormatter={(v) => `${(v / 1000).toFixed(0)}k`} width={40} />
            <Tooltip
              contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8, fontSize: 12 }}
              labelStyle={{ color: '#94a3b8' }}
            />
            <Legend wrapperStyle={{ fontSize: 11, color: '#94a3b8' }} />
            <Bar dataKey="prompt_tokens" name="Prompt" stackId="a" fill="#6d28d9" radius={[0, 0, 0, 0]} />
            <Bar dataKey="completion_tokens" name="Completion" stackId="a" fill="#a78bfa" radius={[2, 2, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      )}
    </div>
  )
}

export default function Analytics({ dateRange }) {
  const { data: costData } = useCostData(dateRange)
  const { data: latencyData } = useLatencyData(dateRange)
  const { data: modelsData } = useModelsData(dateRange)
  const { data: errorsData } = useErrorsData(dateRange)
  const { data: tokensData } = useTokensData(dateRange)

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-100">Analytics</h1>
        <p className="text-sm text-slate-500 mt-0.5">Deep-dive into cost, latency, and usage patterns</p>
      </div>

      {/* 2×2 chart grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <CostChart data={costData} />
        <LatencyChart data={latencyData} />
        <ErrorRateChart data={errorsData} />
        <TokenChart data={tokensData} />
      </div>

      {/* Model comparison table */}
      {modelsData.length > 0 && (
        <div className="bg-slate-900 border border-slate-800 rounded-xl">
          <div className="px-5 py-4 border-b border-slate-800">
            <h3 className="text-sm font-semibold text-slate-300">Model Comparison</h3>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-800">
                  {['Model', 'Calls', '% of Total', 'Total Cost', 'Avg Cost/Call'].map((h) => (
                    <th key={h} className="text-left py-3 px-4 text-xs font-medium text-slate-500 uppercase tracking-wider">
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {modelsData.map((row) => (
                  <tr key={row.model} className="border-b border-slate-800/50 hover:bg-slate-800/30">
                    <td className="py-3 px-4 text-violet-400 font-medium">{row.model}</td>
                    <td className="py-3 px-4 text-slate-300 tabular-nums">{row.calls.toLocaleString()}</td>
                    <td className="py-3 px-4">
                      <div className="flex items-center gap-2">
                        <div className="w-24 bg-slate-800 rounded-full h-1.5">
                          <div className="bg-violet-500 h-1.5 rounded-full" style={{ width: `${row.pct}%` }} />
                        </div>
                        <span className="text-slate-400 text-xs tabular-nums">{row.pct}%</span>
                      </div>
                    </td>
                    <td className="py-3 px-4 text-slate-300 tabular-nums">${row.cost_usd.toFixed(4)}</td>
                    <td className="py-3 px-4 text-slate-400 tabular-nums">
                      ${row.calls > 0 ? (row.cost_usd / row.calls).toFixed(5) : '0.00000'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
