export interface IMessage {
  id: number;
  role: "user" | "assistant";
  content: string;
  sources: string[] | null;
  created_at: string;
}