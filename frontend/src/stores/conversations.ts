import { conversationsApi } from "@/api/conversation.api";
import type { IConversation } from "@/interfaces/IConversation";
import { defineStore } from "pinia";
import { ref } from "vue";

export const useConversationsStore = defineStore("conversations", () => {
  const conversations = ref<IConversation[]>([]);

  async function load() {
    conversations.value = await conversationsApi.list();
  }

  async function start(message: string) {
    const newConversation = await conversationsApi.create(message);
    conversations.value.unshift(newConversation);

    return newConversation;
  }
  
  async function remove(id: string) {
    await conversationsApi.remove(id);
    conversations.value = conversations.value.filter((c) => c.id !== id);
  }

  function getById(id: string) {
    return conversations.value.find((c) => c.id === id) || null;
  }

  return { conversations, load, start, remove, getById };
});