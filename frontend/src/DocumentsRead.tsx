import { useId } from 'react'
import type { SourceDocument } from './backend.ts'

type DocumentsReadProps = {
  documents: SourceDocument[]
}

// The documents that the agent read for one answer. The list stands right
// below the answer, outside the article of the answer, so that the article
// holds the text of the answer only. The heading says "read" and not
// "sources": that the agent read a document does not say that the answer
// rests on it.
//
// A title is text from a document, which anyone may have written. React draws
// it as plain characters. It must never go through Markdown or become HTML.
function DocumentsRead({ documents }: DocumentsReadProps) {
  // A page can hold several of these lists, so the id cannot be a fixed one.
  const headingId = useId()
  return (
    <div className="documents-read">
      {/* A paragraph and not a heading element: a heading would stand in the
          outline of the page next to the headings that an answer can hold. */}
      <p id={headingId}>Documents read</p>
      <ul aria-labelledby={headingId}>
        {documents.map((document) => (
          <li key={document.sourceId}>{document.title}</li>
        ))}
      </ul>
    </div>
  )
}

export default DocumentsRead
