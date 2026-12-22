import Markdown, { type Options } from 'react-markdown'
import rehypeExternalLinks, { type CreateContent } from 'rehype-external-links'
import { harden } from 'rehype-harden'
import type { Message } from './backend.ts'

type ChatMessageProps = {
  role: Message['role']
  text: string
}

// The host of the address that a link opens, shown next to the text of the
// link, so that a user sees where a click goes. rehype-external-links calls
// this only for links to an http or https address, which always parse.
const hostOfLink: CreateContent = (link) => ({
  type: 'text',
  value: ` (${new URL(String(link.properties.href)).host})`,
})

// Text that steers the model could make it write an image whose address
// carries text of the conversation, and the browser would load it with no
// click. So rehype-harden turns every image into a mark with its description:
// no prefix is allowed for images. It lets a link through only for the kinds
// of address that it counts as safe ('*'), and blocks blob: addresses too.
// It gives an allowed link a new tab and no referrer. rehype-external-links
// runs after it and puts the host next to the text of each http or https
// link. See docs/sources.md.
const rehypePlugins: Options['rehypePlugins'] = [
  [
    harden,
    {
      allowedLinkPrefixes: ['*'],
      allowBlob: false,
      blockedImageClass: 'blocked-image',
      blockedLinkClass: 'blocked-link',
    },
  ],
  [
    rehypeExternalLinks,
    {
      target: '_blank',
      rel: ['noreferrer', 'noopener'],
      content: hostOfLink,
      contentProperties: { className: ['link-host'] },
    },
  ],
]

// One message of the chat. The user's text is shown as it was written, with
// its line breaks. The assistant's text is drawn as Markdown. react-markdown
// does not run or draw HTML that an answer holds, which keeps a script in an
// answer from reaching the token; rehype-harden takes such HTML out.
function ChatMessage({ role, text }: ChatMessageProps) {
  if (role === 'user') {
    return (
      <article className="message message-user" aria-label="Your message">
        <p className="user-text">{text}</p>
      </article>
    )
  }
  return (
    <article className="message message-assistant" aria-label="Answer">
      <Markdown rehypePlugins={rehypePlugins}>{text}</Markdown>
    </article>
  )
}

export default ChatMessage
