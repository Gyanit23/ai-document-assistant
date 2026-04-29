import React, { useEffect, useState, useCallback } from 'react'
import { Bot, BookOpen } from 'lucide-react'
import { DocumentUpload } from './components/DocumentUpload'
import { DocumentList } from './components/DocumentList'
import { ChatWindow } from './components/ChatWindow'
import { listDocuments, deleteDocument } from './api/client'
import type { DocumentInfo } from './types'

export default function App() {
  const [documents, setDocuments] = useState<DocumentInfo[]>([])
  const [selectedIds, setSelectedIds] = useState<string[]>([])

  // Load documents on mount
  useEffect(() => {
    listDocuments()
      .then(setDocuments)
      .catch(() => {
        // Backend may not be running yet — silently ignore
      })
  }, [])

  const handleUploaded = useCallback((doc: DocumentInfo) => {
    setDocuments((prev) => [doc, ...prev])
  }, [])

  const handleToggleSelect = useCallback((id: string) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    )
  }, [])

  const handleDelete = useCallback(async (id: string) => {
    try {
      await deleteDocument(id)
      setDocuments((prev) => prev.filter((d) => d.id !== id))
      setSelectedIds((prev) => prev.filter((x) => x !== id))
    } catch (err) {
      console.error('Delete failed', err)
    }
  }, [])

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* Top nav */}
      <header className="bg-white border-b border-gray-200 px-6 py-3 flex items-center gap-3 shadow-sm">
        <div className="flex items-center gap-2">
          <Bot className="w-6 h-6 text-brand-600" />
          <span className="font-bold text-gray-900 text-lg">
            AI Document Assistant
          </span>
        </div>
        <span className="text-xs text-gray-400 ml-2">RAG-powered chatbot</span>
      </header>

      {/* Main layout */}
      <main className="flex flex-1 overflow-hidden p-4 gap-4">
        {/* Left sidebar — documents */}
        <aside className="w-80 flex-shrink-0 flex flex-col gap-4 overflow-y-auto">
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-4">
            <div className="flex items-center gap-2 mb-3">
              <BookOpen className="w-4 h-4 text-brand-600" />
              <h2 className="font-semibold text-gray-800 text-sm">Documents</h2>
            </div>
            <DocumentUpload onUploaded={handleUploaded} />
          </div>

          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-4 flex-1">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-semibold text-gray-700">
                Uploaded ({documents.length})
              </h3>
              {selectedIds.length > 0 && (
                <button
                  onClick={() => setSelectedIds([])}
                  className="text-xs text-gray-500 hover:text-gray-700"
                >
                  Deselect all
                </button>
              )}
            </div>
            {selectedIds.length === 0 && documents.length > 0 && (
              <p className="text-xs text-gray-400 mb-2">
                Click documents to filter chat to specific files
              </p>
            )}
            <DocumentList
              documents={documents}
              selectedIds={selectedIds}
              onToggleSelect={handleToggleSelect}
              onDelete={handleDelete}
            />
          </div>
        </aside>

        {/* Chat area */}
        <section className="flex-1 min-w-0">
          <ChatWindow selectedDocumentIds={selectedIds} />
        </section>
      </main>
    </div>
  )
}
