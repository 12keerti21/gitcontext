import { useEffect, useState } from 'react'
import { cn } from '@/lib/utils'
import { useGeneratorStore } from '@/stores/useGeneratorStore'

interface LLMProfile {
  name: string
  provider: string
  context_window: number
  recommended_budget: number
  category: string
}

interface Category {
  label: string
  description: string
  models: string[]
}

interface ModelsResponse {
  profiles: Record<string, LLMProfile>
  categories: Record<string, Category>
  default: string
}

const CATEGORY_ORDER = ['small', 'medium', 'large', 'xl']

function fmt(n: number) {
  if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(1)}M`
  if (n >= 1_000)     return `${Math.round(n / 1_000)}k`
  return String(n)
}

export function ModelSelector() {
  const { selectedModel, customBudget, setSelectedModel, setCustomBudget, status } = useGeneratorStore()
  const isStreaming = status === 'streaming'

  const [models, setModels] = useState<ModelsResponse | null>(null)
  const [activeCategory, setActiveCategory] = useState<string>('large')
  const [showCustom, setShowCustom] = useState(false)

  useEffect(() => {
    const apiBase = (import.meta as { env: Record<string, string> }).env.VITE_API_URL
      || window.location.origin
    fetch(`${apiBase}/api/models`)
      .then(r => r.json())
      .then((data: ModelsResponse) => {
        setModels(data)
        // Set active category from currently selected model
        const prof = data.profiles[selectedModel]
        if (prof && prof.category !== 'custom') setActiveCategory(prof.category)
      })
      .catch(() => { /* server not running in dev — use fallback */ })
  }, [])

  // Sync category when selectedModel changes externally
  useEffect(() => {
    if (!models) return
    const prof = models.profiles[selectedModel]
    if (prof && prof.category !== 'custom') setActiveCategory(prof.category)
  }, [selectedModel, models])

  if (!models) {
    return (
      <div className="space-y-2">
        <label className="text-xs font-medium text-zinc-400 uppercase tracking-wider">
          Target Model
        </label>
        <div className="h-24 rounded-lg border border-zinc-800 bg-zinc-900 animate-pulse" />
      </div>
    )
  }

  const categories = models.categories
  const currentCategoryModels = categories[activeCategory]?.models ?? []

  const hintMap: Record<string, string> = {
    small:  'Quick overviews — signatures and structure only',
    medium: 'Good balance — signatures + key implementations',
    large:  'Comprehensive — full core logic included',
    xl:     'Maximum detail — near-complete codebase',
  }

  return (
    <div className="space-y-3">
      <label className="text-xs font-medium text-zinc-400 uppercase tracking-wider">
        Target Model
      </label>

      {/* Category tabs */}
      <div className="flex gap-1.5 flex-wrap">
        {CATEGORY_ORDER.filter(c => categories[c]).map(cat => (
          <button
            key={cat}
            onClick={() => {
              setActiveCategory(cat)
              setShowCustom(false)
              // Auto-select first model in category
              const first = categories[cat]?.models[0]
              if (first) setSelectedModel(first)
            }}
            disabled={isStreaming}
            className={cn(
              'px-3 py-1 rounded-full text-xs font-medium transition-all border',
              activeCategory === cat && !showCustom
                ? 'bg-sky-500 border-sky-400 text-white'
                : 'bg-zinc-900 border-zinc-700 text-zinc-400 hover:border-zinc-500 hover:text-zinc-200',
              isStreaming && 'opacity-50 cursor-not-allowed',
            )}
          >
            {categories[cat].label.split(' ')[0]}
          </button>
        ))}
        <button
          onClick={() => {
            setShowCustom(v => !v)
            if (!showCustom) setSelectedModel('custom')
          }}
          disabled={isStreaming}
          className={cn(
            'px-3 py-1 rounded-full text-xs font-medium transition-all border',
            showCustom
              ? 'bg-sky-500 border-sky-400 text-white'
              : 'bg-zinc-900 border-zinc-700 text-zinc-400 hover:border-zinc-500 hover:text-zinc-200',
            isStreaming && 'opacity-50 cursor-not-allowed',
          )}
        >
          Custom
        </button>
      </div>

      {/* Custom budget input */}
      {showCustom ? (
        <div className="flex items-center gap-3">
          <input
            type="number"
            value={customBudget}
            onChange={e => setCustomBudget(Number(e.target.value))}
            disabled={isStreaming}
            min={1000}
            max={2000000}
            step={1000}
            className={cn(
              'flex-1 bg-zinc-900 border border-zinc-700 rounded-md px-3 py-2 text-sm text-zinc-100',
              'focus:outline-none focus:ring-2 focus:ring-sky-500 focus:border-transparent',
              isStreaming && 'opacity-50 cursor-not-allowed',
            )}
          />
          <span className="text-xs text-zinc-500 whitespace-nowrap">tokens</span>
        </div>
      ) : (
        /* Model card grid */
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
          {currentCategoryModels.map(key => {
            const prof = models.profiles[key]
            if (!prof) return null
            const isSelected = selectedModel === key && !showCustom
            return (
              <button
                key={key}
                onClick={() => setSelectedModel(key)}
                disabled={isStreaming}
                className={cn(
                  'text-left p-3 rounded-lg border transition-all space-y-1',
                  'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-sky-500',
                  isSelected
                    ? 'border-sky-500 bg-sky-950/40 shadow-sm shadow-sky-500/10'
                    : 'border-zinc-800 bg-zinc-900 hover:border-zinc-600',
                  isStreaming && 'opacity-50 cursor-not-allowed',
                )}
              >
                <div className="flex items-start justify-between gap-1">
                  <span className="text-xs font-semibold text-zinc-100 leading-tight">
                    {prof.name}
                  </span>
                  {isSelected && (
                    <span className="text-sky-400 text-xs leading-tight shrink-0">✓</span>
                  )}
                </div>
                <div className="flex items-center gap-1.5">
                  <span className="text-[10px] text-zinc-500 bg-zinc-800 px-1.5 py-0.5 rounded">
                    {prof.provider}
                  </span>
                </div>
                <div className="text-[11px] text-zinc-400">
                  {fmt(prof.recommended_budget)} tokens
                </div>
              </button>
            )
          })}
        </div>
      )}

      {/* Category hint */}
      {!showCustom && (
        <p className="text-xs text-zinc-500">{hintMap[activeCategory] ?? ''}</p>
      )}
    </div>
  )
}
