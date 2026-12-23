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
          <MessageForm
            v-model:message="message"
            v-model:isSending="isLoading"
            @sendMessage="startConversation"
          />
        </div>
      </div>
    </template>
  </UDashboardPanel>
</template>

<script setup lang="ts">
import { conversationsApi } from '@/api/conversation.api';
import ChatNavbar from '@/components/chat/ChatNavbar.vue';
import { useConversationsStore } from '@/stores/conversations';
import MessageForm from '@/components/chat/MessageForm.vue'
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
