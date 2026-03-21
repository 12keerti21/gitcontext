import { Files, Coins, Zap, Clock, Bot } from 'lucide-react'
import { useGeneratorStore } from '@/stores/useGeneratorStore'

interface StatItemProps {
  icon: React.ReactNode
  label: string
  value: string
  sub?: string
}

function StatItem({ icon, label, value, sub }: StatItemProps) {
  return (
    <div className="bg-zinc-900 border border-zinc-800 rounded-lg p-4 space-y-2">
      <div className="flex items-center gap-2 text-zinc-500">
        {icon}
        <span className="text-xs uppercase tracking-wider">{label}</span>
      </div>
      <div className="text-2xl font-bold text-zinc-100">{value}</div>
      {sub && <div className="text-xs text-zinc-500">{sub}</div>}
    </div>
  )
}

export function StatsCard() {
  const { stats, status, selectedModel } = useGeneratorStore()

  if (status !== 'completed' || !stats) return null

  const time = (stats.processing_time_ms / 1000).toFixed(1)
  const modelLabel = selectedModel === 'custom' ? 'Custom' : selectedModel

  return (
    <div className="grid grid-cols-2 gap-3">
      <StatItem
        icon={<Bot className="h-3.5 w-3.5" />}
        label="Model"
        value={modelLabel}
        sub={`${stats.actual_tokens.toLocaleString()} tokens`}
      />
      <StatItem
        icon={<Files className="h-3.5 w-3.5" />}
        label="Files"
        value={stats.filtered_files.toLocaleString()}
        sub={`of ${stats.total_files.toLocaleString()} scanned`}
      />
      <StatItem
        icon={<Zap className="h-3.5 w-3.5" />}
        label="Compression"
        value={`${stats.compression_ratio}x`}
        sub="ratio"
      />
      <StatItem
        icon={<Clock className="h-3.5 w-3.5" />}
        label="Time"
        value={`${time}s`}
        sub="processing time"
      />
    </div>
  )
}
