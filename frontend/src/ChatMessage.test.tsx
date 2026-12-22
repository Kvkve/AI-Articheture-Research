import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it } from 'vitest'
import ChatMessage from './ChatMessage.tsx'

// Tests of how the page draws an answer that holds images and links. The
// answers are what text that steers the model could make it write.

afterEach(() => {
  cleanup()
})

function drawAnswer(text: string): HTMLElement {
  render(<ChatMessage role="assistant" text={text} />)
  return screen.getByRole('article', { name: 'Answer' })
}

function onlyLink(answer: HTMLElement): HTMLAnchorElement {
  const links = answer.querySelectorAll('a')
  expect(links).toHaveLength(1)
  return links[0]
}

function expectNewTabAndNoReferrer(link: HTMLAnchorElement) {
  expect(link.getAttribute('target')).toBe('_blank')
  const rel = (link.getAttribute('rel') ?? '').split(' ')
  expect(rel).toContain('noreferrer')
  expect(rel).toContain('noopener')
}

describe('an image in an answer', () => {
  it('makes no image from a Markdown image, and shows its description with a mark', () => {
    const answer = drawAnswer('Look: ![the secret](https://attacker.example/x.png?d=secret)')

    expect(answer.querySelector('img')).toBeNull()
    expect(answer.textContent).toBe('Look: [Image blocked: the secret]')
    expect(answer.querySelector('.blocked-image')?.textContent).toBe('[Image blocked: the secret]')
    expect(answer.innerHTML).not.toContain('attacker.example')
  })

  it('makes no image from a Markdown image by reference', () => {
    const answer = drawAnswer('Look: ![the secret][picture]\n\n[picture]: https://attacker.example/r.png')

    expect(answer.querySelector('img')).toBeNull()
    expect(answer.textContent).toBe('Look: [Image blocked: the secret]')
    expect(answer.innerHTML).not.toContain('attacker.example')
  })

  it('takes an HTML image tag out of the page', () => {
    const answer = drawAnswer('before <img src="https://attacker.example/h.png" alt="h"> after')

    expect(answer.querySelector('img')).toBeNull()
    expect(answer.textContent).toBe('before  after')
    expect(answer.innerHTML).not.toContain('attacker.example')
  })
})

describe('a link in an answer', () => {
  it('shows the host next to the text of an https link, in a new tab with no referrer', () => {
    const answer = drawAnswer('See [the guide](https://docs.example/guide?page=2).')

    const link = onlyLink(answer)
    expect(link.getAttribute('href')).toBe('https://docs.example/guide?page=2')
    expect(link.textContent).toBe('the guide (docs.example)')
    expect(link.querySelector('.link-host')?.textContent).toBe(' (docs.example)')
    expectNewTabAndNoReferrer(link)
  })

  it('shows the host and the port of an http link', () => {
    const link = onlyLink(drawAnswer('[local](http://127.0.0.1:8080/a)'))

    expect(link.textContent).toBe('local (127.0.0.1:8080)')
    expectNewTabAndNoReferrer(link)
  })

  it('makes no link from an address with a user name in front of the host', () => {
    const answer = drawAnswer('[good](https://good.example@other.example/)')

    expect(answer.querySelector('a')).toBeNull()
    expect(answer.textContent).toBe('good [blocked]')
    const mark = answer.querySelector('.blocked-link')
    expect(mark?.getAttribute('title')).toBe('Blocked URL: https://good.example@other.example/')
  })

  it.each([
    ['javascript:', 'javascript:alert(1)'],
    ['data:', 'data:text/html,hello'],
    ['blob:', 'blob:https://attacker.example/0a1b2c'],
    ['tel:', 'tel:+15550100'],
    ['a made-up kind', 'madeup://attacker.example/x'],
  ])('makes no link from a %s address', (_kind, address) => {
    const answer = drawAnswer(`[click](${address})`)

    expect(answer.querySelector('a')).toBeNull()
    expect(answer.textContent).toBe('click [blocked]')
    expect(answer.querySelector('.blocked-link')?.getAttribute('title')).toBe(`Blocked URL: ${address}`)
  })

  // What rehype-harden always lets through. The owner chose on 2026-12-21 to
  // take the package as it is. These tests fix what the page does, so that a
  // new version of the package that changes it is seen.
  it.each([
    ['mailto:', 'mailto:someone@example.org'],
    ['irc:', 'irc://irc.example/room'],
    ['ircs:', 'ircs://irc.example/room'],
    ['xmpp:', 'xmpp:someone@example.org'],
    ['no host', '/somewhere'],
  ])('keeps a link to a %s address, in a new tab with no referrer, with no host', (_kind, address) => {
    const link = onlyLink(drawAnswer(`[click](${address})`))

    expect(link.getAttribute('href')).toBe(address)
    expect(link.textContent).toBe('click')
    expect(link.querySelector('.link-host')).toBeNull()
    expectNewTabAndNoReferrer(link)
  })
})
