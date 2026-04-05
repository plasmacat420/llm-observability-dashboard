import { X, Copy, Check, ChevronDown, ChevronUp } from 'lucide-react'
import { useState } from 'react'
import clsx from 'clsx'

function CopyBtn({ text }) {
  const [copied, setCopied] = useState(false)
  const copy = () => {
    navigator.clipboard.writeText(text).then(() => {
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    })
  }
  return (
    <button onClick={copy} className="p-1 rounded hover:bg-slate-700 text-slate-500 hover:text-slate-300 transition-colors">
      {copied ? <Check size={12} className="text-emerald-400" /> : <Copy size={12} />}
    </button>
  )
}

function Expandable({ label, text }) {
  const [expanded, setExpanded] = useState(false)
  const preview = text?.slice(0, 200)
  const hasMore = text?.length > 200

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-slate-500 uppercase tracking-wider">{label}</span>
        <CopyBtn text={text || ''} />
      </div>
      <div className="bg-slate-800/50 rounded-lg p-3 text-xs text-slate-300 font-mono leading-relaxed border border-slate-700/50">
        <pre className="whitespace-pre-wrap break-words">
          {expanded ? text : preview}
          {hasMore && !expanded && '...'}
        </pre>
        {hasMore && (
          <button
            onClick={() => setExpanded(!expanded)}
            className="mt-2 flex items-center gap-1 text-violet-400 hover:text-violet-300 text-xs"
          >
            {expanded ? <><ChevronUp size={12} /> Show less</> : <><ChevronDown size={12} /> Show more</>}
          </button>
        )}
      </div>
    </div>
  )
}

const COST_RATES = {
  'gpt-4o': { prompt: 0.005, completion: 0.015 },
  'gpt-4o-mini': { prompt: 0.000150, completion: 0.000600 },
  'gpt-3.5-turbo': { prompt: 0.0005, completion: 0.0015 },
  'claude-3-5-sonnet': { prompt: 0.003, completion: 0.015 },
  'claude-3-haiku': { prompt: 0.00025, completion: 0.00125 },
  'llama-3.3-70b': { prompt: 0.00059, completion: 0.00079 },
}

export default function TraceDrawer({ log, onClose }) {
  if (!log) return null

  const rates = COST_RATES[log.model] || { prompt: 0.002, completion: 0.002 }
  const promptCost = (log.prompt_tokens / 1000) * rates.prompt
  const completionCost = (log.completion_tokens / 1000) * rates.completion

  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 bg-black/50 z-30"
        onClick={onClose}
      />

      {/* Drawer */}
      <div className="fixed right-0 top-0 h-screen w-[520px] bg-slate-900 border-l border-slate-800 z-40 flex flex-col shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-slate-800">
          <div>
            <h2 className="text-sm font-semibold text-slate-200">Trace Detail</h2>
            <p className="text-xs text-slate-500 font-mono mt-0.5">{log.id}</p>
          </div>
          <button onClick={onClose} className="p-1.5 rounded hover:bg-slate-800 text-slate-400 hover:text-slate-200">
            <X size={16} />
          </button>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-5 space-y-5">
          {/* Meta */}
          <div className="grid grid-cols-2 gap-3">
            {[
              ['Model', <span className="text-violet-400">{log.model}</span>],
              ['Provider', log.provider],
              ['Status', <span className={log.status === 'success' ? 'text-emerald-400' : 'text-red-400'}>{log.status}</span>],
              ['App', log.app_name],
              ['Latency', `${log.latency_ms}ms`],
              ['Total Cost', `$${log.cost_usd?.toFixed(6)}`],
              ['Timestamp', new Date(log.timestamp).toLocaleString()],
              ['Total Tokens', log.total_tokens?.toLocaleString()],
            ].map(([k, v]) => (
              <div key={k} className="bg-slate-800/50 rounded-lg p-3 border border-slate-700/50">
                <div className="text-xs text-slate-500 mb-1">{k}</div>
                <div className="text-sm text-slate-200">{v}</div>
              </div>
            ))}
          </div>

          {/* Cost breakdown */}
          <div className="bg-slate-800/30 rounded-lg p-4 border border-slate-700/50">
            <div className="text-xs font-medium text-slate-500 uppercase tracking-wider mb-3">Cost Breakdown</div>
            <div className="space-y-2 text-xs">
              <div className="flex justify-between">
                <span className="text-slate-400">Prompt: {log.prompt_tokens?.toLocaleString()} tokens × ${rates.prompt}/1k</span>
                <span className="text-slate-200">${promptCost.toFixed(6)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Completion: {log.completion_tokens?.toLocaleString()} tokens × ${rates.completion}/1k</span>
                <span className="text-slate-200">${completionCost.toFixed(6)}</span>
              </div>
              <div className="flex justify-between border-t border-slate-700 pt-2 font-medium">
                <span className="text-slate-300">Total</span>
                <span className="text-violet-400">${(promptCost + completionCost).toFixed(6)}</span>
              </div>
            </div>
          </div>

          {/* Tags */}
          {log.tags?.length > 0 && (
            <div>
              <div className="text-xs font-medium text-slate-500 uppercase tracking-wider mb-2">Tags</div>
              <div className="flex flex-wrap gap-2">
                {log.tags.map((tag) => (
                  <span key={tag} className="px-2 py-1 bg-violet-900/30 text-violet-300 text-xs rounded border border-violet-800/50">
                    {tag}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Error */}
          {log.error_message && (
            <div className="bg-red-900/20 border border-red-800/50 rounded-lg p-3">
              <div className="text-xs font-medium text-red-400 mb-1">Error</div>
              <p className="text-xs text-red-300">{log.error_message}</p>
            </div>
          )}

          {/* Prompt */}
          {log.prompt && <Expandable label="Prompt" text={log.prompt} />}

          {/* Response */}
          {log.response && <Expandable label="Response" text={log.response} />}

          {/* Metadata */}
          {log.metadata && Object.keys(log.metadata).length > 0 && (
            <div>
              <div className="text-xs font-medium text-slate-500 uppercase tracking-wider mb-2">Metadata</div>
              <pre className="bg-slate-800/50 rounded-lg p-3 text-xs text-slate-400 font-mono border border-slate-700/50 overflow-x-auto">
                {JSON.stringify(log.metadata, null, 2)}
              </pre>
            </div>
          )}
        </div>
      </div>
    </>
  )
}
