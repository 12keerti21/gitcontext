import { useState } from 'react'
import { ChevronDown, ChevronUp, AlertTriangle, ArrowRight } from 'lucide-react'
import { cn } from '@/lib/utils'

interface DeprecationItem {
  what: string
  why: string
  replacement: string
  since: string
}

const DEPRECATIONS: DeprecationItem[] = [
  {
    what: 'Fixed token budget presets (32k / 64k / 128k / 200k)',
    why: 'Budget presets were arbitrary and not tied to real model limits, leading to suboptimal context packing for most LLMs.',
    replacement: 'Model-aware context selector — pick your target model and the budget is set automatically from its actual context window.',
    since: 'v0.4.0',
  },
  {
    what: '--budget CLI flag as primary input',
    why: 'Raw token numbers are hard to reason about without knowing the target model. Users had to look up context window sizes manually.',
    replacement: '--model flag (e.g. --model claude-sonnet). Maps directly to the model\'s recommended budget. --budget still works for custom values.',
    since: 'v0.4.0',
  },
  {
    what: 'Manual dependency map (unranked file list)',
    why: 'Flat file lists gave no signal about which files were most important, wasting token budget on low-value files.',
    replacement: 'Centrality-ranked dependency graph — files are ordered by how many other files import them, so the most critical code gets priority.',
    since: 'v0.3.0',
  },
  {
    what: 'BudgetSelector component',
    why: 'Replaced by the model-aware ModelSelector which provides richer context about what each budget actually covers.',
    replacement: 'ModelSelector — category tabs (Small / Medium / Large / XL / Custom) with per-model token budgets and provider labels.',
    since: 'v0.4.0',
  },
]

export function DeprecationNotice() {
  const [open, setOpen] = useState(false)
  const [dismissed, setDismissed] = useState(
    () => localStorage.getItem('deprecation-dismissed-v1') === 'true'
  )

  if (dismissed) return null

  return (
    <div className="rounded-lg border border-amber-900/50 bg-amber-950/20 overflow-hidden">
      {/* Header row */}
      <button
        onClick={() => setOpen(v => !v)}
        className="w-full flex items-center justify-between px-4 py-3 text-left hover:bg-amber-950/30 transition-colors"
      >
        <div className="flex items-center gap-2">
          <AlertTriangle className="h-3.5 w-3.5 text-amber-500 shrink-0" />
          <span className="text-xs font-medium text-amber-400 uppercase tracking-wider">
            Deprecation Notices
          </span>
          <span className="text-xs text-amber-700 font-mono">
            {DEPRECATIONS.length} items
          </span>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={e => {
              e.stopPropagation()
              localStorage.setItem('deprecation-dismissed-v1', 'true')
              setDismissed(true)
            }}
            className="text-xs text-amber-700 hover:text-amber-500 transition-colors"
          >
            Dismiss
          </button>
          {open
            ? <ChevronUp className="h-3.5 w-3.5 text-amber-600" />
            : <ChevronDown className="h-3.5 w-3.5 text-amber-600" />}
        </div>
      </button>

      {/* Expanded content */}
      {open && (
        <div className="border-t border-amber-900/40 divide-y divide-amber-900/30">
          {DEPRECATIONS.map((item, i) => (
            <div key={i} className="px-4 py-3 space-y-1.5">
              <div className="flex items-start gap-2">
                <span className={cn(
                  'text-[10px] font-mono px-1.5 py-0.5 rounded shrink-0 mt-0.5',
                  'bg-amber-900/40 text-amber-500 border border-amber-800/50'
                )}>
                  {item.since}
                </span>
                <span className="text-xs font-semibold text-amber-300 line-through decoration-amber-700">
                  {item.what}
                </span>
              </div>
              <p className="text-xs text-zinc-500 leading-relaxed pl-10">
                {item.why}
              </p>
              <div className="flex items-start gap-1.5 pl-10">
                <ArrowRight className="h-3 w-3 text-sky-600 shrink-0 mt-0.5" />
                <p className="text-xs text-sky-400 leading-relaxed">
                  {item.replacement}
                </p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
