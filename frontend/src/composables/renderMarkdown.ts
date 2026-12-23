import MarkdownIt from 'markdown-it'

const md = new MarkdownIt({
  html: false,
  breaks: true,
  linkify: true,
})

export default function useRenderMarkdown(content: string): string {
    return md.render(content)
}