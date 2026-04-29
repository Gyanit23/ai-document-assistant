import React from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Loader2, FileText } from 'lucide-react'
import type { ChatMessage } from '../types'

interface Props {
  message: ChatMessage
}

export function MessageBubble({ message }: Props) {
  const isUser = message.role === 'user'

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}>
      <div
        className={`max-w-[75%] rounded-2xl px-4 py-3 ${
          isUser
            ? 'bg-brand-600 text-white'
            : 'bg-gray-100 text-gray-900 border border-gray-200'
        }`}
      >
        {message.isLoading ? (
          <div className="flex items-center gap-2 text-gray-500">
            <Loader2 className="w-4 h-4 animate-spin" />
            <span className="text-sm">Thinking...</span>
          </div>
        ) : (
          <>
            <div className="prose prose-sm max-w-none">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {message.content}
              </ReactMarkdown>
            </div>

            {message.sources && message.sources.length > 0 && (
              <div className="mt-3 pt-3 border-t border-gray-300">
                <p className="text-xs font-semibold text-gray-600 mb-2">
                  Sources:
                </p>
                <div className="space-y-1">
                  {message.sources.map((src, idx) => (
                    <div
                      key={idx}
                      className="flex items-start gap-2 text-xs text-gray-700"
                    >
                      <FileText className="w-3 h-3 mt-0.5 flex-shrink-0" />
                      <div>
                        <span className="font-medium">{src.filename}</span>
                        {src.page !== null && (
                          <span className="text-gray-500">
                            {' '}
                            (page {src.page + 1})
                          </span>
                        )}
                        <p className="text-gray-600 mt-0.5 italic">
                          "{src.excerpt}"
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
