import { TrendingUp, TrendingDown, Minus } from 'lucide-react'
import clsx from 'clsx'

export default function MetricCard({ label, value, change, changeSuffix = 'vs yesterday', color = 'violet', icon: Icon }) {
  const isPositiveChange = change > 0
  const isNegativeChange = change < 0

  // For error rate, positive change is bad
  const isGoodChange = color === 'red' ? isNegativeChange : isPositiveChange

  const colorClasses = {
    violet: 'text-violet-400',
    emerald: 'text-emerald-400',
    amber: 'text-amber-400',
    red: 'text-red-400',
    blue: 'text-blue-400',
    cyan: 'text-cyan-400',
  }

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-slate-500 uppercase tracking-wider">{label}</span>
        {Icon && (
          <div className="w-8 h-8 rounded-lg bg-slate-800 flex items-center justify-center">
            <Icon size={14} className={colorClasses[color]} />
          </div>
        )}
      </div>

      <div className={clsx('text-2xl font-bold tabular-nums', colorClasses[color])}>
        {value}
      </div>

      {change !== undefined && change !== null && (
        <div className="flex items-center gap-1.5 text-xs">
          {isNegativeChange ? (
            <TrendingDown size={12} className={isGoodChange ? 'text-emerald-400' : 'text-red-400'} />
          ) : isPositiveChange ? (
            <TrendingUp size={12} className={isGoodChange ? 'emerald-400' : 'text-red-400'} style={{ color: isGoodChange ? '#34d399' : '#f87171' }} />
          ) : (
            <Minus size={12} className="text-slate-500" />
          )}
          <span className={clsx('font-medium', {
            'text-emerald-400': isGoodChange && change !== 0,
            'text-red-400': !isGoodChange && change !== 0,
            'text-slate-500': change === 0,
          })}>
            {change > 0 ? '+' : ''}{change?.toFixed(1)}%
          </span>
          <span className="text-slate-600">{changeSuffix}</span>
        </div>
      )}
    </div>
  )
}
