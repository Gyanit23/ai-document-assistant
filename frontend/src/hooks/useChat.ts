import { useState, useCallback } from 'react'
import { v4 as uuidv4 } from 'crypto'
import { sendMessage } from '../api/client'
import type { ChatMessage } from '../types'

// Simple UUID without external dep
function uid() {
  return Math.random().toString(36).slice(2) + Date.now().toString(36)
}

export function useChat(selectedDocumentIds: string[]) {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const sendUserMessage = useCallback(
    async (text: string) => {
      if (!text.trim() || isLoading) return

      const userMsg: ChatMessage = {
        id: uid(),
        role: 'user',
        content: text.trim(),
      }

      const loadingMsg: ChatMessage = {
        id: uid(),
        role: 'assistant',
        content: '',
        isLoading: true,
      }

      setMessages((prev) => [...prev, userMsg, loadingMsg])
      setIsLoading(true)
      setError(null)

      // Build history from existing messages (exclude the loading placeholder)
      const history = messages.map((m) => ({
        role: m.role,
        content: m.content,
      }))

      try {
        const response = await sendMessage({
          message: text.trim(),
          history,
          document_ids:
            selectedDocumentIds.length > 0 ? selectedDocumentIds : undefined,
        })

        const assistantMsg: ChatMessage = {
          id: uid(),
          role: 'assistant',
          content: response.answer,
          sources: response.sources,
        }

        setMessages((prev) => [
          ...prev.slice(0, -1), // remove loading placeholder
          assistantMsg,
        ])
      } catch (err: unknown) {
        const message =
          err instanceof Error ? err.message : 'Something went wrong.'
        setError(message)
        setMessages((prev) => prev.slice(0, -1)) // remove loading placeholder
      } finally {
        setIsLoading(false)
      }
    },
    [messages, isLoading, selectedDocumentIds]
  )

  const clearChat = useCallback(() => {
    setMessages([])
    setError(null)
  }, [])

  return { messages, isLoading, error, sendUserMessage, clearChat }
}
