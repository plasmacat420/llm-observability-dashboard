import { useState } from 'react'
import { Search, Filter } from 'lucide-react'
import TraceTable from '../components/TraceTable'
import TraceDrawer from '../components/TraceDrawer'
import { useLogs } from '../hooks/useLogs'

const selectCls = 'bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-300 focus:outline-none focus:border-violet-500'

export default function Traces({ dateRange }) {
  const [filters, setFilters] = useState({})
  const [page, setPage] = useState(1)
  const [selectedLog, setSelectedLog] = useState(null)

  const { logs, total, pages, loading } = useLogs({
    ...dateRange,
    ...filters,
    page,
    page_size: 50,
  })

  const set = (k, v) => {
    setFilters((f) => ({ ...f, [k]: v || undefined }))
    setPage(1)
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-100">Traces</h1>
        <p className="text-sm text-slate-500 mt-0.5">Explore every LLM call with full prompt/response detail</p>
      </div>

      {/* Filters */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
        <div className="flex items-center gap-2 flex-wrap">
          <Filter size={14} className="text-slate-500" />

          <select className={selectCls} onChange={(e) => set('model', e.target.value)} defaultValue="">
            <option value="">All Models</option>
            <option value="gpt-4o">GPT-4o</option>
            <option value="gpt-4o-mini">GPT-4o Mini</option>
            <option value="gpt-3.5-turbo">GPT-3.5</option>
            <option value="claude-3-5-sonnet">Claude 3.5 Sonnet</option>
            <option value="claude-3-haiku">Claude 3 Haiku</option>
            <option value="llama-3.3-70b">Llama 3.3 70B</option>
          </select>

          <select className={selectCls} onChange={(e) => set('provider', e.target.value)} defaultValue="">
            <option value="">All Providers</option>
            <option value="openai">OpenAI</option>
            <option value="anthropic">Anthropic</option>
            <option value="groq">Groq</option>
          </select>

          <select className={selectCls} onChange={(e) => set('status', e.target.value)} defaultValue="">
            <option value="">All Status</option>
            <option value="success">Success</option>
            <option value="error">Error</option>
          </select>

          <select className={selectCls} onChange={(e) => set('app_name', e.target.value)} defaultValue="">
            <option value="">All Apps</option>
            <option value="chatbot">Chatbot</option>
            <option value="summariser">Summariser</option>
            <option value="code-assistant">Code Assistant</option>
            <option value="default">Default</option>
          </select>

          <div className="flex-1 min-w-48 relative">
            <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
            <input
              className="w-full bg-slate-800 border border-slate-700 rounded-lg pl-9 pr-3 py-2 text-sm text-slate-300 focus:outline-none focus:border-violet-500 placeholder:text-slate-600"
              placeholder="Search prompts…"
              onChange={(e) => set('search', e.target.value)}
            />
          </div>

          <span className="text-xs text-slate-500 ml-auto">{total} results</span>
        </div>
      </div>

      {/* Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl">
        {loading ? (
          <div className="py-16 text-center text-slate-600">Loading…</div>
        ) : (
          <TraceTable
            logs={logs}
            total={total}
            page={page}
            pages={pages}
            onPageChange={setPage}
            onRowClick={setSelectedLog}
          />
        )}
      </div>

      {selectedLog && <TraceDrawer log={selectedLog} onClose={() => setSelectedLog(null)} />}
    </div>
  )
}
