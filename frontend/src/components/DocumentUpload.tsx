import React, { useCallback, useState } from 'react'
import { Upload, Loader2 } from 'lucide-react'
import { uploadDocument } from '../api/client'
import type { DocumentInfo } from '../types'

interface Props {
  onUploaded: (doc: DocumentInfo) => void
}

const ACCEPTED = '.pdf,.docx,.txt,.md'

export function DocumentUpload({ onUploaded }: Props) {
  const [isDragging, setIsDragging] = useState(false)
  const [isUploading, setIsUploading] = useState(false)
  const [uploadError, setUploadError] = useState<string | null>(null)

  const handleFiles = useCallback(
    async (files: FileList | null) => {
      if (!files || files.length === 0) return
      setUploadError(null)
      setIsUploading(true)

      for (const file of Array.from(files)) {
        try {
          const result = await uploadDocument(file)
          onUploaded({
            id: result.document_id,
            filename: result.filename,
            size_bytes: file.size,
            chunk_count: result.chunk_count,
            uploaded_at: new Date().toISOString(),
            status: 'ready',
          })
        } catch (err: unknown) {
          const msg =
            err instanceof Error ? err.message : 'Upload failed.'
          setUploadError(msg)
        }
      }

      setIsUploading(false)
    },
    [onUploaded]
  )

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault()
      setIsDragging(false)
      handleFiles(e.dataTransfer.files)
    },
    [handleFiles]
  )

  return (
    <div>
      <label
        htmlFor="file-upload"
        onDragOver={(e) => {
          e.preventDefault()
          setIsDragging(true)
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={onDrop}
        className={`flex flex-col items-center justify-center gap-2 border-2 border-dashed rounded-xl p-6 cursor-pointer transition-colors ${
          isDragging
            ? 'border-brand-500 bg-brand-50'
            : 'border-gray-300 hover:border-brand-400 hover:bg-gray-50'
        }`}
      >
        {isUploading ? (
          <>
            <Loader2 className="w-8 h-8 text-brand-500 animate-spin" />
            <p className="text-sm text-gray-600">Processing document…</p>
          </>
        ) : (
          <>
            <Upload className="w-8 h-8 text-gray-400" />
            <p className="text-sm font-medium text-gray-700">
              Drop files here or click to upload
            </p>
            <p className="text-xs text-gray-500">PDF, DOCX, TXT, MD — max 50 MB</p>
          </>
        )}
        <input
          id="file-upload"
          type="file"
          accept={ACCEPTED}
          multiple
          className="sr-only"
          onChange={(e) => handleFiles(e.target.files)}
          disabled={isUploading}
          aria-label="Upload document"
        />
      </label>

      {uploadError && (
        <p className="mt-2 text-xs text-red-600 bg-red-50 border border-red-200 rounded-lg px-3 py-2">
          {uploadError}
        </p>
      )}
    </div>
  )
}
