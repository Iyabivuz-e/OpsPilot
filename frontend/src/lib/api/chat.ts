
import { z } from "zod"
import { api } from "./client"


export const MessageSchema = z.object({
  id: z.string(),
  role: z.enum(["user", "assistant"]),
  content: z.string(),
  status: z.string().optional(),
  created_at: z.string(),
})

export type Message = z.infer<typeof MessageSchema>

const BackendMessageSchema = z.object({
  message_id: z.string(),
  role: z.enum(["user", "assistant"]),
  content: z.string(),
  status: z.string(),
  created_at: z.string(),
})

const ConversationMessagesSchema = z.object({
  conversation_id: z.string(),
  title: z.string(),
  messages: z.array(BackendMessageSchema),
  created_at: z.string(),
  updated_at: z.string(),
})


export const ConversationSchema = z.object({
  conversation_id: z.string(),
  title: z.string(),
  messages: z.array(MessageSchema),
  created_at: z.string(),
  updated_at: z.string(),
})

export const chatKeys = {
  all: ["conversations"] as const,
  messages: (id: string) => ["conversations", id, "messages"] as const,
}

export async function listConversations(signal?: AbortSignal) {
  const { data } = await api.get("/api/v1/chat/chats", { signal })
  return z.array(ConversationSchema).parse(data)
}

export async function getMessages(id: string, signal?: AbortSignal) {
  const { data } = await api.get(
    `/api/v1/chat/conversations/${encodeURIComponent(id)}/messages`,
    { signal }
  )

  const conversation = ConversationMessagesSchema.parse(data)

  return conversation.messages.map((message) => ({
    id: message.message_id,
    role: message.role,
    content: message.content,
    status: message.status,
    created_at: message.created_at,
  }))
}


export async function sendMessage(
  id: string,
  content: string,
  onToken: (token: string) => void
) {
  const baseURL = api.defaults.baseURL ?? window.location.origin
  const url = new URL("/api/v1/chat/stream", baseURL)

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    Accept: "text/event-stream",
    "X-Request-ID": crypto.randomUUID(),
  }

  const token = window.sessionStorage.getItem("opspilot_access_token")

  if (token) {
    headers.Authorization = `Bearer ${token}`
  }

  const response = await fetch(url, {
    method: "POST",
    credentials: "include",
    headers,
    body: JSON.stringify({
      message: content,
      conversation_id: id,
    }),
  })

  if (!response.ok) {
    const errorText = await response.text()
    throw new Error(errorText || `Chat request failed: ${response.status}`)
  }

  if (!response.body) {
    throw new Error("The server did not return a streaming response.")
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ""
  let completed = false

  function processFrame(frame: string) {
    let event = ""
    const dataLines: string[] = []

    for (const line of frame.split(/\r?\n/)) {
      if (line.startsWith("event:")) {
        event = line.slice(6).trim()
      } else if (line.startsWith("data:")) {
        dataLines.push(line.slice(5).trim())
      }
    }

    if (!dataLines.length) return

    const data = dataLines.join("\n")

    if (event === "token") {
      const parsed = JSON.parse(data)
      if (typeof parsed.token === "string") {
        onToken(parsed.token)
      }
    } else if (event === "done") {
      completed = true
    } else if (event === "error") {
      const parsed = JSON.parse(data)
      throw new Error(parsed.error || "The assistant response failed.")
    }
  }

  try {
    while (true) {
      const { value, done } = await reader.read()

      if (done) break

      buffer += decoder.decode(value, { stream: true })

      let boundary = buffer.search(/\r?\n\r?\n/)

      while (boundary !== -1) {
        const frame = buffer.slice(0, boundary)
        const separator = buffer.slice(boundary).match(/^\r?\n\r?\n/)?.[0] ?? "\n\n"

        buffer = buffer.slice(boundary + separator.length)

        processFrame(frame)
        boundary = buffer.search(/\r?\n\r?\n/)
      }
    }

    buffer += decoder.decode()

    if (buffer.trim()) {
      processFrame(buffer)
    }

    if (!completed) {
      throw new Error("The assistant stream ended unexpectedly.")
    }
  } finally {
    reader.releaseLock()
  }
}

