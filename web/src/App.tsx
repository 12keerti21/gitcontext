import { useEffect } from 'react'
import { Github, Terminal, Cpu, Database, RotateCcw } from 'lucide-react'
import { Toaster } from 'sonner'
import { URLInput } from '@/components/generator/URLInput'
import { ModelSelector } from '@/components/generator/ModelSelector'
import { OptionsPanel } from '@/components/generator/OptionsPanel'
import { GenerateButton } from '@/components/generator/GenerateButton'
import { ProgressStream } from '@/components/generator/ProgressStream'
import { StatsCard } from '@/components/generator/StatsCard'
import { DeprecationNotice } from '@/components/generator/DeprecationNotice'
import { OutputPreview } from '@/components/generator/OutputPreview'
import { ExclusionReport } from '@/components/generator/ExclusionReport'
import { useGeneratorStore } from '@/stores/useGeneratorStore'

// Matches /{owner}/{repo} — exactly two path segments
const PATH_RE = /^\/([A-Za-z0-9_.\-]+)\/([A-Za-z0-9_.\-]+)\/?$/

function App() {
  const { status, error, reset, initFromPath } = useGeneratorStore()

  // Auto-load from URL path: github.com/owner/repo → git-context.com/owner/repo
  useEffect(() => {
    const match = window.location.pathname.match(PATH_RE)
    if (match) {
      initFromPath(match[1], match[2])
    }
    // Also handle browser back/forward navigation
    const onPopState = () => {
      const m = window.location.pathname.match(PATH_RE)
      if (m) {
        initFromPath(m[1], m[2])
      } else {
        reset()
      }
    }
    window.addEventListener('popstate', onPopState)
    return () => window.removeEventListener('popstate', onPopState)
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100">
      <Toaster theme="dark" position="bottom-right" />

      {/* Header */}
      <header className="border-b border-zinc-800 px-4 py-3">
        <div className="max-w-2xl mx-auto flex items-center justify-between">
          <button
            className="flex items-center gap-2 hover:opacity-80 transition-opacity"
            onClick={() => reset()}
          >
            <Terminal className="h-5 w-5 text-sky-400" />
            <span className="font-bold text-zinc-100 tracking-tight">git-context</span>
          </button>
          <div className="flex items-center gap-3">
            {(status === 'completed' || status === 'error') && (
              <button
                onClick={() => reset()}
                className="flex items-center gap-1.5 text-xs text-zinc-400 hover:text-zinc-200 transition-colors"
              >
                <RotateCcw className="h-3.5 w-3.5" />
                New repo
              </button>
            )}
            <a
              href="https://github.com/RamachandraKulkarni/git-context"
              target="_blank"
              rel="noreferrer"
              className="flex items-center gap-1.5 text-xs text-zinc-400 hover:text-zinc-200 transition-colors"
            >
              <Github className="h-4 w-4" />
              GitHub
            </a>
          </div>
        </div>
      </header>

      <main className="max-w-2xl mx-auto px-4 py-10 space-y-8">
        {/* Hero + form: only show when idle/error */}
        {(status === 'idle' || status === 'error') && <div className="text-center space-y-3">
          <h1 className="text-2xl font-bold text-zinc-100">
            Your entire repo. One context file.
          </h1>
          <p className="text-zinc-400 text-sm max-w-md mx-auto">
            Paste a GitHub URL, choose your token budget, get a compressed context
            document for LLMs. Open source, no storage, no auth.
          </p>
          {/* URL shortcut hint */}
          <p className="text-xs text-zinc-600 font-mono">
            git<span className="text-sky-600">hub</span>.com/owner/repo
            {'  →  '}
            git<span className="text-sky-400">-context</span>.com/owner/repo
          </p>
          <div className="flex items-center justify-center gap-3 pt-1">
            {[
              { icon: <Cpu className="h-3 w-3" />, label: 'AST-Powered' },
              { icon: <Database className="h-3 w-3" />, label: '15+ Languages' },
              { icon: <Terminal className="h-3 w-3" />, label: 'Zero Storage' },
            ].map(({ icon, label }) => (
              <span
                key={label}
                className="flex items-center gap-1 text-xs text-zinc-500 bg-zinc-900 border border-zinc-800 px-2 py-1 rounded-full"
              >
                {icon}
                {label}
              </span>
            ))}
          </div>
        </div>}

        {/* Generator */}
        {(status === 'idle' || status === 'error') && (
        <div className="space-y-4">
          <URLInput />

          <div className="flex flex-col sm:flex-row gap-4">
            <div className="flex-1">
              <ModelSelector />
            </div>
            <div className="flex items-end">
              <OptionsPanel />
            </div>
          </div>

          <GenerateButton />
        </div>
        )}

        {/* Deprecation notices — shown on idle screen */}
        {(status === 'idle' || status === 'error') && <DeprecationNotice />}

        {/* Error */}
        {status === 'error' && error && (
          <div className="p-4 rounded-lg border border-red-900 bg-red-950/30 text-red-300 text-sm">
            {error}
          </div>
        )}

        {/* Progress */}
        {(status === 'streaming' || status === 'completed') && (
          <ProgressStream />
        )}

        {/* Stats */}
        {status === 'completed' && <StatsCard />}

        {/* Exclusion report */}
        {status === 'completed' && <ExclusionReport />}

        {/* Output */}
        {status === 'completed' && <OutputPreview />}
      </main>

      <footer className="border-t border-zinc-800 py-6 mt-20">
        <div className="max-w-2xl mx-auto px-4 flex items-center justify-center gap-4 text-xs text-zinc-500">
          <span>Open source</span>
          <span>·</span>
          <span>Apache 2.0</span>
          <span>·</span>
          <a
            href="https://github.com/RamachandraKulkarni/git-context"
            target="_blank"
            rel="noreferrer"
            className="hover:text-zinc-300 transition-colors"
          >
            GitHub
          </a>
        </div>
      </footer>
    </div>
  )
}

export default App
