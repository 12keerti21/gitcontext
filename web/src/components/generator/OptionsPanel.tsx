import { Switch } from '@/components/ui/switch'
import { useGeneratorStore } from '@/stores/useGeneratorStore'

export function OptionsPanel() {
  const { includeTests, setIncludeTests, includeDocs, setIncludeDocs, status } = useGeneratorStore()
  const isStreaming = status === 'streaming'

  return (
    <div className="flex gap-6">
      <label className="flex items-center gap-2 cursor-pointer">
        <Switch
          checked={includeTests}
          onCheckedChange={setIncludeTests}
          disabled={isStreaming}
        />
        <span className="text-sm text-zinc-300">Include tests</span>
      </label>
      <label className="flex items-center gap-2 cursor-pointer">
        <Switch
          checked={includeDocs}
          onCheckedChange={setIncludeDocs}
          disabled={isStreaming}
        />
        <span className="text-sm text-zinc-300">Include docs</span>
      </label>
    </div>
  )
}
