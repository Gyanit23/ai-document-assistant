import axios from 'axios'
import type {
  ChatRequest,
  ChatResponse,
  DocumentInfo,
  UploadResponse,
} from '../types'

const api = axios.create({
  baseURL: '/',
  timeout: 60000,
})

// Documents
export async function uploadDocument(file: File): Promise<UploadResponse> {
  const form = new FormData()
  form.append('file', file)
  const { data } = await api.post<UploadResponse>('/documents/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export async function listDocuments(): Promise<DocumentInfo[]> {
  const { data } = await api.get<{ documents: DocumentInfo[] }>('/documents/')
  return data.documents
}

export async function deleteDocument(documentId: string): Promise<void> {
  await api.delete(`/documents/${documentId}`)
}

// Chat
export async function sendMessage(request: ChatRequest): Promise<ChatResponse> {
  const { data } = await api.post<ChatResponse>('/chat/', request)
  return data
}

// Health
export async function checkHealth(): Promise<boolean> {
  try {
    await api.get('/health')
    return true
  } catch {
    return false
  }
}
