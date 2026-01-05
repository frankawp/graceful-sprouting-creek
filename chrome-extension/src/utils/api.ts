export interface Message {
  role: 'user' | 'assistant' | 'system'
  content: string
}

export interface ChatResponse {
  content: string
  metadata_refs?: Array<{
    content: string
    score: number
    metadata: Record<string, any>
  }>
}

export async function sendMessage(messages: Message[], apiBase: string): Promise<ChatResponse> {
  const response = await fetch(`${apiBase}/api/chat/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      messages: messages.map((m) => ({ role: m.role, content: m.content })),
      stream: false,
    }),
  })

  if (!response.ok) {
    throw new Error(`API error: ${response.status}`)
  }

  return response.json()
}

export async function searchMetadata(query: string, apiBase: string): Promise<any[]> {
  const response = await fetch(`${apiBase}/api/metadata/search`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ query, limit: 10 }),
  })

  if (!response.ok) {
    throw new Error(`API error: ${response.status}`)
  }

  const data = await response.json()
  return data
}

export async function explainSQL(sql: string, apiBase: string): Promise<any> {
  const response = await fetch(`${apiBase}/api/sql/explain`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ sql, detailed: true }),
  })

  if (!response.ok) {
    throw new Error(`API error: ${response.status}`)
  }

  return response.json()
}

export async function diagnoseSQL(sql: string, errorMessage: string, apiBase: string): Promise<any> {
  const response = await fetch(`${apiBase}/api/sql/diagnose`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ sql, error_message: errorMessage }),
  })

  if (!response.ok) {
    throw new Error(`API error: ${response.status}`)
  }

  return response.json()
}
