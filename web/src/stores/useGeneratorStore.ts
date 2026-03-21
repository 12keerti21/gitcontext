import { create } from 'zustand'

export type PhaseStatus = 'pending' | 'active' | 'done' | 'error'
export type GeneratorStatus = 'idle' | 'streaming' | 'completed' | 'error'

interface Phase {
  name: string
  status: PhaseStatus
  message?: string
}

interface Stats {
  total_files: number
  filtered_files: number
  actual_tokens: number
  compression_ratio: number
  processing_time_ms: number
  tier_counts?: Record<string, number>
  exclusion_reasons?: Record<string, number>
  budget_trimmed?: number
}

const INITIAL_PHASES: Phase[] = [
  { name: 'Clone & Scan',      status: 'pending' },
  { name: 'Filter & Classify', status: 'pending' },
  { name: 'Parse & Extract',   status: 'pending' },
  { name: 'Semantic Analysis', status: 'pending' },
  { name: 'Assemble Context',  status: 'pending' },
]

const PHASE_MAP: Record<string, number> = {
  clone:   0,
  filter:  1,
  parse:   2,
  analyze: 3,
  assemble:4,
}

interface GeneratorState {
  repoUrl: string
  selectedModel: string
  customBudget: number
  includeTests: boolean
  includeDocs: boolean
  status: GeneratorStatus
  progress: number
  phases: Phase[]
  stats: Stats | null
  outputMarkdown: string | null
  error: string | null
  _eventSource: EventSource | null

  setRepoUrl: (url: string) => void
  setSelectedModel: (model: string) => void
  setCustomBudget: (budget: number) => void
  setIncludeTests: (v: boolean) => void
  setIncludeDocs: (v: boolean) => void
  startGeneration: () => void
  initFromPath: (owner: string, repo: string) => void
  cancelGeneration: () => void
  reset: () => void
}

export const useGeneratorStore = create<GeneratorState>((set, get) => ({
  repoUrl: '',
  selectedModel: 'claude-sonnet',
  customBudget: 128000,
  includeTests: true,
  includeDocs: true,
  status: 'idle',
  progress: 0,
  phases: INITIAL_PHASES.map(p => ({ ...p })),
  stats: null,
  outputMarkdown: null,
  error: null,
  _eventSource: null,

  setRepoUrl: (url) => set({ repoUrl: url }),
  setSelectedModel: (model) => set({ selectedModel: model }),
  setCustomBudget: (budget) => set({ customBudget: budget }),
  setIncludeTests: (v) => set({ includeTests: v }),
  setIncludeDocs: (v) => set({ includeDocs: v }),

  initFromPath: (owner: string, repo: string) => {
    const repoUrl = `https://github.com/${owner}/${repo}`
    set({ repoUrl })
    // Don't auto-start — let the user select model/budget first
  },

  startGeneration: () => {
    const { repoUrl, selectedModel, customBudget, includeTests, includeDocs, _eventSource } = get()

    if (_eventSource) _eventSource.close()

    const match = repoUrl.match(/github\.com\/([^/]+)\/([^/]+)/)
    if (match) {
      const newPath = `/${match[1]}/${match[2]}`
      if (window.location.pathname !== newPath)
        window.history.pushState({}, '', newPath)
    }

    set({
      status: 'streaming',
      progress: 0,
      phases: INITIAL_PHASES.map(p => ({ ...p })),
      stats: null,
      outputMarkdown: null,
      error: null,
    })

    const apiBase = import.meta.env.VITE_API_URL || window.location.origin
    const params = new URLSearchParams({
      repo_url: repoUrl,
      include_tests: String(includeTests),
      include_docs: String(includeDocs),
    })
    if (selectedModel === 'custom') {
      params.set('model', 'custom')
      params.set('budget', String(customBudget))
    } else {
      params.set('model', selectedModel)
    }

    const es = new EventSource(`${apiBase}/api/stream?${params}`)

    es.addEventListener('phase', (e: MessageEvent) => {
      const data = JSON.parse(e.data) as { phase: string; message: string; progress: number }
      const idx = PHASE_MAP[data.phase]
      if (idx === undefined) return
      set((state) => {
        const newPhases = state.phases.map((p, i) => {
          if (i < idx) return { ...p, status: 'done' as PhaseStatus }
          if (i === idx) return { ...p, status: 'active' as PhaseStatus, message: data.message }
          return p
        })
        return { phases: newPhases, progress: data.progress }
      })
    })

    es.addEventListener('complete', (e: MessageEvent) => {
      const data = JSON.parse(e.data) as { content: string; stats: Stats }
      es.close()
      set({
        status: 'completed',
        progress: 1,
        outputMarkdown: data.content,
        stats: data.stats,
        _eventSource: null,
        phases: get().phases.map(p => ({ ...p, status: 'done' as PhaseStatus })),
      })
    })

    es.addEventListener('error', (e: MessageEvent) => {
      let msg = 'Generation failed.'
      try { msg = JSON.parse(e.data).message || msg } catch { /* transport error */ }
      es.close()
      set({
        status: 'error',
        error: msg,
        _eventSource: null,
        phases: get().phases.map(p =>
          p.status === 'active' ? { ...p, status: 'error' as PhaseStatus } : p
        ),
      })
    })

    es.onerror = () => {
      if (get().status === 'streaming') {
        es.close()
        set({
          status: 'error',
          error: 'Connection to server lost. Is git-context serve running?',
          _eventSource: null,
        })
      }
    }

    set({ _eventSource: es })
  },

  cancelGeneration: () => {
    const { _eventSource } = get()
    if (_eventSource) _eventSource.close()
    window.history.pushState({}, '', '/')
    set({ status: 'idle', progress: 0, phases: INITIAL_PHASES.map(p => ({ ...p })), _eventSource: null })
  },

  reset: () => {
    const { _eventSource } = get()
    if (_eventSource) _eventSource.close()
    window.history.pushState({}, '', '/')
    set({
      status: 'idle',
      progress: 0,
      phases: INITIAL_PHASES.map(p => ({ ...p })),
      stats: null,
      outputMarkdown: null,
      error: null,
      _eventSource: null,
    })
  },
}))
