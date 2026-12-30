import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi, type Mock } from 'vitest'
import App from './App.tsx'

// The tests replace the browser's fetch with this function. It answers by
// the method and the address, like a small backend.
type Route = (init: RequestInit) => Response | Promise<Response>
let routes: Record<string, Route>
let fakeFetch: Mock<(input: string, init: RequestInit) => Promise<Response>>

function jsonAnswer(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

const ALICE = { id: 1, username: 'alice' }
const NO_TITLE = {
  id: 'c1',
  title: null,
  created_at: '2026-11-25T10:00:00.000Z',
  last_active_at: '2026-11-25T10:00:00.000Z',
}

beforeEach(() => {
  sessionStorage.clear()
  window.location.hash = ''
  routes = {}
  fakeFetch = vi.fn(async (input: string, init: RequestInit) => {
    const route = routes[`${init.method} ${input}`]
    if (route === undefined) {
      return jsonAnswer(500, { detail: `No route in the test for ${init.method} ${input}` })
    }
    return route(init)
  })
  vi.stubGlobal('fetch', fakeFetch)
})

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

function signedInAsAlice(conversations: unknown[]) {
  sessionStorage.setItem('token', 'alice-token')
  routes['GET /api/users/me'] = () => jsonAnswer(200, ALICE)
  routes['GET /api/conversations'] = () => jsonAnswer(200, { conversations })
}

describe('App', () => {
  it('shows the sign-in form when the browser holds no token', () => {
    render(<App />)

    expect(screen.getByRole('textbox', { name: 'User name' })).toBeDefined()
    expect(screen.getByLabelText('Password')).toBeDefined()
    expect(screen.getByRole('button', { name: 'Sign in' })).toBeDefined()
  })

  it('shows the text of the answer for a wrong name or password', async () => {
    routes['POST /api/login/access-token'] = () =>
      jsonAnswer(400, { detail: 'Incorrect user name or password' })
    const user = userEvent.setup()
    render(<App />)

    await user.type(screen.getByRole('textbox', { name: 'User name' }), 'alice')
    await user.type(screen.getByLabelText('Password'), 'wrong')
    await user.click(screen.getByRole('button', { name: 'Sign in' }))

    expect((await screen.findByRole('alert')).textContent).toBe('Incorrect user name or password')
  })

  it('signs in, stores the token and shows the main view', async () => {
    routes['POST /api/login/access-token'] = () => jsonAnswer(200, { access_token: 'alice-token' })
    routes['GET /api/users/me'] = () => jsonAnswer(200, ALICE)
    routes['GET /api/conversations'] = () =>
      jsonAnswer(200, { conversations: [{ ...NO_TITLE, id: 'c2', title: 'About tea' }, NO_TITLE] })
    const user = userEvent.setup()
    render(<App />)

    await user.type(screen.getByRole('textbox', { name: 'User name' }), 'alice')
    await user.type(screen.getByLabelText('Password'), 'right')
    await user.click(screen.getByRole('button', { name: 'Sign in' }))

    expect(await screen.findByText('Signed in as alice')).toBeDefined()
    expect(sessionStorage.getItem('token')).toBe('alice-token')
    const list = screen.getByRole('navigation', { name: 'Conversations' })
    const links = await within(list).findAllByRole('link')
    // The order of the backend, and "New conversation" for no title.
    expect(links.map((link) => link.textContent)).toEqual(['About tea', 'New conversation'])
    expect(links[0].getAttribute('href')).toBe('#/conversations/c2')
  })

  it('removes a token that the backend refuses and shows the sign-in page', async () => {
    sessionStorage.setItem('token', 'old-token')
    routes['GET /api/users/me'] = () => jsonAnswer(401, { detail: 'Could not validate credentials' })
    render(<App />)

    expect(await screen.findByRole('button', { name: 'Sign in' })).toBeDefined()
    expect(sessionStorage.getItem('token')).toBeNull()
  })

  it('keeps the token when the backend cannot be reached', async () => {
    sessionStorage.setItem('token', 'alice-token')
    fakeFetch.mockRejectedValue(new TypeError('Failed to fetch'))
    render(<App />)

    expect((await screen.findByRole('alert')).textContent).toBe(
      'The backend cannot be reached. Try again later.',
    )
    expect(sessionStorage.getItem('token')).toBe('alice-token')
  })

  it('signs out with no call to the backend', async () => {
    signedInAsAlice([NO_TITLE])
    window.location.hash = '#/conversations/c1'
    routes['GET /api/conversations/c1/messages'] = () => jsonAnswer(200, { messages: [] })
    const user = userEvent.setup()
    render(<App />)

    await user.click(await screen.findByRole('button', { name: 'Sign out' }))

    expect(screen.getByRole('button', { name: 'Sign in' })).toBeDefined()
    expect(sessionStorage.getItem('token')).toBeNull()
    expect(window.location.hash).toBe('#/')
  })

  it('shows "Conversation not found" and no box for a message', async () => {
    signedInAsAlice([])
    window.location.hash = '#/conversations/of-bob'
    routes['GET /api/conversations/of-bob/messages'] = () =>
      jsonAnswer(404, { detail: 'Conversation not found' })
    render(<App />)

    expect((await screen.findByRole('alert')).textContent).toBe('Conversation not found')
    expect(screen.queryByRole('textbox', { name: 'Message' })).toBeNull()
  })

  it('shows the history: the user as written, the assistant as Markdown, no HTML', async () => {
    signedInAsAlice([NO_TITLE])
    window.location.hash = '#/conversations/c1'
    routes['GET /api/conversations/c1/messages'] = () =>
      jsonAnswer(200, {
        messages: [
          { role: 'user', text: 'Line one\n**not bold**' },
          { role: 'assistant', text: '## A heading\n\n<b>raw html</b> and **bold**' },
        ],
      })
    render(<App />)

    const question = await screen.findByRole('article', { name: 'Your message' })
    expect(question.textContent).toBe('Line one\n**not bold**')
    const answer = screen.getByRole('article', { name: 'Answer' })
    expect(within(answer).getByRole('heading', { name: 'A heading' })).toBeDefined()
    expect(answer.querySelector('strong')?.textContent).toBe('bold')
    expect(answer.querySelector('b')).toBeNull()
  })

  it('sends with Enter, shows the answer, and reads the list again', async () => {
    signedInAsAlice([NO_TITLE])
    window.location.hash = '#/conversations/c1'
    routes['GET /api/conversations/c1/messages'] = () => jsonAnswer(200, { messages: [] })
    routes['POST /api/conversations/c1/messages'] = () =>
      new Response(
        'data: {"type":"text","text":"Hello"}\n\ndata: {"type":"text","text":" **there**"}\n\ndata: {"type":"end"}\n\n',
        { status: 200, headers: { 'Content-Type': 'text/event-stream' } },
      )
    const user = userEvent.setup()
    render(<App />)
    const box = await screen.findByRole('textbox', { name: 'Message' })
    await screen.findByRole('button', { name: 'Send' })

    await user.type(box, 'Hi{Shift>}{Enter}{/Shift}there{Enter}')

    const answer = await screen.findByRole('article', { name: 'Answer' })
    expect(answer.textContent).toBe('Hello there')
    expect(screen.getByRole('article', { name: 'Your message' }).textContent).toBe('Hi\nthere')
    expect((box as HTMLTextAreaElement).value).toBe('')
    const sent = fakeFetch.mock.calls.find(([, init]) => init.method === 'POST')
    expect(sent?.[1].body).toBe('{"text":"Hi\\nthere"}')
    const listReads = fakeFetch.mock.calls.filter(
      ([input, init]) => input === '/api/conversations' && init.method === 'GET',
    )
    expect(listReads.length).toBe(2)
  })

  it('puts a refused message back into the box and shows the error', async () => {
    signedInAsAlice([NO_TITLE])
    window.location.hash = '#/conversations/c1'
    routes['GET /api/conversations/c1/messages'] = () => jsonAnswer(200, { messages: [] })
    routes['POST /api/conversations/c1/messages'] = () =>
      jsonAnswer(422, { detail: [{ loc: ['body', 'text'], msg: 'The message is too long.' }] })
    const user = userEvent.setup()
    render(<App />)
    const box = await screen.findByRole('textbox', { name: 'Message' })
    await screen.findByRole('button', { name: 'Send' })

    await user.type(box, 'Too long')
    await user.click(screen.getByRole('button', { name: 'Send' }))

    expect((await screen.findByRole('alert')).textContent).toBe('The message is too long.')
    expect((box as HTMLTextAreaElement).value).toBe('Too long')
    expect(screen.queryByRole('article', { name: 'Your message' })).toBeNull()
  })

  it('cannot send a text that is only white space', async () => {
    signedInAsAlice([NO_TITLE])
    window.location.hash = '#/conversations/c1'
    routes['GET /api/conversations/c1/messages'] = () => jsonAnswer(200, { messages: [] })
    const user = userEvent.setup()
    render(<App />)
    const box = await screen.findByRole('textbox', { name: 'Message' })
    await screen.findByRole('button', { name: 'Send' })

    await user.type(box, '   {Enter}')

    expect((screen.getByRole('button', { name: 'Send' }) as HTMLButtonElement).disabled).toBe(true)
    expect(fakeFetch.mock.calls.some(([, init]) => init.method === 'POST')).toBe(false)
  })

  it('says that the connection was lost when the stream closes early, and reads the history', async () => {
    signedInAsAlice([NO_TITLE])
    window.location.hash = '#/conversations/c1'
    let historyReads = 0
    routes['GET /api/conversations/c1/messages'] = () => {
      historyReads += 1
      const messages = historyReads === 1 ? [] : [{ role: 'user', text: 'Hi' }]
      return jsonAnswer(200, { messages })
    }
    routes['POST /api/conversations/c1/messages'] = () =>
      new Response('data: {"type":"text","text":"Hal"}\n\n', { status: 200 })
    const user = userEvent.setup()
    render(<App />)
    const box = await screen.findByRole('textbox', { name: 'Message' })
    await screen.findByRole('button', { name: 'Send' })

    await user.type(box, 'Hi{Enter}')

    expect((await screen.findByRole('alert')).textContent).toBe(
      'The connection was lost before the answer ended.',
    )
    await screen.findByRole('button', { name: 'Send' })
    expect(historyReads).toBe(2)
    expect(screen.queryByRole('article', { name: 'Answer' })).toBeNull()
    expect(screen.getByRole('article', { name: 'Your message' }).textContent).toBe('Hi')
  })

  it('shows the message of an "error" ending and then what the history holds', async () => {
    signedInAsAlice([NO_TITLE])
    window.location.hash = '#/conversations/c1'
    let historyReads = 0
    routes['GET /api/conversations/c1/messages'] = () => {
      historyReads += 1
      const messages = historyReads === 1 ? [] : [{ role: 'user', text: 'Hi' }]
      return jsonAnswer(200, { messages })
    }
    routes['POST /api/conversations/c1/messages'] = () =>
      new Response(
        'data: {"type":"text","text":"Part"}\n\ndata: {"type":"error","message":"The answer could not be completed."}\n\n',
        { status: 200 },
      )
    const user = userEvent.setup()
    render(<App />)
    const box = await screen.findByRole('textbox', { name: 'Message' })
    await screen.findByRole('button', { name: 'Send' })

    await user.type(box, 'Hi{Enter}')

    expect((await screen.findByRole('alert')).textContent).toBe('The answer could not be completed.')
    await vi.waitFor(() => expect(screen.queryByRole('article', { name: 'Answer' })).toBeNull())
    expect(historyReads).toBe(2)
  })

  it('stops an answer: closes the connection, says so, and reads the history', async () => {
    signedInAsAlice([NO_TITLE])
    window.location.hash = '#/conversations/c1'
    let historyReads = 0
    routes['GET /api/conversations/c1/messages'] = () => {
      historyReads += 1
      const messages = historyReads === 1 ? [] : [{ role: 'user', text: 'Hi' }]
      return jsonAnswer(200, { messages })
    }
    let closedByPage = false
    routes['POST /api/conversations/c1/messages'] = (init) => {
      // One piece, then the stream stays open until the page closes it, and
      // fails then as a fetch body does.
      const body = new ReadableStream<Uint8Array>({
        start(controller) {
          controller.enqueue(new TextEncoder().encode('data: {"type":"text","text":"Part"}\n\n'))
          init.signal?.addEventListener('abort', () => {
            closedByPage = true
            controller.error(new DOMException('The operation was aborted.', 'AbortError'))
          })
        },
      })
      return new Response(body, { status: 200 })
    }
    const user = userEvent.setup()
    render(<App />)
    const box = await screen.findByRole('textbox', { name: 'Message' })
    await screen.findByRole('button', { name: 'Send' })
    await user.type(box, 'Hi{Enter}')
    await screen.findByRole('article', { name: 'Answer' })

    await user.click(screen.getByRole('button', { name: 'Stop' }))

    expect(await screen.findByText('The answer was stopped.')).toBeDefined()
    expect(closedByPage).toBe(true)
    await vi.waitFor(() => expect(screen.queryByRole('article', { name: 'Answer' })).toBeNull())
    expect(historyReads).toBe(2)
    expect(screen.getByRole('article', { name: 'Your message' }).textContent).toBe('Hi')
  })

  it('does not send on Enter while an input method composes a text', async () => {
    signedInAsAlice([NO_TITLE])
    window.location.hash = '#/conversations/c1'
    routes['GET /api/conversations/c1/messages'] = () => jsonAnswer(200, { messages: [] })
    render(<App />)
    const box = await screen.findByRole('textbox', { name: 'Message' })
    await screen.findByRole('button', { name: 'Send' })
    fireEvent.change(box, { target: { value: 'ni hao' } })

    fireEvent.keyDown(box, { key: 'Enter', isComposing: true })
    fireEvent.keyDown(box, { key: 'Enter', keyCode: 229 })

    expect(fakeFetch.mock.calls.some(([, init]) => init.method === 'POST')).toBe(false)
    expect((box as HTMLTextAreaElement).value).toBe('ni hao')
  })

  // A body that sends one piece and stays open until the page closes the
  // connection; it then fails as a fetch body does. closed() tells whether
  // the page closed it.
  function heldAnswer(init: RequestInit): { response: Response; closed: () => boolean } {
    let closedByPage = false
    const body = new ReadableStream<Uint8Array>({
      start(controller) {
        controller.enqueue(new TextEncoder().encode('data: {"type":"text","text":"Part"}\n\n'))
        init.signal?.addEventListener('abort', () => {
          closedByPage = true
          controller.error(new DOMException('The operation was aborted.', 'AbortError'))
        })
      },
    })
    return { response: new Response(body, { status: 200 }), closed: () => closedByPage }
  }

  it('takes the sent message and the partial answer off the page when the history cannot be read again', async () => {
    signedInAsAlice([NO_TITLE])
    window.location.hash = '#/conversations/c1'
    let historyReads = 0
    routes['GET /api/conversations/c1/messages'] = () => {
      historyReads += 1
      if (historyReads === 1) {
        return jsonAnswer(200, { messages: [] })
      }
      return jsonAnswer(409, { detail: 'The conversation is still busy. Try again later.' })
    }
    routes['POST /api/conversations/c1/messages'] = (init) => heldAnswer(init).response
    const user = userEvent.setup()
    render(<App />)
    const box = await screen.findByRole('textbox', { name: 'Message' })
    await screen.findByRole('button', { name: 'Send' })
    await user.type(box, 'Hi{Enter}')
    await screen.findByRole('article', { name: 'Answer' })

    await user.click(screen.getByRole('button', { name: 'Stop' }))

    expect((await screen.findByRole('alert')).textContent).toBe(
      'The conversation is still busy. Try again later.',
    )
    expect(historyReads).toBe(2)
    expect(screen.queryByRole('article', { name: 'Your message' })).toBeNull()
    expect(screen.queryByRole('article', { name: 'Answer' })).toBeNull()
  })

  it('closes the connection of an answer when another conversation is opened', async () => {
    signedInAsAlice([NO_TITLE, { ...NO_TITLE, id: 'c2' }])
    window.location.hash = '#/conversations/c1'
    routes['GET /api/conversations/c1/messages'] = () => jsonAnswer(200, { messages: [] })
    routes['GET /api/conversations/c2/messages'] = () =>
      jsonAnswer(200, { messages: [{ role: 'user', text: 'In the other one' }] })
    let answer: { closed: () => boolean } | undefined
    routes['POST /api/conversations/c1/messages'] = (init) => {
      const held = heldAnswer(init)
      answer = held
      return held.response
    }
    const user = userEvent.setup()
    render(<App />)
    const box = await screen.findByRole('textbox', { name: 'Message' })
    await screen.findByRole('button', { name: 'Send' })
    await user.type(box, 'Hi{Enter}')
    await screen.findByRole('article', { name: 'Answer' })

    window.location.hash = '#/conversations/c2'

    expect(await screen.findByText('In the other one')).toBeDefined()
    expect(screen.queryByText('Hi')).toBeNull()
    expect(answer?.closed()).toBe(true)
  })

  it('closes the connection of an answer on sign-out', async () => {
    signedInAsAlice([NO_TITLE])
    window.location.hash = '#/conversations/c1'
    routes['GET /api/conversations/c1/messages'] = () => jsonAnswer(200, { messages: [] })
    let answer: { closed: () => boolean } | undefined
    routes['POST /api/conversations/c1/messages'] = (init) => {
      const held = heldAnswer(init)
      answer = held
      return held.response
    }
    const user = userEvent.setup()
    render(<App />)
    const box = await screen.findByRole('textbox', { name: 'Message' })
    await screen.findByRole('button', { name: 'Send' })
    await user.type(box, 'Hi{Enter}')
    await screen.findByRole('article', { name: 'Answer' })

    await user.click(screen.getByRole('button', { name: 'Sign out' }))

    expect(screen.getByRole('button', { name: 'Sign in' })).toBeDefined()
    expect(answer?.closed()).toBe(true)
  })

  // A body that the test writes to message by message, and closes when it
  // wants. It fails as a fetch body does when the page closes the connection.
  type ControlledAnswer = {
    response: Response
    send: (message: object) => void
    close: () => void
  }

  function controlledAnswer(init: RequestInit): ControlledAnswer {
    let bodyController: ReadableStreamDefaultController<Uint8Array> | undefined
    const body = new ReadableStream<Uint8Array>({
      start(controller) {
        bodyController = controller
        init.signal?.addEventListener('abort', () => {
          controller.error(new DOMException('The operation was aborted.', 'AbortError'))
        })
      },
    })
    return {
      response: new Response(body, { status: 200 }),
      send: (message) =>
        bodyController?.enqueue(new TextEncoder().encode(`data: ${JSON.stringify(message)}\n\n`)),
      close: () => bodyController?.close(),
    }
  }

  // Opens conversation c1 with the given history reads, sends "Hi", and
  // gives the body of the answer to the test.
  async function sendHiWithControlledAnswer(historyReads: () => unknown[]): Promise<ControlledAnswer> {
    signedInAsAlice([NO_TITLE])
    window.location.hash = '#/conversations/c1'
    routes['GET /api/conversations/c1/messages'] = () => jsonAnswer(200, { messages: historyReads() })
    let answer: ControlledAnswer | undefined
    routes['POST /api/conversations/c1/messages'] = (init) => {
      answer = controlledAnswer(init)
      return answer.response
    }
    const user = userEvent.setup()
    render(<App />)
    const box = await screen.findByRole('textbox', { name: 'Message' })
    await screen.findByRole('button', { name: 'Send' })
    await user.type(box, 'Hi{Enter}')
    await vi.waitFor(() => expect(answer).toBeDefined())
    return answer as ControlledAnswer
  }

  function reasoningBlock(): HTMLDetailsElement {
    return screen.getByRole('group', { name: 'Reasoning' }) as HTMLDetailsElement
  }

  it('shows the reasoning open while it arrives, closes it once when the answer starts, and keeps it at the end', async () => {
    const answer = await sendHiWithControlledAnswer(() => [])
    const user = userEvent.setup()

    answer.send({ type: 'reasoning', text: 'The user asks\n' })
    answer.send({ type: 'reasoning', text: 'about tea.' })
    await vi.waitFor(() => expect(reasoningBlock().textContent).toBe('ReasoningThe user asks\nabout tea.'))
    expect(reasoningBlock().open).toBe(true)
    expect(screen.queryByRole('article', { name: 'Answer' })).toBeNull()
    expect(screen.queryByText('The model is working…')).toBeNull()

    answer.send({ type: 'text', text: 'Tea ' })
    await screen.findByRole('article', { name: 'Answer' })
    await vi.waitFor(() => expect(reasoningBlock().open).toBe(false))

    // The user opens the block again; more text does not close it.
    await user.click(screen.getByText('Reasoning'))
    await vi.waitFor(() => expect(reasoningBlock().open).toBe(true))
    answer.send({ type: 'text', text: 'is green.' })
    await vi.waitFor(() =>
      expect(screen.getByRole('article', { name: 'Answer' }).textContent).toBe('Tea is green.'),
    )
    expect(reasoningBlock().open).toBe(true)

    answer.send({ type: 'end' })
    answer.close()
    await screen.findByRole('button', { name: 'Send' })
    // The block is as it was the moment before the end, right above the
    // answer and not inside it.
    const block = reasoningBlock()
    expect(block.open).toBe(true)
    expect(block.textContent).toBe('ReasoningThe user asks\nabout tea.')
    const answerArticle = screen.getByRole('article', { name: 'Answer' })
    expect(block.nextElementSibling).toBe(answerArticle)
    expect(answerArticle.textContent).toBe('Tea is green.')
  })

  it("keeps the user's own choice when the text of the answer starts", async () => {
    const answer = await sendHiWithControlledAnswer(() => [])
    const user = userEvent.setup()
    answer.send({ type: 'reasoning', text: 'Thinking' })
    await vi.waitFor(() => expect(reasoningBlock().open).toBe(true))

    // The user closes the block and opens it again by hand.
    await user.click(screen.getByText('Reasoning'))
    await vi.waitFor(() => expect(reasoningBlock().open).toBe(false))
    await user.click(screen.getByText('Reasoning'))
    await vi.waitFor(() => expect(reasoningBlock().open).toBe(true))

    answer.send({ type: 'text', text: 'Hello' })
    await screen.findByRole('article', { name: 'Answer' })
    expect(reasoningBlock().open).toBe(true)

    answer.send({ type: 'end' })
    answer.close()
    await screen.findByRole('button', { name: 'Send' })
    expect(reasoningBlock().open).toBe(true)
  })

  it('shows reasoning that comes after the text has started in a closed block', async () => {
    const answer = await sendHiWithControlledAnswer(() => [])

    answer.send({ type: 'text', text: 'Hello' })
    await screen.findByRole('article', { name: 'Answer' })
    answer.send({ type: 'reasoning', text: 'Late thought' })
    await vi.waitFor(() => expect(reasoningBlock().textContent).toBe('ReasoningLate thought'))
    expect(reasoningBlock().open).toBe(false)

    answer.send({ type: 'end' })
    answer.close()
    await screen.findByRole('button', { name: 'Send' })
    expect(reasoningBlock().open).toBe(false)
    expect(reasoningBlock().textContent).toBe('ReasoningLate thought')
  })

  it('shows the reasoning without the white space at its end', async () => {
    const answer = await sendHiWithControlledAnswer(() => [])

    // The real model ends each paragraph of its reasoning with two line
    // breaks. Shown as they are, they make an empty line at the bottom of the
    // open block.
    answer.send({ type: 'reasoning', text: 'First thought.\n\n' })
    await vi.waitFor(() => expect(reasoningBlock().textContent).toBe('ReasoningFirst thought.'))

    // The line breaks between two paragraphs stay.
    answer.send({ type: 'reasoning', text: 'Second thought.\n\n' })
    await vi.waitFor(() =>
      expect(reasoningBlock().textContent).toBe('ReasoningFirst thought.\n\nSecond thought.'),
    )

    answer.send({ type: 'text', text: 'Tea.' })
    answer.send({ type: 'end' })
    answer.close()
    await screen.findByRole('button', { name: 'Send' })
    expect(reasoningBlock().textContent).toBe('ReasoningFirst thought.\n\nSecond thought.')
  })

  it('drops the text and the reasoning of an attempt that was given up, and shows the new attempt', async () => {
    const answer = await sendHiWithControlledAnswer(() => [])
    answer.send({ type: 'reasoning', text: 'Old thought' })
    answer.send({ type: 'text', text: 'Old start' })
    await vi.waitFor(() =>
      expect(screen.getByRole('article', { name: 'Answer' }).textContent).toBe('Old start'),
    )
    expect(reasoningBlock().textContent).toBe('ReasoningOld thought')

    // The page is as it was before the first piece of the answer.
    answer.send({ type: 'reset-step' })
    expect(await screen.findByText('The model is working…')).toBeDefined()
    expect(screen.queryByRole('article', { name: 'Answer' })).toBeNull()
    expect(document.querySelector('details')).toBeNull()
    expect(screen.getByRole('article', { name: 'Your message' }).textContent).toBe('Hi')

    // The block of the new attempt opens and closes as that of any answer.
    answer.send({ type: 'reasoning', text: 'New thought' })
    await vi.waitFor(() => expect(reasoningBlock().textContent).toBe('ReasoningNew thought'))
    expect(reasoningBlock().open).toBe(true)
    answer.send({ type: 'text', text: 'New answer' })
    await vi.waitFor(() =>
      expect(screen.getByRole('article', { name: 'Answer' }).textContent).toBe('New answer'),
    )
    expect(reasoningBlock().open).toBe(false)

    answer.send({ type: 'end' })
    answer.close()
    await screen.findByRole('button', { name: 'Send' })
    expect(screen.getByRole('article', { name: 'Answer' }).textContent).toBe('New answer')
    expect(reasoningBlock().textContent).toBe('ReasoningNew thought')
  })

  it("keeps the user's own choice for the block after an attempt was given up", async () => {
    const answer = await sendHiWithControlledAnswer(() => [])
    const user = userEvent.setup()
    answer.send({ type: 'reasoning', text: 'Old thought' })
    await vi.waitFor(() => expect(reasoningBlock().open).toBe(true))
    await user.click(screen.getByText('Reasoning'))
    await vi.waitFor(() => expect(reasoningBlock().open).toBe(false))

    answer.send({ type: 'reset-step' })
    await screen.findByText('The model is working…')
    answer.send({ type: 'reasoning', text: 'New thought' })

    await vi.waitFor(() => expect(reasoningBlock().textContent).toBe('ReasoningNew thought'))
    expect(reasoningBlock().open).toBe(false)
  })

  // Waits until the answer on the page is exactly this text.
  async function waitForAnswerText(text: string) {
    await vi.waitFor(() => expect(screen.getByRole('article', { name: 'Answer' }).textContent).toBe(text))
  }

  async function waitForReasoning(text: string) {
    await vi.waitFor(() => expect(reasoningBlock().textContent).toBe(`Reasoning${text}`))
  }

  // Ends the answer and waits until it stands in the list of messages.
  async function endAnswer(answer: ControlledAnswer) {
    answer.send({ type: 'end' })
    answer.close()
    await screen.findByRole('button', { name: 'Send' })
  }

  it('drops only the text of the call that is tried again, and shows nothing for a "start-step"', async () => {
    const answer = await sendHiWithControlledAnswer(() => [])
    answer.send({ type: 'text', text: 'First. ' })
    answer.send({ type: 'start-step' })
    answer.send({ type: 'text', text: 'Old start' })
    // One answer, with no mark and no line break between the two calls.
    await waitForAnswerText('First. Old start')

    answer.send({ type: 'reset-step' })
    await waitForAnswerText('First.')
    answer.send({ type: 'text', text: 'New answer' })
    await waitForAnswerText('First. New answer')

    await endAnswer(answer)
    await waitForAnswerText('First. New answer')
  })

  it('drops only the reasoning of the call that is tried again', async () => {
    const answer = await sendHiWithControlledAnswer(() => [])
    answer.send({ type: 'reasoning', text: 'First thought. ' })
    answer.send({ type: 'start-step' })
    answer.send({ type: 'reasoning', text: 'Old thought' })
    await waitForReasoning('First thought. Old thought')

    answer.send({ type: 'reset-step' })
    await waitForReasoning('First thought.')
    answer.send({ type: 'reasoning', text: 'New thought' })
    await waitForReasoning('First thought. New thought')

    answer.send({ type: 'text', text: 'Tea.' })
    await endAnswer(answer)
    await waitForReasoning('First thought. New thought')
  })

  it('keeps the first text when a call is tried again that had given nothing', async () => {
    const answer = await sendHiWithControlledAnswer(() => [])
    answer.send({ type: 'text', text: 'First. ' })
    answer.send({ type: 'start-step' })
    answer.send({ type: 'reset-step' })
    answer.send({ type: 'text', text: 'New answer' })
    await waitForAnswerText('First. New answer')

    await endAnswer(answer)
    await waitForAnswerText('First. New answer')
  })

  it('drops all that the answer has shown when no "start-step" came', async () => {
    const answer = await sendHiWithControlledAnswer(() => [])
    answer.send({ type: 'text', text: 'Old start' })
    answer.send({ type: 'reset-step' })
    answer.send({ type: 'text', text: 'New answer' })
    await waitForAnswerText('New answer')

    await endAnswer(answer)
    await waitForAnswerText('New answer')
  })

  it('drops only what came after the second of two "start-step" messages', async () => {
    const answer = await sendHiWithControlledAnswer(() => [])
    answer.send({ type: 'text', text: 'First. ' })
    answer.send({ type: 'start-step' })
    answer.send({ type: 'text', text: 'Second. ' })
    answer.send({ type: 'start-step' })
    answer.send({ type: 'text', text: 'Old start' })
    answer.send({ type: 'reset-step' })
    answer.send({ type: 'text', text: 'New answer' })
    await waitForAnswerText('First. Second. New answer')

    await endAnswer(answer)
    await waitForAnswerText('First. Second. New answer')
  })

  it('keeps the first text when one call is tried again two times', async () => {
    const answer = await sendHiWithControlledAnswer(() => [])
    answer.send({ type: 'text', text: 'First. ' })
    answer.send({ type: 'start-step' })
    answer.send({ type: 'text', text: 'Old start' })
    answer.send({ type: 'reset-step' })
    answer.send({ type: 'text', text: 'Second start' })
    // The place of the "start-step" holds for every reset of this call.
    answer.send({ type: 'reset-step' })
    answer.send({ type: 'text', text: 'New answer' })
    await waitForAnswerText('First. New answer')

    await endAnswer(answer)
    await waitForAnswerText('First. New answer')
  })

  it('opens the reasoning block again when the text that closed it is dropped', async () => {
    const answer = await sendHiWithControlledAnswer(() => [])
    answer.send({ type: 'reasoning', text: 'First thought.' })
    answer.send({ type: 'start-step' })
    await vi.waitFor(() => expect(reasoningBlock().open).toBe(true))
    answer.send({ type: 'text', text: 'Old start' })
    await vi.waitFor(() => expect(reasoningBlock().open).toBe(false))

    answer.send({ type: 'reset-step' })
    await vi.waitFor(() => expect(reasoningBlock().open).toBe(true))
    expect(reasoningBlock().textContent).toBe('ReasoningFirst thought.')

    // The text of the new attempt closes the block, as that of any answer.
    answer.send({ type: 'text', text: 'New answer' })
    await waitForAnswerText('New answer')
    expect(reasoningBlock().open).toBe(false)
  })

  it('leaves the reasoning block closed when an earlier call had closed it', async () => {
    const answer = await sendHiWithControlledAnswer(() => [])
    answer.send({ type: 'reasoning', text: 'First thought.' })
    answer.send({ type: 'text', text: 'First. ' })
    answer.send({ type: 'start-step' })
    answer.send({ type: 'text', text: 'Old start' })
    await waitForAnswerText('First. Old start')

    answer.send({ type: 'reset-step' })
    await waitForAnswerText('First.')
    expect(reasoningBlock().open).toBe(false)
  })

  it("keeps the user's own choice for the block when a later call is tried again", async () => {
    const answer = await sendHiWithControlledAnswer(() => [])
    const user = userEvent.setup()
    answer.send({ type: 'reasoning', text: 'First thought.' })
    await vi.waitFor(() => expect(reasoningBlock().open).toBe(true))
    await user.click(screen.getByText('Reasoning'))
    await vi.waitFor(() => expect(reasoningBlock().open).toBe(false))
    answer.send({ type: 'start-step' })
    answer.send({ type: 'text', text: 'Old start' })
    await waitForAnswerText('Old start')

    answer.send({ type: 'reset-step' })
    await vi.waitFor(() => expect(screen.queryByRole('article', { name: 'Answer' })).toBeNull())
    expect(reasoningBlock().open).toBe(false)
  })

  it('shows no reasoning block for an answer that has no reasoning', async () => {
    const answer = await sendHiWithControlledAnswer(() => [])

    answer.send({ type: 'text', text: 'Hello' })
    await screen.findByRole('article', { name: 'Answer' })
    answer.send({ type: 'end' })
    answer.close()
    await screen.findByRole('button', { name: 'Send' })

    expect(document.querySelector('details')).toBeNull()
  })

  it('shows the stored reasoning of the history in a closed block that opens', async () => {
    signedInAsAlice([NO_TITLE])
    window.location.hash = '#/conversations/c1'
    routes['GET /api/conversations/c1/messages'] = () =>
      jsonAnswer(200, {
        messages: [
          { role: 'user', text: 'First', reasoning: null },
          { role: 'assistant', text: 'With **reasoning**', reasoning: 'Step one\n**Step two**' },
          { role: 'user', text: 'Second', reasoning: null },
          { role: 'assistant', text: 'Without', reasoning: null },
        ],
      })
    const user = userEvent.setup()
    render(<App />)
    await screen.findAllByRole('article', { name: 'Answer' })

    expect(document.querySelectorAll('details').length).toBe(1)
    const block = reasoningBlock()
    expect(block.open).toBe(false)
    expect(block.nextElementSibling).toBe(screen.getAllByRole('article', { name: 'Answer' })[0])

    await user.click(screen.getByText('Reasoning'))

    await vi.waitFor(() => expect(reasoningBlock().open).toBe(true))
    // Plain text with its line breaks, not Markdown.
    const text = block.querySelector('.reasoning-text')
    expect(text?.textContent).toBe('Step one\n**Step two**')
    expect(block.querySelector('strong')).toBeNull()
  })

  it('takes the reasoning of a stopped answer off the page when the history is read again', async () => {
    let historyReads = 0
    const answer = await sendHiWithControlledAnswer(() => {
      historyReads += 1
      return historyReads === 1 ? [] : [{ role: 'user', text: 'Hi', reasoning: null }]
    })
    const user = userEvent.setup()
    answer.send({ type: 'reasoning', text: 'Thinking' })
    await vi.waitFor(() => expect(reasoningBlock()).toBeDefined())

    await user.click(screen.getByRole('button', { name: 'Stop' }))

    expect(await screen.findByText('The answer was stopped.')).toBeDefined()
    await vi.waitFor(() => expect(historyReads).toBe(2))
    await screen.findByRole('button', { name: 'Send' })
    expect(screen.queryByRole('group', { name: 'Reasoning' })).toBeNull()
    expect(screen.getByRole('article', { name: 'Your message' }).textContent).toBe('Hi')
  })

  it('takes the reasoning of an answer that ends with "error" off the page when the history is read again', async () => {
    let historyReads = 0
    const answer = await sendHiWithControlledAnswer(() => {
      historyReads += 1
      return historyReads === 1 ? [] : [{ role: 'user', text: 'Hi', reasoning: null }]
    })
    answer.send({ type: 'reasoning', text: 'Thinking' })
    await vi.waitFor(() => expect(reasoningBlock()).toBeDefined())

    answer.send({ type: 'error', message: 'The answer could not be completed.' })
    answer.close()

    expect((await screen.findByRole('alert')).textContent).toBe('The answer could not be completed.')
    await vi.waitFor(() => expect(historyReads).toBe(2))
    await screen.findByRole('button', { name: 'Send' })
    expect(screen.queryByRole('group', { name: 'Reasoning' })).toBeNull()
  })

  it('shows the error of the reader when the stream breaks its format', async () => {
    signedInAsAlice([NO_TITLE])
    window.location.hash = '#/conversations/c1'
    routes['GET /api/conversations/c1/messages'] = () => jsonAnswer(200, { messages: [] })
    routes['POST /api/conversations/c1/messages'] = () =>
      new Response('data: {"type":"text","text":"Part"}\n\ndata: not json\n\n', { status: 200 })
    const user = userEvent.setup()
    render(<App />)
    const box = await screen.findByRole('textbox', { name: 'Message' })
    await screen.findByRole('button', { name: 'Send' })

    await user.type(box, 'Hi{Enter}')

    expect((await screen.findByRole('alert')).textContent).toBe(
      'The answer arrived in a form that the page cannot read.',
    )
  })

  describe('the documents that an answer read', () => {
    const BRIDGE = { sourceId: 'd1', mediaType: 'text/plain', title: 'The bridge' }
    const RIVER = { sourceId: 'd2', mediaType: 'text/plain', title: 'The river' }

    function userMessage(text: string) {
      return { role: 'user', text, reasoning: null, source_documents: [] }
    }

    function assistantMessage(text: string, documents: object[]) {
      return { role: 'assistant', text, reasoning: null, source_documents: documents }
    }

    function sendDocuments(answer: ControlledAnswer, documents: object[]) {
      for (const document of documents) {
        answer.send({ type: 'source-document', ...document })
      }
    }

    // Sends documents and waits until the page has read them. The page shows
    // nothing for a document while the answer arrives, so a later piece of text
    // is the mark: the reader gives the messages in order. The backend never
    // sends a text after a document, but the reader takes one.
    async function sendDocumentsAndWaitUntilRead(answer: ControlledAnswer, documents: object[]) {
      sendDocuments(answer, documents)
      answer.send({ type: 'text', text: ' Later text.' })
      await vi.waitFor(() =>
        expect(screen.getByRole('article', { name: 'Answer' }).textContent).toContain('Later text.'),
      )
    }

    // The lists of documents on the page, one for each answer that has one.
    function findDocumentLists(): Promise<HTMLElement[]> {
      return screen.findAllByRole('list', { name: 'Documents read' })
    }

    function titlesIn(list: HTMLElement): (string | null)[] {
      return within(list)
        .getAllByRole('listitem')
        .map((item) => item.textContent)
    }

    // The heading and the list are in the element right below the answer.
    function expectRightBelow(answer: HTMLElement, list: HTMLElement) {
      const block = answer.nextElementSibling as HTMLElement
      expect(block.contains(list)).toBe(true)
      expect(within(block).getByText('Documents read')).toBeDefined()
    }

    // The answers of these tests hold no list of their own, so any list in the
    // chat would be one of documents, also one with no name.
    function expectNoDocumentList() {
      expect(within(screen.getByRole('main')).queryByRole('list')).toBeNull()
      expect(document.body.textContent).not.toContain('Documents read')
    }

    it('shows the titles in the order of the stream, right below the answer that read them', async () => {
      const answer = await sendHiWithControlledAnswer(() => [
        userMessage('Hello'),
        assistantMessage('Hello, Alice.', []),
      ])

      answer.send({ type: 'text', text: 'Until May.' })
      sendDocuments(answer, [RIVER, BRIDGE])
      await endAnswer(answer)

      const lists = await findDocumentLists()
      expect(lists).toHaveLength(1)
      expect(titlesIn(lists[0])).toEqual(['The river', 'The bridge'])
      const newAnswer = screen.getAllByRole('article', { name: 'Answer' })[1]
      expect(newAnswer.textContent).toBe('Until May.')
      expectRightBelow(newAnswer, lists[0])
      expect(screen.queryByRole('alert')).toBeNull()
    })

    it('shows no list while the answer still arrives, and shows it when the answer has ended', async () => {
      const answer = await sendHiWithControlledAnswer(() => [])
      answer.send({ type: 'text', text: 'Until ' })
      answer.send({ type: 'text', text: 'May.' })
      await waitForAnswerText('Until May.')
      expectNoDocumentList()

      await sendDocumentsAndWaitUntilRead(answer, [BRIDGE])
      expectNoDocumentList()
      expect(screen.queryByRole('alert')).toBeNull()
      expect(screen.getByRole('button', { name: 'Stop' })).toBeDefined()

      await endAnswer(answer)
      const [list] = await findDocumentLists()
      expect(titlesIn(list)).toEqual(['The bridge'])
    })

    it('shows no list and no heading in a conversation that read no document', async () => {
      const answer = await sendHiWithControlledAnswer(() => [
        userMessage('Hello'),
        assistantMessage('Hello, Alice.', []),
      ])
      await screen.findByText('Hello, Alice.')
      expectNoDocumentList()

      answer.send({ type: 'text', text: 'I do not know.' })
      await endAnswer(answer)

      expect(screen.getAllByRole('article', { name: 'Answer' })).toHaveLength(2)
      expectNoDocumentList()
    })

    it('keeps the list under its own answer while the next answer arrives and when it has ended', async () => {
      const firstAnswer = await sendHiWithControlledAnswer(() => [])
      firstAnswer.send({ type: 'text', text: 'Until May.' })
      sendDocuments(firstAnswer, [BRIDGE])
      await endAnswer(firstAnswer)
      let secondAnswer: ControlledAnswer | undefined
      routes['POST /api/conversations/c1/messages'] = (init) => {
        secondAnswer = controlledAnswer(init)
        return secondAnswer.response
      }
      const user = userEvent.setup()

      async function expectOneListBelowTheFirstAnswer() {
        const lists = await findDocumentLists()
        expect(lists).toHaveLength(1)
        expectRightBelow(screen.getAllByRole('article', { name: 'Answer' })[0], lists[0])
      }

      await user.type(screen.getByRole('textbox', { name: 'Message' }), 'Bye{Enter}')
      await vi.waitFor(() => expect(secondAnswer).toBeDefined())
      const heldAnswer = secondAnswer as unknown as ControlledAnswer
      heldAnswer.send({ type: 'text', text: 'Goodbye.' })
      await screen.findByText('Goodbye.')
      expect(screen.getByRole('button', { name: 'Stop' })).toBeDefined()
      await expectOneListBelowTheFirstAnswer()

      await endAnswer(heldAnswer)
      await expectOneListBelowTheFirstAnswer()
    })

    it('shows the list of the history under the answer that carries it, and none under the others', async () => {
      signedInAsAlice([NO_TITLE])
      window.location.hash = '#/conversations/c1'
      routes['GET /api/conversations/c1/messages'] = () =>
        jsonAnswer(200, {
          messages: [
            userMessage('How long is the bridge closed?'),
            // The model wrote a text before it asked for a tool. The last
            // text of the answer carries the documents.
            assistantMessage('Let me look.', []),
            assistantMessage('Until May.', [BRIDGE, RIVER]),
            userMessage('Thank you'),
            assistantMessage('You are welcome.', []),
          ],
        })
      render(<App />)

      const lists = await findDocumentLists()

      expect(lists).toHaveLength(1)
      expect(titlesIn(lists[0])).toEqual(['The bridge', 'The river'])
      const answers = screen.getAllByRole('article', { name: 'Answer' })
      expect(answers.map((answer) => answer.textContent)).toEqual([
        'Let me look.',
        'Until May.',
        'You are welcome.',
      ])
      expectRightBelow(answers[1], lists[0])
    })

    it('shows the list that the history holds after an "error" message', async () => {
      let historyReads = 0
      const answer = await sendHiWithControlledAnswer(() => {
        historyReads += 1
        return historyReads === 1 ? [] : [userMessage('Hi'), assistantMessage('Until', [BRIDGE])]
      })
      answer.send({ type: 'text', text: 'Until' })
      answer.send({ type: 'error', message: 'The answer could not be completed.' })
      answer.close()

      const [list] = await findDocumentLists()

      expect(historyReads).toBe(2)
      expect(titlesIn(list)).toEqual(['The bridge'])
      expectRightBelow(screen.getByRole('article', { name: 'Answer' }), list)
      expect(screen.getByRole('alert').textContent).toBe('The answer could not be completed.')
    })

    it('shows no list after an "error" message when the history holds none', async () => {
      let historyReads = 0
      const answer = await sendHiWithControlledAnswer(() => {
        historyReads += 1
        return historyReads === 1 ? [] : [userMessage('Hi'), assistantMessage('Until', [])]
      })
      answer.send({ type: 'text', text: 'Until' })
      answer.send({ type: 'error', message: 'The answer could not be completed.' })
      answer.close()

      await screen.findByRole('button', { name: 'Send' })

      expect(historyReads).toBe(2)
      expect(screen.getByRole('article', { name: 'Answer' }).textContent).toBe('Until')
      expectNoDocumentList()
    })

    it('shows the list that the history holds when the stream was cut between two documents', async () => {
      let historyReads = 0
      const answer = await sendHiWithControlledAnswer(() => {
        historyReads += 1
        return historyReads === 1 ? [] : [userMessage('Hi'), assistantMessage('Until May.', [BRIDGE, RIVER])]
      })
      answer.send({ type: 'text', text: 'Until May.' })
      sendDocuments(answer, [BRIDGE])
      answer.close()

      const lists = await findDocumentLists()

      expect(historyReads).toBe(2)
      expect(lists).toHaveLength(1)
      expect(titlesIn(lists[0])).toEqual(['The bridge', 'The river'])
    })

    it('shows what the history holds after "Stop", and not the documents of the stream', async () => {
      let historyReads = 0
      const answer = await sendHiWithControlledAnswer(() => {
        historyReads += 1
        return historyReads === 1 ? [] : [userMessage('Hi'), assistantMessage('Until May.', [])]
      })
      const user = userEvent.setup()
      answer.send({ type: 'text', text: 'Until May.' })
      await sendDocumentsAndWaitUntilRead(answer, [BRIDGE])

      await user.click(screen.getByRole('button', { name: 'Stop' }))
      await screen.findByRole('button', { name: 'Send' })

      expect(historyReads).toBe(2)
      expect(screen.getByText('The answer was stopped.')).toBeDefined()
      await waitForAnswerText('Until May.')
      expectNoDocumentList()
    })

    it('shows what the history holds after a broken format, and not the documents of the stream', async () => {
      let historyReads = 0
      const answer = await sendHiWithControlledAnswer(() => {
        historyReads += 1
        return historyReads === 1 ? [] : [userMessage('Hi'), assistantMessage('Until May.', [RIVER])]
      })
      answer.send({ type: 'text', text: 'Until May.' })
      // The second document has no title and no media type.
      sendDocuments(answer, [BRIDGE, { sourceId: 'd3' }])
      await screen.findByRole('button', { name: 'Send' })

      expect(historyReads).toBe(2)
      expect(screen.getByRole('alert').textContent).toBe(
        'The answer arrived in a form that the page cannot read.',
      )
      const lists = await findDocumentLists()
      expect(lists).toHaveLength(1)
      expect(titlesIn(lists[0])).toEqual(['The river'])
    })

    // The backend sends this order when the runtime tries a call of the model
    // again: the documents come at the end, after the text of the new attempt.
    it('shows the list of an answer whose call of the model was tried again before the documents came', async () => {
      const answer = await sendHiWithControlledAnswer(() => [])
      answer.send({ type: 'start-step' })
      answer.send({ type: 'text', text: 'Old' })
      answer.send({ type: 'reset-step' })
      answer.send({ type: 'text', text: 'New' })
      sendDocuments(answer, [BRIDGE])
      await endAnswer(answer)

      const lists = await findDocumentLists()

      expect(lists).toHaveLength(1)
      expect(titlesIn(lists[0])).toEqual(['The bridge'])
      const shownAnswer = screen.getByRole('article', { name: 'Answer' })
      expect(shownAnswer.textContent).toBe('New')
      expectRightBelow(shownAnswer, lists[0])
    })

    it('shows a title that holds HTML or Markdown as exactly these characters', async () => {
      const titles = [
        '<img src="missing.png" onerror="document.title = \'changed\'">',
        '<script>document.title = "changed"</script>',
        '![a picture](https://attacker.example/x.png?d=secret)',
        '[a link](https://attacker.example/page) and <https://attacker.example/other>',
        '# **Bold**  with two spaces &amp; an entity',
      ]
      const documents = titles.map((title, index) => ({
        sourceId: `d${index}`,
        mediaType: 'text/plain',
        title,
      }))
      // One answer from the history and one from the stream, with the same titles.
      const answer = await sendHiWithControlledAnswer(() => [
        userMessage('Hello'),
        assistantMessage('From the history.', documents),
      ])
      answer.send({ type: 'text', text: 'From the stream.' })
      sendDocuments(answer, documents)
      await endAnswer(answer)

      const lists = await findDocumentLists()

      expect(lists).toHaveLength(2)
      for (const list of lists) {
        const items = within(list).getAllByRole('listitem')
        expect(items).toHaveLength(titles.length)
        items.forEach((item, index) => expect(item.textContent).toBe(titles[index]))
        expect(list.querySelector('img, a, script')).toBeNull()
      }
    })

    it('gives each id of the page one time only when two answers have a list', async () => {
      const answer = await sendHiWithControlledAnswer(() => [
        userMessage('Hello'),
        assistantMessage('From the history.', [BRIDGE]),
      ])
      answer.send({ type: 'text', text: 'From the stream.' })
      sendDocuments(answer, [BRIDGE])
      await endAnswer(answer)

      expect(await findDocumentLists()).toHaveLength(2)
      const ids = Array.from(document.querySelectorAll('[id]'), (element) => element.id)
      expect(new Set(ids).size).toBe(ids.length)
    })

    it('shows two documents with the same title as two lines', async () => {
      const answer = await sendHiWithControlledAnswer(() => [])
      answer.send({ type: 'text', text: 'Until May.' })
      sendDocuments(answer, [BRIDGE, { ...BRIDGE, sourceId: 'd3' }])
      await endAnswer(answer)

      const [list] = await findDocumentLists()

      expect(titlesIn(list)).toEqual(['The bridge', 'The bridge'])
    })
  })
})
