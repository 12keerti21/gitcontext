import { useState } from 'react'
import { ChevronDown, ChevronUp, Info } from 'lucide-react'
import { cn } from '@/lib/utils'
import { useGeneratorStore } from '@/stores/useGeneratorStore'

// Human-readable labels and explanations for each exclusion reason
const REASON_META: Record<string, { label: string; why: string; color: string }> = {
  build_artifacts: {
    label: 'Build artifacts & vendor',
    why: 'Directories like node_modules, dist, .venv, target, and vendor contain third-party or compiled output — not your source code.',
    color: 'text-orange-400',
  },
  binary_or_media: {
    label: 'Binary & media files',
    why: 'Images, audio, video, compiled binaries, archives, and fonts are not readable text — they cannot be tokenised meaningfully.',
    color: 'text-purple-400',
  },
  lock_files: {
    label: 'Lock files',
    why: 'package-lock.json, yarn.lock, poetry.lock, etc. are auto-generated and extremely verbose. The package.json / pyproject.toml already tells LLMs what your dependencies are.',
    color: 'text-yellow-400',
  },
  minified_generated: {
    label: 'Minified & generated code',
    why: '*.min.js, *.map, *.snap, and auto-generated files are noise — they duplicate logic already present in readable source files.',
    color: 'text-pink-400',
  },
  generated_code: {
    label: 'Migrations & fixtures',
    why: 'Database migrations, fixtures, seeds, and mocks describe data state rather than application logic, adding bulk with little context value.',
    color: 'text-pink-400',
  },
  too_large: {
    label: 'Oversized files',
    why: 'Individual files exceeding the single-file size limit are skipped — they are usually data dumps or auto-generated assets.',
    color: 'text-red-400',
  },
  tests_excluded: {
    label: 'Tests (excluded by option)',
    why: 'You turned off "Include tests". Test files are skipped to free up budget for core source.',
    color: 'text-zinc-400',
  },
  docs_excluded: {
    label: 'Docs (excluded by option)',
    why: 'You turned off "Include docs". Markdown docs and documentation directories are skipped.',
    color: 'text-zinc-400',
  },
}

// Tier labels for the "what was included" side
const TIER_META: Record<string, { label: string; color: string }> = {
  T0: { label: 'Entry points & config', color: 'text-sky-400' },
  T1: { label: 'Core source',           color: 'text-emerald-400' },
  T2: { label: 'Supporting modules',    color: 'text-teal-400' },
  T3: { label: 'Tests',                 color: 'text-zinc-400' },
  T4: { label: 'Documentation',         color: 'text-zinc-400' },
}

export function ExclusionReport() {
  const { stats } = useGeneratorStore()
  const [open, setOpen] = useState(false)

  if (!stats) return null

  const { exclusion_reasons = {}, tier_counts = {}, budget_trimmed = 0, total_files } = stats

  const totalExcluded = Object.values(exclusion_reasons).reduce((a, b) => a + b, 0)
  const totalIncluded = Object.values(tier_counts).reduce((a, b) => a + b, 0)

  // Only show reasons that actually have counts
  const activeReasons = Object.entries(exclusion_reasons).filter(([, n]) => n > 0)
  const activeTiers   = Object.entries(tier_counts).filter(([k, n]) => n > 0 && TIER_META[k])

  return (
    <div className="rounded-lg border border-zinc-800 bg-zinc-900/50 overflow-hidden">
      <button
        onClick={() => setOpen(v => !v)}
        className="w-full flex items-center justify-between px-4 py-3 text-left hover:bg-zinc-800/50 transition-colors"
      >
        <div className="flex items-center gap-2">
          <Info className="h-3.5 w-3.5 text-zinc-500 shrink-0" />
          <span className="text-xs font-medium text-zinc-400 uppercase tracking-wider">
            What was filtered out
          </span>
          <span className="text-xs text-zinc-600 font-mono">
            {totalExcluded.toLocaleString()} of {total_files.toLocaleString()} files excluded
          </span>
        </div>
        {open
          ? <ChevronUp className="h-3.5 w-3.5 text-zinc-600" />
          : <ChevronDown className="h-3.5 w-3.5 text-zinc-600" />}
      </button>

      {open && (
        <div className="border-t border-zinc-800 px-4 py-4 space-y-5">

          {/* Included tiers */}
          <div className="space-y-2">
            <p className="text-[11px] font-semibold text-zinc-500 uppercase tracking-wider">
              Included ({totalIncluded.toLocaleString()} files)
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-1.5">
              {activeTiers.map(([tier, count]) => {
                const meta = TIER_META[tier]
                return (
                  <div key={tier} className="flex items-center justify-between px-3 py-2 rounded-md bg-zinc-800/60">
                    <span className={cn('text-xs', meta.color)}>{meta.label}</span>
                    <span className="text-xs font-mono text-zinc-400">{count.toLocaleString()} files</span>
                  </div>
                )
              })}
              {budget_trimmed > 0 && (
                <div className="flex items-center justify-between px-3 py-2 rounded-md bg-amber-950/30 border border-amber-900/40 sm:col-span-2">
                  <span className="text-xs text-amber-400">
                    Budget-trimmed (passed filter, cut by token limit)
                  </span>
                  <span className="text-xs font-mono text-amber-500">{budget_trimmed.toLocaleString()} files</span>
                </div>
              )}
            </div>
          </div>

          {/* Excluded reasons */}
          {activeReasons.length > 0 && (
            <div className="space-y-2">
              <p className="text-[11px] font-semibold text-zinc-500 uppercase tracking-wider">
                Excluded ({totalExcluded.toLocaleString()} files)
              </p>
              <div className="space-y-2">
                {activeReasons.map(([reason, count]) => {
                  const meta = REASON_META[reason] ?? {
                    label: reason,
                    why: '',
                    color: 'text-zinc-400',
                  }
                  return (
                    <div key={reason} className="rounded-md bg-zinc-800/40 px-3 py-2.5 space-y-1">
                      <div className="flex items-center justify-between gap-2">
                        <span className={cn('text-xs font-medium', meta.color)}>{meta.label}</span>
                        <span className="text-xs font-mono text-zinc-500 shrink-0">
                          {count.toLocaleString()} files
                        </span>
                      </div>
                      {meta.why && (
                        <p className="text-[11px] text-zinc-600 leading-relaxed">{meta.why}</p>
                      )}
                    </div>
                  )
                })}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
