import React from 'react'
import { FileText, Trash2, CheckCircle, Loader2, AlertCircle } from 'lucide-react'
import type { DocumentInfo } from '../types'

interface Props {
  documents: DocumentInfo[]
  selectedIds: string[]
  onToggleSelect: (id: string) => void
  onDelete: (id: string) => void
}

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`
}

function StatusIcon({ status }: { status: DocumentInfo['status'] }) {
  if (status === 'ready')
    return <CheckCircle className="w-4 h-4 text-green-500 flex-shrink-0" />
  if (status === 'processing')
    return (
      <Loader2 className="w-4 h-4 text-yellow-500 animate-spin flex-shrink-0" />
    )
  return <AlertCircle className="w-4 h-4 text-red-500 flex-shrink-0" />
}

export function DocumentList({
  documents,
  selectedIds,
  onToggleSelect,
  onDelete,
}: Props) {
  if (documents.length === 0) {
    return (
      <p className="text-sm text-gray-400 text-center py-4">
        No documents yet. Upload one above.
      </p>
    )
  }

  return (
    <ul className="space-y-2" aria-label="Uploaded documents">
      {documents.map((doc) => {
        const isSelected = selectedIds.includes(doc.id)
        const checkboxId = `doc-select-${doc.id}`

        return (
          <li key={doc.id} className="flex items-center gap-2">
            {/* Hidden native checkbox for proper ARIA semantics */}
            <input
              type="checkbox"
              id={checkboxId}
              checked={isSelected}
              onChange={() => onToggleSelect(doc.id)}
              className="sr-only"
              aria-label={`Select ${doc.filename}`}
            />

            {/* Visible label styled as the card */}
            <label
              htmlFor={checkboxId}
              className={`flex flex-1 items-center gap-3 rounded-xl border px-3 py-2.5 cursor-pointer transition-colors min-w-0 ${
                isSelected
                  ? 'border-brand-500 bg-brand-50'
                  : 'border-gray-200 hover:border-gray-300 bg-white'
              }`}
            >
              <FileText
                className={`w-5 h-5 flex-shrink-0 ${
                  isSelected ? 'text-brand-600' : 'text-gray-400'
                }`}
              />
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-gray-800 truncate">
                  {doc.filename}
                </p>
                <p className="text-xs text-gray-500">
                  {formatBytes(doc.size_bytes)} · {doc.chunk_count} chunks
                </p>
              </div>
              <StatusIcon status={doc.status} />
            </label>

            {/* Delete button — separate from the label to avoid nesting */}
            <button
              type="button"
              onClick={() => onDelete(doc.id)}
              className="flex-shrink-0 text-gray-400 hover:text-red-500 transition-colors p-1.5 rounded-lg hover:bg-red-50"
              aria-label={`Delete ${doc.filename}`}
            >
              <Trash2 className="w-4 h-4" />
            </button>
          </li>
        )
      })}
    </ul>
  )
}
