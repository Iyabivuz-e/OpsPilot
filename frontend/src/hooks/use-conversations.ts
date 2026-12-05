
"use client"

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { chatKeys, getMessages, sendMessage, type Message } from "@/lib/api/chat"

export function useConversation(conversationId: string) {
  const qc = useQueryClient()
  const key = chatKeys.messages(conversationId)

  const messages = useQuery({
    queryKey: key,
    queryFn: ({ signal }) => getMessages(conversationId, signal),
  })

  const send = useMutation({
    mutationFn: async (content: string) => {
      const assistantId = `stream-${crypto.randomUUID()}`

      // Add an empty assistant message before streaming starts.
      qc.setQueryData<Message[]>(key, (old = []) => [
        ...old,
        {
          id: assistantId,
          role: "assistant",
          content: "",
          created_at: new Date().toISOString(),
        },
      ])

      await sendMessage(conversationId, content, (token) => {
        // Append every incoming token to the assistant message.
        qc.setQueryData<Message[]>(key, (old = []) =>
          old.map((message) =>
            message.id === assistantId
              ? { ...message, content: message.content + token }
              : message
          )
        )
      })
    },

    onMutate: async (content) => {
      await qc.cancelQueries({ queryKey: key })

      const previous = qc.getQueryData<Message[]>(key)

      const optimistic: Message = {
        id: `temp-${crypto.randomUUID()}`,
        role: "user",
        content,
        created_at: new Date().toISOString(),
      }

      qc.setQueryData<Message[]>(key, (old = []) => [
        ...old,
        optimistic,
      ])

      return { previous }
    },

    onError: (_err, _content, ctx) => {
      qc.setQueryData(key, ctx?.previous)
    },

    onSettled: () => {
      qc.invalidateQueries({ queryKey: key })
    },
  })

  return { messages, send }
}
