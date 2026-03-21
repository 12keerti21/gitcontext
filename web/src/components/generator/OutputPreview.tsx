import { useState } from 'react'
import { Download, Copy, Check } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { oneDark } from 'react-syntax-highlighter/dist/esm/styles/prism'
import { toast } from 'sonner'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Button } from '@/components/ui/button'
import { useGeneratorStore } from '@/stores/useGeneratorStore'

export function OutputPreview() {
  const { outputMarkdown, repoUrl, status } = useGeneratorStore()
  const [copied, setCopied] = useState(false)

  if (status !== 'completed' || !outputMarkdown) return null

  const repoName = repoUrl.split('/').slice(-1)[0]?.replace('.git', '') ?? 'context'

  const handleDownload = () => {
    const blob = new Blob([outputMarkdown], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${repoName}-context.md`
    a.click()
    URL.revokeObjectURL(url)
    toast.success('Downloaded!')
  }

  const handleCopy = async () => {
    await navigator.clipboard.writeText(outputMarkdown)
    setCopied(true)
    toast.success('Copied to clipboard!')
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <span className="text-sm font-medium text-zinc-300">Output</span>
        <div className="flex gap-2">
          <Button
            variant="outline"
            size="sm"
            className="border-zinc-700 text-zinc-300 hover:bg-zinc-800 h-8"
            onClick={handleDownload}
          >
            <Download className="h-3.5 w-3.5 mr-1.5" />
            Download .md
          </Button>
          <Button
            variant="outline"
            size="sm"
            className="border-zinc-700 text-zinc-300 hover:bg-zinc-800 h-8"
            onClick={handleCopy}
          >
            {copied ? (
              <Check className="h-3.5 w-3.5 mr-1.5 text-emerald-400" />
            ) : (
              <Copy className="h-3.5 w-3.5 mr-1.5" />
            )}
            {copied ? 'Copied!' : 'Copy'}
          </Button>
        </div>
      </div>

      <Tabs defaultValue="preview" className="w-full">
        <TabsList className="bg-zinc-900 border border-zinc-800 h-8">
          <TabsTrigger value="preview" className="text-xs h-6 data-[state=active]:bg-zinc-700">
            Preview
          </TabsTrigger>
          <TabsTrigger value="raw" className="text-xs h-6 data-[state=active]:bg-zinc-700">
            Raw
          </TabsTrigger>
        </TabsList>

        <TabsContent value="preview" className="mt-2">
          <div className="h-[500px] overflow-y-auto rounded-lg border border-zinc-800 bg-zinc-950 p-4">
            <div className="prose prose-invert prose-sm max-w-none">
              <ReactMarkdown
                components={{
                  code({ node, className, children, ...props }) {
                    const match = /language-(\w+)/.exec(className ?? '')
                    return match ? (
                      <SyntaxHighlighter
                        style={oneDark as Record<string, React.CSSProperties>}
                        language={match[1]}
                        PreTag="div"
                        customStyle={{ fontSize: '0.75rem', margin: 0 }}
                      >
                        {String(children).replace(/\n$/, '')}
                      </SyntaxHighlighter>
                    ) : (
                      <code className={className} {...props}>
                        {children}
                      </code>
                    )
                  },
                }}
              >
                {outputMarkdown}
              </ReactMarkdown>
            </div>
          </div>
        </TabsContent>

        <TabsContent value="raw" className="mt-2">
          <div className="h-[500px] overflow-y-auto rounded-lg border border-zinc-800 bg-zinc-950">
            <pre className="p-4 text-xs text-zinc-300 font-mono whitespace-pre-wrap break-words">
              {outputMarkdown}
            </pre>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  )
}
