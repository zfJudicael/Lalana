<template>
  <UDashboardPanel class="bg-slate-50 text-slate-900">
    <template #header>
      <ChatNavbar />
    </template>

    <template #body>
      <div v-if="isLoading" class="flex-1 flex items-center justify-center">
        <UIcon name="lucide:loader-circle" class="size-8 animate-spin text-gray-400" />
      </div>

      <div v-else class="mx-auto flex w-full max-w-3xl flex-col gap-6">
        <div
          role="log"
          aria-label="Fil de conversation"
          aria-live="polite"
          class="flex flex-col gap-5"
        >
          <template v-for="message in messages" :key="message.id">
            <UserMessage v-if="message.role === 'user'" :message  ="message" />
            <AssistantMessage v-else-if="message.role === 'assistant'" :message="message" />
          </template>
        </div>
        
        <div 
          v-if="isSending"
          class="text-gray-500 flex items-center gap-1">
          <p class="text-sm">En cours de traitement</p>
          <UIcon name="svg-spinners:3-dots-fade" class="size-5" />
        </div>

        <div ref="bottomRef"></div>
      </div>

      </template>

      <template #footer>
        <div class="border-t border-slate-200/80 bg-white/95 px-4 py-3 backdrop-blur-md sm:px-6 sm:py-4">
          <div class="mx-auto w-full max-w-3xl">
            <form class="flex flex-col gap-2" @submit.prevent>
              <label for="chat-message-input" class="visually-hidden">
                Votre question sur le Code de la Route
              </label>

              <div
                class="flex items-end gap-2 rounded-2xl border border-slate-200 bg-slate-50 p-2 transition-colors focus-within:border-blue-700 focus-within:bg-white focus-within:ring-2 focus-within:ring-blue-700/15"
              >
                <UTextarea
                  id="chat-message-input"
                  v-model="message"
                  variant="none"
                  :rows="1"
                  :maxrows="5"
                  autoresize
                  fixed
                  placeholder="Posez votre question..."
                  class="min-w-0 flex-1"
                  :ui="{
                    base: 'bg-transparent px-2 py-2 text-sm text-slate-900 placeholder:text-slate-500',
                  }"
                />

                <UButton
                  type="submit"
                  color="primary"
                  size="lg"
                  icon="lucide:arrow-right"
                  aria-label="Envoyer le message"
                  class="min-h-10 shrink-0 rounded-xl"
                  :disabled="message.trim().length == 0 || isSending"
                  @click="sendMessage"
                />
              </div>

              <p class="flex items-center justify-between gap-2 px-1 text-xs text-slate-500">
                <span>Entrée pour envoyer · Maj + Entrée pour un retour à la ligne</span>
                <span class="hidden items-center gap-1 sm:inline-flex">
                  <UIcon name="lucide:scale" size-class="size-3.5 text-blue-700" />
                  <span>Basé sur la Loi n° 2017-002</span>
                </span>
              </p>
            </form>
          </div>
        </div>
      </template>
  </UDashboardPanel>
</template>

<script setup lang="ts">
import { conversationsApi } from '@/api/conversation.api';
import ChatNavbar from '@/components/chat/ChatNavbar.vue'
import type { IMessage } from '@/interfaces/IMessage';

import { computed, nextTick, onMounted, ref, watch } from 'vue';

import { useRoute } from 'vue-router';

const toast = useToast()
const route = useRoute();


const conversationId = computed(() => route.params.id as string | undefined);

const messages = ref< IMessage[] >([]);

const bottomRef = ref<HTMLElement | null>(null);

const scrollToBottom = async () => {
  await nextTick();

  bottomRef.value?.scrollIntoView({
    behavior: 'smooth',
    block: 'end',
  });
};

watch(messages, () => {
  scrollToBottom();
});

const isLoading = ref(false);
const loadMessages = async () => {
  try {
    isLoading.value = true;
    if (conversationId.value) {
      messages.value = await conversationsApi.messages(conversationId.value);
    }
  } catch (error) {
    console.error('Erreur lors du chargement des messages :', error);
  } finally {
    isLoading.value = false;
    scrollToBottom();
  }
};

watch(conversationId, async () => {
  await loadMessages();
});

onMounted(async () => {
  if (messages.value.length === 0) {
    await loadMessages();
  }
});

const message = ref<string>('');
const isSending = ref(false)
const sendMessage = async () => {
  if (!conversationId.value) return;

  try {
    isSending.value = true;

    let tempId = Date.now();
    let userMessage: IMessage = {
      id: tempId,
      role: 'user',
      content: message.value,
      sources: null,
      created_at: new Date().toISOString(),
    };
    messages.value.push(userMessage);

    const { user_message, assistant_message } = await conversationsApi.chat(conversationId.value, {
      message: message.value,
      sources: [],
    });

    const index = messages.value.findIndex(msg => msg.id === tempId);

    if (index !== -1) {
      messages.value[index] = user_message;
    }

    messages.value.push(assistant_message);
  } catch (error) {
    toast.add({
      title: 'Erreur d\'envoi',
      description: 'Une erreur est survenue lors de l\'envoi du message.',
      color: 'error',
    });
  } finally {
    message.value = '';
    isSending.value = false;
  }
};
</script>