import type { IMessage } from "./IMessage";

export interface IChatPayload {
  message: string;
  sources: unknown[] | null;
}

export interface IChatResponse {
    user_message: IMessage;
    assistant_message: IMessage;
}