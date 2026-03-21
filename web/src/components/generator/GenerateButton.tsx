import { Loader2, Zap, X } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { useGeneratorStore } from '@/stores/useGeneratorStore'

const GITHUB_RE = /^https:\/\/github\.com\/[A-Za-z0-9_.\-]+\/[A-Za-z0-9_.\-]+/

export function GenerateButton() {
  const { repoUrl, status, startGeneration, cancelGeneration } = useGeneratorStore()
  const isStreaming = status === 'streaming'
  const isValid = GITHUB_RE.test(repoUrl.trim())

  if (isStreaming) {
    return (
      <Button
        variant="outline"
        className="w-full border-zinc-600 text-zinc-300 hover:bg-zinc-800"
        onClick={cancelGeneration}
      >
        <X className="mr-2 h-4 w-4" />
        Cancel
      </Button>
    )
  }

  return (
    <Button
      className="w-full bg-sky-500 hover:bg-sky-400 text-white font-semibold shadow-lg shadow-sky-500/20"
      disabled={!isValid || isStreaming}
      onClick={startGeneration}
    >
      {isStreaming ? (
        <>
          <Loader2 className="mr-2 h-4 w-4 animate-spin" />
          Generating...
        </>
      ) : (
        <>
          <Zap className="mr-2 h-4 w-4" />
          Generate Context
        </>
      )}
    </Button>
  )
}
