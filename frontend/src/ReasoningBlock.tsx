type ReasoningBlockProps = {
  text: string
  open: boolean
  // Called when the user opens or closes the block by hand.
  onOpenChange: (open: boolean) => void
}

// The summary of the model's reasoning for one answer, in a block that the
// user can open and close. It stands right above the answer, outside the
// article of the answer, so that the article holds the text of the answer
// only. The reasoning is shown as plain text with its line breaks, not as
// Markdown.
//
// The chat view decides whether the block is open, because it must close the
// block once when the text of the answer starts, and keep the state when the
// answer moves from "arriving" to "done".
function ReasoningBlock({ text, open, onOpenChange }: ReasoningBlockProps) {
  return (
    <details
      className="reasoning"
      aria-label="Reasoning"
      open={open}
      onToggle={(event) => {
        // The browser also sends "toggle" when the page itself sets "open".
        // Only a change that differs from what the page set is the user's.
        const nowOpen = event.currentTarget.open
        if (nowOpen !== open) {
          onOpenChange(nowOpen)
        }
      }}
    >
      <summary>Reasoning</summary>
      {/* The model ends each paragraph of its reasoning with line breaks.
          Shown at the end of the text, they make an empty line at the bottom
          of the block while the answer arrives. The stored summary of the
          history has none, so the two would look different. The cut is made
          for every block, also for one from the history. */}
      <p className="reasoning-text">{text.trimEnd()}</p>
    </details>
  )
}

export default ReasoningBlock
