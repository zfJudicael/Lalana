<template>
  <UDashboardPanel class="bg-slate-50 text-slate-900">
    <template #header>
      <ChatNavbar />
    </template>

    <template #body>
      <div class="mx-auto flex w-full flex-1 max-w-3xl flex-col justify-center gap-6">
        <div class="text-center">
          <p class="text-2xl font-bold text-slate-900">
            Bonjour et bienvenue sur Lalana !
          </p>
          <p class="mt-2 text-sm text-slate-600">
            Posez-moi une question sur les règles de circulation, les véhicules,
            le permis ou les sanctions à propos du Code de la Route malgache.
          </p>
        </div>

        <div class="mx-auto w-full max-w-3xl">
          <form class="flex flex-col gap-2" @submit.prevent>
            <label for="chat-message-input" class="visually-hidden">
              Votre question sur le Code de la Route
            </label>

            <div
              class="flex items-end justify-center gap-2 rounded-2xl border border-slate-200 bg-white p-2 shadow-xs transition-colors focus-within:border-blue-700 focus-within:ring-2 focus-within:ring-blue-700/15"
            >
              <UTextarea
                v-model="message"
                id="chat-message-input"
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
                :disabled="message.trim().length == 0"
                size="lg"
                icon="lucide:arrow-right"
                aria-label="Envoyer le message"
                class="min-h-10 shrink-0 rounded-xl"
                @click="startConversation"
                :loading="isLoading"
              />
            </div>
          </form>
        </div>
      </div>
    </template>
  </UDashboardPanel>
</template>

<script setup lang="ts">
import { conversationsApi } from '@/api/conversation.api';
import ChatNavbar from '@/components/chat/ChatNavbar.vue';
import { useConversationsStore } from '@/stores/conversations';
import { ref } from 'vue';
import { useRouter } from 'vue-router'

const { start } = useConversationsStore()

const toast = useToast()
const router = useRouter()

const message = ref<string>('')

const isLoading = ref<boolean>(false)
const startConversation = async () => {
  try{
    isLoading.value = true
    const newConversation = await start(message.value)

    await conversationsApi.chat(newConversation.id, {
      message: message.value,
      sources: [],
    })

    router.push({ name: 'conversation', params: { id: newConversation.id } })
  } catch (error) {
    toast.add({
      title: 'Erreur de démarrage',
      description: 'Une erreur est survenue lors du démarrage de la conversation.',
      color: 'error',
    })
  }finally {
    message.value = ''
    isLoading.value = false
  }
}
</script>
