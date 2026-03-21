import { Circle, Loader2, CheckCircle2, XCircle } from 'lucide-react'
import { Progress } from '@/components/ui/progress'
import { cn } from '@/lib/utils'
import { useGeneratorStore, type PhaseStatus } from '@/stores/useGeneratorStore'

function PhaseIcon({ status }: { status: PhaseStatus }) {
  switch (status) {
    case 'pending':
      return <Circle className="h-4 w-4 text-zinc-600" />
    case 'active':
      return <Loader2 className="h-4 w-4 text-sky-400 animate-spin" />
    case 'done':
      return <CheckCircle2 className="h-4 w-4 text-emerald-400" />
    case 'error':
      return <XCircle className="h-4 w-4 text-red-400" />
  }
}

export function ProgressStream() {
  const { status, phases, progress } = useGeneratorStore()

  if (status === 'idle') return null

  return (
    <div className="space-y-4 p-4 bg-zinc-900/50 rounded-lg border border-zinc-800">
      <div className="space-y-3">
        {phases.map((phase, i) => (
          <div
            key={i}
            className={cn(
              'flex items-start gap-3 transition-opacity duration-200',
              phase.status === 'pending' && 'opacity-40',
            )}
          >
            <div className="mt-0.5 shrink-0">
              <PhaseIcon status={phase.status} />
            </div>
            <div className="min-w-0">
              <div className={cn(
                'text-sm font-medium',
                phase.status === 'active' ? 'text-sky-300' :
                phase.status === 'done' ? 'text-zinc-300' :
                phase.status === 'error' ? 'text-red-300' :
                'text-zinc-500',
              )}>
                {phase.name}
              </div>
              {phase.message && (
                <div className="text-xs text-zinc-500 font-mono truncate mt-0.5">
                  {phase.message}
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
      <Progress
        value={progress * 100}
        className="h-1 bg-zinc-800"
      />
    </div>
  )
}
