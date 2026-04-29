export interface DocumentInfo {
  id: string
  filename: string
  size_bytes: number
  chunk_count: number
  uploaded_at: string
  status: 'processing' | 'ready' | 'error'
}

export interface Source {
  document_id: string
  filename: string
  page: number | null
  chunk_index: number
  excerpt: string
}

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  sources?: Source[]
  isLoading?: boolean
}

export interface ChatRequest {
  message: string
  history: { role: string; content: string }[]
  document_ids?: string[]
}

export interface ChatResponse {
  answer: string
  sources: Source[]
  model: string
}

export interface UploadResponse {
  document_id: string
  filename: string
  chunk_count: number
  message: string
}
