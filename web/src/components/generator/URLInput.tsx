import { Github } from 'lucide-react'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { cn } from '@/lib/utils'
import { useGeneratorStore } from '@/stores/useGeneratorStore'

const GITHUB_RE = /^https:\/\/github\.com\/([A-Za-z0-9_.\-]+)\/([A-Za-z0-9_.\-]+?)(\.git)?\/?$/

function parseGithubUrl(url: string): { owner: string; repo: string } | null {
  const m = url.trim().match(GITHUB_RE)
  return m ? { owner: m[1], repo: m[2] } : null
}

export function URLInput() {
  const { repoUrl, setRepoUrl, status } = useGeneratorStore()
  const isStreaming = status === 'streaming'
  const parsed = repoUrl ? parseGithubUrl(repoUrl) : null
  const isInvalid = repoUrl.length > 0 && !parsed

  return (
    <div className="space-y-2">
      <div className="relative">
        <Github className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
        <Input
          autoFocus
          className={cn(
            'pl-10 bg-zinc-900 border-zinc-700 text-zinc-100 placeholder:text-zinc-500',
            'focus-visible:ring-sky-500 focus-visible:border-sky-500',
            isInvalid && 'border-red-500 focus-visible:border-red-500 focus-visible:ring-red-500',
          )}
          placeholder="https://github.com/owner/repo"
          value={repoUrl}
          onChange={(e) => setRepoUrl(e.target.value)}
          disabled={isStreaming}
        />
      </div>
      {parsed && (
        <div className="flex items-center gap-2">
          <Badge variant="secondary" className="bg-sky-950 text-sky-300 border-sky-800 text-xs">
            {parsed.owner}/{parsed.repo}
          </Badge>
        </div>
      )}
      {isInvalid && (
        <p className="text-xs text-red-400">
          Must be a valid GitHub URL: https://github.com/owner/repo
        </p>
      )}
    </div>
  )
}
