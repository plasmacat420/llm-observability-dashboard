import { ChevronLeft, ChevronRight, ExternalLink } from 'lucide-react'
import clsx from 'clsx'

function StatusBadge({ status }) {
  return (
    <span className={clsx(
      'inline-flex items-center px-2 py-0.5 rounded text-xs font-medium',
      status === 'success' ? 'bg-emerald-900/40 text-emerald-400 border border-emerald-800/50' : 'bg-red-900/40 text-red-400 border border-red-800/50',
    )}>
      {status}
    </span>
  )
}

function fmt(ts) {
  if (!ts) return '—'
  const d = new Date(ts)
  return d.toLocaleString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

export default function TraceTable({ logs = [], total, page, pages, onPageChange, onRowClick, compact = false }) {
  return (
    <div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-slate-800">
              {['Timestamp', 'Model', 'App', 'Status', 'Latency', 'Cost', 'Tokens', ''].map((h) => (
                <th key={h} className="text-left py-3 px-4 text-xs font-medium text-slate-500 uppercase tracking-wider whitespace-nowrap">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {logs.length === 0 ? (
              <tr>
                <td colSpan={8} className="py-12 text-center text-slate-600">No logs found</td>
              </tr>
            ) : (
              logs.map((log) => (
                <tr
                  key={log.id}
                  onClick={() => onRowClick?.(log)}
                  className="border-b border-slate-800/50 hover:bg-slate-800/40 cursor-pointer transition-colors"
                >
                  <td className="py-3 px-4 text-slate-400 whitespace-nowrap">{fmt(log.timestamp)}</td>
                  <td className="py-3 px-4">
                    <span className="text-violet-400 font-medium">{log.model}</span>
                  </td>
                  <td className="py-3 px-4 text-slate-400">{log.app_name}</td>
                  <td className="py-3 px-4"><StatusBadge status={log.status} /></td>
                  <td className="py-3 px-4 text-slate-300 tabular-nums">{log.latency_ms}ms</td>
                  <td className="py-3 px-4 text-slate-300 tabular-nums">${log.cost_usd?.toFixed(4)}</td>
                  <td className="py-3 px-4 text-slate-400 tabular-nums">{log.total_tokens?.toLocaleString()}</td>
                  <td className="py-3 px-4">
                    <ExternalLink size={14} className="text-slate-600 hover:text-slate-300" />
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {!compact && pages > 1 && (
        <div className="flex items-center justify-between px-4 py-3 border-t border-slate-800">
          <span className="text-xs text-slate-500">{total} total</span>
          <div className="flex items-center gap-2">
            <button
              onClick={() => onPageChange?.(page - 1)}
              disabled={page <= 1}
              className="p-1.5 rounded hover:bg-slate-800 disabled:opacity-40 text-slate-400"
            >
              <ChevronLeft size={14} />
            </button>
            <span className="text-xs text-slate-400">{page} / {pages}</span>
            <button
              onClick={() => onPageChange?.(page + 1)}
              disabled={page >= pages}
              className="p-1.5 rounded hover:bg-slate-800 disabled:opacity-40 text-slate-400"
            >
              <ChevronRight size={14} />
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
