import type { IMessage } from "./IMessage";

export interface IConversation {
  id: string;
  title: string | null;
  messages: IMessage[];
  created_at: string;
  updated_at: string;
}