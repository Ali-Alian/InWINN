// Messages of the website itself, instead of the boxes of the browser. components/Messages.jsx shows them.
import { create } from 'zustand'

export const useMessages = create(() => ({ toast: null, question: null }))

// A short message that stays for a few seconds, also when the page changes
export function tell(text, { wrong = false } = {}) {
  useMessages.setState({ toast: { text, wrong, key: Date.now() } })
}

// A question before something is done: if (await ask({ title, text, yes })) ...
export const ask = (question) => new Promise((resolve) => {
  const answer = (value) => {
    useMessages.setState({ question: null })
    resolve(value)
  }
  useMessages.setState({ question: { ...question, answer } })
})
