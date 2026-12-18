import type { IChatPayload, IChatResponse } from "@/interfaces/IChat";
import type { IConversation } from "@/interfaces/IConversation";
import type { IMessage } from "@/interfaces/IMessage";
import { http } from "@/api/client";

export const conversationsApi = {
  list: () =>
    http.get<IConversation[]>("/conversations").then((r) => r.data),

  create: (message: string) =>
    http.post<IConversation>("/conversations", { message }).then((r) => r.data),

  messages: (id: string) =>
    http.get<IMessage[]>(`/conversations/${id}/messages`).then((r) => r.data),

  chat: (id: string, payload: IChatPayload) =>
    http
      .post<IChatResponse>(`/conversations/${id}`, payload)
      .then((r) => r.data),

  remove: (id: string) =>
    http.delete(`/conversations/${id}`).then(() => undefined),
};