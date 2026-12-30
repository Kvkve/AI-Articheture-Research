import { Fragment, useCallback, useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from 'react'
import {
  AnswerStoppedError,
  BackendError,
  readHistory,
  sendMessage,
  SignInAgainError,
  type Message,
  type SourceDocument,
  type StreamMessage,
} from './backend.ts'
import ChatMessage from './ChatMessage.tsx'
import DocumentsRead from './DocumentsRead.tsx'
import ReasoningBlock from './ReasoningBlock.tsx'

type ChatViewProps = {
  token: string
  conversationId: string
  // Called when the stream of an answer starts: the backend has then written
  // the title and the time of the last activity, so the list is right.
  onStreamStarted: () => void
  onSignOut: () => void
}

// What the chat is doing now.
// - loading: the history is being read for the first time.
// - ready: the history is shown and a message can be sent.
// - sending: a message was sent; its answer has not ended.
// - rereading: after an error, a cut or a stop, the history is read again.
// - notFound: the backend has no such conversation for this user.
// - failed: the history could not be read.
type Phase = 'loading' | 'ready' | 'sending' | 'rereading' | 'notFound' | 'failed'

// The message that was sent and the answer so far, shown below the history
// until the history is read again or the answer ends.
type Pending = {
  userText: string
  // The summary of the model's reasoning so far. Empty while none has come.
  reasoning: string
  answer: string
  textStarted: boolean
  // The place that the answer takes in the list of messages once it has
  // ended. Its reasoning block keeps its open state under this place.
  answerIndex: number
}

// Which reasoning blocks are open, by the place of their answer in the list
// of messages. A place that is missing is a closed block.
type OpenBlocks = Record<number, boolean>

const CONNECTION_LOST_TEXT = 'The connection was lost before the answer ended.'

// How close to the bottom, in pixels, still counts as "at the bottom", so
// that a small scroll by the user's hand does not stop the following.
const BOTTOM_MARGIN_PIXELS = 40

function ChatView({ token, conversationId, onStreamStarted, onSignOut }: ChatViewProps) {
  const [phase, setPhase] = useState<Phase>('loading')
  const [messages, setMessages] = useState<Message[]>([])
  const [pending, setPending] = useState<Pending | null>(null)
  const [openBlocks, setOpenBlocks] = useState<OpenBlocks>({})
  const [draft, setDraft] = useState('')
  const [errorLine, setErrorLine] = useState<string | null>(null)
  const [notFoundText, setNotFoundText] = useState<string | null>(null)
  const [stopped, setStopped] = useState(false)

  // The way to close the connection of the answer that is arriving.
  const controllerRef = useRef<AbortController | null>(null)
  // True once this view is going away. A request that ends after that
  // changes nothing on the page.
  const leavingRef = useRef(false)
  const scrollRef = useRef<HTMLDivElement | null>(null)
  const followBottomRef = useRef(true)
  // True once the user has opened or closed the reasoning block of the
  // answer that is arriving. The page then no longer opens or closes it.
  const reasoningChosenRef = useRef(false)

  // Reads the history and shows it. isCurrent says whether the answer still
  // belongs on the page when it arrives. The setters run in the callbacks of
  // the promise, only after the answer has come.
  const loadHistory = useCallback(
    (isCurrent: () => boolean) =>
      readHistory(token, conversationId).then(
        (history) => {
          if (!isCurrent()) {
            return
          }
          setMessages(history)
          // Every reasoning block of a history that was read starts closed.
          setOpenBlocks({})
          setPending(null)
          setPhase('ready')
        },
        (error: unknown) => {
          if (!isCurrent()) {
            return
          }
          // Only the history says what was stored. Without it, a message
          // that was sent and the part of its answer must not stay on the
          // page as if they were stored.
          setPending(null)
          if (error instanceof SignInAgainError) {
            onSignOut()
          } else if (error instanceof BackendError && error.status === 404) {
            setNotFoundText(error.message)
            setPhase('notFound')
          } else {
            setErrorLine(textOf(error))
            setPhase('failed')
          }
        },
      ),
    [token, conversationId, onSignOut],
  )

  useEffect(() => {
    let current = true
    void loadHistory(() => current)
    return () => {
      current = false
    }
  }, [loadHistory])

  // Leaving the conversation, signing out, and closing or reloading the page
  // all close the connection of an answer that is arriving.
  useEffect(() => {
    leavingRef.current = false
    function leave() {
      leavingRef.current = true
      controllerRef.current?.abort()
    }
    window.addEventListener('pagehide', leave)
    return () => {
      window.removeEventListener('pagehide', leave)
      leave()
    }
  }, [])

  // Keeps the newest text in view while an answer grows, unless the user has
  // scrolled up.
  useEffect(() => {
    const box = scrollRef.current
    if (box !== null && followBottomRef.current) {
      box.scrollTop = box.scrollHeight
    }
  }, [messages, pending, phase])

  function handleScroll() {
    const box = scrollRef.current
    if (box !== null) {
      followBottomRef.current = box.scrollHeight - box.scrollTop - box.clientHeight < BOTTOM_MARGIN_PIXELS
    }
  }

  async function rereadHistory() {
    setPhase('rereading')
    await loadHistory(() => !leavingRef.current)
  }

  async function sendDraft() {
    const text = draft
    if (phase !== 'ready' || text.trim() === '') {
      return
    }
    setErrorLine(null)
    setStopped(false)
    // The message of the user takes the next place, and the answer the one
    // after it.
    const answerIndex = messages.length + 1
    setPending({ userText: text, reasoning: '', answer: '', textStarted: false, answerIndex })
    setPhase('sending')
    followBottomRef.current = true
    reasoningChosenRef.current = false
    const controller = new AbortController()
    controllerRef.current = controller

    let stream: AsyncGenerator<StreamMessage>
    try {
      stream = await sendMessage(token, conversationId, text, controller.signal)
    } catch (error) {
      controllerRef.current = null
      if (leavingRef.current) {
        return
      }
      if (error instanceof SignInAgainError) {
        onSignOut()
      } else if (error instanceof AnswerStoppedError) {
        // Stopped before the backend answered. Whether the message was
        // stored is not known here; the history tells.
        setStopped(true)
        await rereadHistory()
      } else {
        // Refused before the stream: nothing was stored. The text goes back
        // into the box so the user can change it and send it again.
        setPending(null)
        setDraft(text)
        setErrorLine(textOf(error))
        setPhase('ready')
      }
      return
    }

    setDraft('')
    onStreamStarted()

    let reasoning = ''
    let answer = ''
    let textStarted = false
    // The page shows them only when the answer has ended.
    const documents: SourceDocument[] = []
    // What the answer held when the current call of the model began. An answer
    // can have several calls: when the model asks for a tool, and, which is
    // rare, when the answer was cut at the limit of output tokens and the model
    // is asked to go on. So this can happen with no tool too. The first call
    // begins with nothing, and the stream sends no "start-step" for it.
    let beforeThisCall = { reasoning: '', answer: '', textStarted: false }
    let ending: 'end' | 'error' | 'cut' = 'cut'
    // Opens or closes the block of the arriving answer, unless the user has
    // chosen by hand.
    const setBlockOpen = (open: boolean) => {
      if (!reasoningChosenRef.current) {
        setOpenBlocks((blocks) => ({ ...blocks, [answerIndex]: open }))
      }
    }
    try {
      for await (const message of stream) {
        if (message.type === 'reasoning') {
          if (reasoning === '' && !textStarted) {
            // The block appears open with the first piece of reasoning, but
            // only while the text has not started. The format lets reasoning
            // come at any place, and nothing would close the block later.
            setBlockOpen(true)
          }
          reasoning += message.text
        } else if (message.type === 'text') {
          if (!textStarted) {
            // The block closes by itself once, when the answer starts.
            setBlockOpen(false)
            textStarted = true
          }
          answer += message.text
        } else if (message.type === 'start-step') {
          beforeThisCall = { reasoning, answer, textStarted }
        } else if (message.type === 'reset-step') {
          // This attempt at the call was given up, and the new one starts from
          // the beginning of the call. What the calls before it gave stays.
          reasoning = beforeThisCall.reasoning
          answer = beforeThisCall.answer
          textStarted = beforeThisCall.textStarted
          // The dropped attempt may have closed the block with its text. The
          // block of an earlier call is still on the page then, so no first
          // piece of reasoning would open it again.
          setBlockOpen(!textStarted)
        } else if (message.type === 'source-document') {
          documents.push({
            sourceId: message.sourceId,
            mediaType: message.mediaType,
            title: message.title,
          })
        } else if (message.type === 'end') {
          ending = 'end'
        } else {
          ending = 'error'
          setErrorLine(message.message)
        }
        setPending({ userText: text, reasoning, answer, textStarted, answerIndex })
      }
    } catch (error) {
      controllerRef.current = null
      if (leavingRef.current) {
        return
      }
      if (error instanceof AnswerStoppedError) {
        setStopped(true)
      } else {
        setErrorLine(textOf(error))
      }
      await rereadHistory()
      return
    }
    // The loop ends when the stream has closed, not at the "end" message, so
    // a new message cannot meet a conversation that is still busy.
    controllerRef.current = null
    if (leavingRef.current) {
      return
    }

    if (ending === 'end') {
      // The open state of the block stays under the same place, so the block
      // stays as it is at this moment.
      setMessages((shown) => [
        ...shown,
        { role: 'user', text, reasoning: null, source_documents: [] },
        {
          role: 'assistant',
          text: answer,
          reasoning: reasoning === '' ? null : reasoning,
          source_documents: documents,
        },
      ])
      setPending(null)
      setPhase('ready')
      return
    }
    if (ending === 'cut') {
      setErrorLine(CONNECTION_LOST_TEXT)
    }
    await rereadHistory()
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    void sendDraft()
  }

  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key !== 'Enter' || event.shiftKey) {
      return
    }
    // While an input method composes a text, as for Chinese, Enter picks the
    // characters and must not send. Some browsers mark this only with the
    // old key code 229, so both are checked.
    if (event.nativeEvent.isComposing || event.keyCode === 229) {
      return
    }
    event.preventDefault()
    void sendDraft()
  }

  function handleBlockOpenChange(index: number, open: boolean) {
    setOpenBlocks((blocks) => ({ ...blocks, [index]: open }))
    if (pending !== null && index === pending.answerIndex) {
      reasoningChosenRef.current = true
    }
  }

  function reasoningBlock(index: number, text: string) {
    return (
      <ReasoningBlock
        text={text}
        open={openBlocks[index] === true}
        onOpenChange={(open) => handleBlockOpenChange(index, open)}
      />
    )
  }

  function handleStop() {
    controllerRef.current?.abort()
  }

  const canWrite = phase === 'ready'
  const canSend = canWrite && draft.trim() !== ''

  return (
    <main className="chat">
      <div className="chat-messages" ref={scrollRef} onScroll={handleScroll}>
        {phase === 'loading' && <p className="chat-note">Reading the history…</p>}
        {phase === 'notFound' && (
          <p className="error-line" role="alert">
            {notFoundText}
          </p>
        )}
        {messages.map((message, index) => (
          <Fragment key={index}>
            {message.role === 'assistant' && message.reasoning && reasoningBlock(index, message.reasoning)}
            <ChatMessage role={message.role} text={message.text} />
            {message.source_documents.length > 0 && <DocumentsRead documents={message.source_documents} />}
          </Fragment>
        ))}
        {pending !== null && <ChatMessage role="user" text={pending.userText} />}
        {pending !== null && pending.reasoning !== '' && reasoningBlock(pending.answerIndex, pending.reasoning)}
        {pending !== null && pending.textStarted && <ChatMessage role="assistant" text={pending.answer} />}
        {pending !== null && pending.reasoning === '' && !pending.textStarted && phase === 'sending' && (
          <p className="chat-note" role="status">
            The model is working…
          </p>
        )}
      </div>
      {stopped && (
        <p className="notice-line" role="status">
          The answer was stopped.
        </p>
      )}
      {errorLine !== null && (
        <p className="error-line" role="alert">
          {errorLine}
        </p>
      )}
      {phase !== 'notFound' && (
        <form className="message-form" onSubmit={handleSubmit}>
          {/* Read-only rather than disabled while it cannot send, so the box
              keeps the focus and the user can write on after an answer. */}
          <textarea
            aria-label="Message"
            placeholder="Write a message. Enter sends, Shift and Enter makes a new line."
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={handleKeyDown}
            readOnly={!canWrite}
            rows={3}
          />
          {phase === 'sending' ? (
            <button type="button" onClick={handleStop}>
              Stop
            </button>
          ) : (
            <button type="submit" disabled={!canSend}>
              Send
            </button>
          )}
        </form>
      )}
    </main>
  )
}

function textOf(error: unknown): string {
  return error instanceof Error ? error.message : String(error)
}

export default ChatView
