<template>
  <UDashboardGroup unit="px" storage="local" storage-key="lalana-chat">
    <!-- Barre latérale gauche : navigation et historique du chat -->
    <UDashboardSidebar
      v-model:open="sidebarOpen"
      v-model:collapsed="sidebarCollapsed"
      collapsible
      resizable
      :default-size="272"
      :min-size="232"
      :max-size="340"
      :collapsed-size="68"
      class="border-r border-slate-200/80 bg-white text-slate-900"
    >
      <template #toggle="{ open, toggle }">
        <UButton
          type="button"
          color="neutral"
          variant="ghost"
          size="md"
          class="lg:hidden"
          :aria-label="open ? 'Fermer le menu du chat' : 'Ouvrir le menu du chat'"
          :aria-expanded="open"
          @click="toggle"
        >
          <UIcon :name="open ? 'x' : 'lucide:menu'" size-class="size-5" />
        </UButton>
      </template>

      <template #header="{ collapsed }">
        <RouterLink
          to="/"
          class="inline-flex min-h-10 min-w-0 items-center gap-2.5 rounded-lg px-1 py-1 text-slate-900 no-underline transition-colors hover:text-blue-700"
          :class="collapsed ? 'mx-auto justify-center' : ''"
        >
          <LalanaLogo />
          <span v-if="!collapsed" class="flex min-w-0 flex-col leading-tight">
            <span class="truncate text-base font-bold tracking-tight">Lalana</span>
            <span class="truncate text-xs font-medium text-slate-600">
              Code de la Route
            </span>
          </span>
        </RouterLink>
      </template>
      
      <template #default="{ collapsed }">
        <div class="flex flex-col gap-5">
          <!-- Bouton Nouvelle discussion -->
          <UButton
            type="button"
            color="primary"
            variant="soft"
            size="lg"
            :block="!collapsed"
            aria-label="Nouvelle discussion"
            class="min-h-11 font-semibold cursor-pointer"
            :class="collapsed ? 'mx-auto justify-center px-0 size-11' : 'justify-start'"
            @click="startConversation"
          >
            <template #leading>
              <UIcon name="material-symbols:chat-add-on-rounded" class="size-6" />
            </template>
            <span v-if="!collapsed">Nouvelle discussion</span>
          </UButton>

          <!-- Historique des discussions -->
          <nav v-if="!collapsed" aria-label="Discussions récentes" class="flex flex-col gap-1.5">
            <p class="px-2.5 text-xs font-semibold uppercase tracking-wider text-slate-500">
              Discussions récentes
            </p>

            <ul class="flex flex-col gap-1">
              <li class="text-sm text-slate-400 px-2.5 py-3" 
                v-if="conversationStore.conversations.length == 0"
              >Aucune discussion</li>

              <li
                v-for="conversation in conversationStore.conversations"
                :key="conversation.id"
                class="group flex items-center justify-between gap-1 rounded-lg px-2 py-1 text-sm transition-colors"
                :class="
                  route.params.id === conversation.id
                    ? 'bg-blue-50 font-semibold '
                    : 'text-slate-700 hover:bg-slate-50'
                "
              >
                <button
                  type="button"
                  class="min-w-0 flex-1 cursor-pointer truncate py-1 text-start"
                  :aria-current="route.params.id === conversation.id ? 'page' : undefined"
                  @click="selectConversation(conversation.id)"
                >
                  {{ conversation.title || 'Nouvelle discussion' }}
                </button>

                <UDropdownMenu
                  :items="getConversationMenuItems(conversation)"
                  :content="{ align: 'end' }"
                >
                  <UButton
                    type="button"
                    color="neutral"
                    variant="ghost"
                    size="sm"
                    icon="lucide:ellipsis-vertical"
                    aria-label="Options de la conversation"
                    class="shrink-0 cursor-pointer"
                  />
                </UDropdownMenu>
              </li>
            </ul>
          </nav>
        </div>
      </template>

      <template #footer="{ collapsed }">
        <div class="flex w-full flex-col gap-2 border-t border-slate-200/80 pt-3">
          <UButton
            to="/"
            color="neutral"
            variant="ghost"
            size="md"
            :block="!collapsed"
            aria-label="Retour à l’accueil"
            class="min-h-10 font-medium text-slate-700"
            :class="collapsed ? 'mx-auto justify-center px-0 size-10' : 'justify-start'"
          >
            <template #leading>
              <UIcon name="lucide:compass" size-class="size-4" />
            </template>
            <span v-if="!collapsed">Accueil Lalana</span>
          </UButton>

          <p
            v-if="!collapsed"
            class="flex items-center gap-1.5 px-2.5 pb-1 text-xs text-slate-500"
          >
            <UIcon name="lucide:scale" size-class="size-3.5 text-blue-700" />
            <span>Loi n° 2017-002 · Madagascar</span>
          </p>
        </div>
      </template>
    </UDashboardSidebar>

    <!-- Panneau principal du chat (rendu par les routes enfants) -->
    <router-view />

    <!-- Modal de confirmation de suppression -->
    <UModal
      v-model:open="deleteModalOpen"
      title="Supprimer la conversation"
      :description="`Voulez-vous vraiment supprimer « ${conversationToDelete?.title || 'Nouvelle discussion'} » ? Cette action est irréversible.`"
      :ui="{ 
        footer: 'justify-end'
      }"
    >
      <template #footer="{ close }">
        <UButton
          type="button"
          label="Annuler"
          color="neutral"
          variant="outline"
          class="cursor-pointer"
          :disabled="isDeleting"
          @click="close"
        />
        <UButton
          label="Supprimer"
          color="error"
          class="cursor-pointer"
          @click="confirmDelete"
          :loading="isDeleting"
        />
      </template>
    </UModal>
  </UDashboardGroup>
</template>


<script setup lang="ts">
import { onMounted, ref } from 'vue'
import type { DropdownMenuItem } from '@nuxt/ui'
import LalanaLogo from '@/components/Logo.vue'
import { useRoute, useRouter } from 'vue-router'
import { useConversationsStore } from '@/stores/conversations'
import type { IConversation } from '@/interfaces/IConversation'

const sidebarOpen = ref(false)
const sidebarCollapsed = ref(false)

const route = useRoute()
const router = useRouter()

const toast = useToast()

const conversationStore = useConversationsStore()

onMounted(async () => {
  try{
    await conversationStore.load()
  }catch{}
})

const startConversation = () => {
  router.push({ name: 'chat-new' })
}

const selectedConversationId = ref<string | undefined>()
const selectConversation = (id: string) => {
  selectedConversationId.value = id

  router.push({ name: 'conversation', params: { id } })
}

const deleteModalOpen = ref(false)
const conversationToDelete = ref<IConversation | null>(null)
const isDeleting = ref(false)

const openDeleteModal = (conversation: IConversation) => {
  conversationToDelete.value = conversation
  deleteModalOpen.value = true
}

const getConversationMenuItems = (conversation: IConversation): DropdownMenuItem[] => [
  {
    label: 'Supprimer',
    icon: 'lucide:trash-2',
    color: 'error',
    onSelect: () => openDeleteModal(conversation),
  },
]

const confirmDelete = async () => {
  if (!conversationToDelete.value || isDeleting.value) return

  const targetId = conversationToDelete.value.id
  isDeleting.value = true

  try {
    await conversationStore.remove(targetId)

    deleteModalOpen.value = false
    conversationToDelete.value = null

    if (route.params.id === targetId || selectedConversationId.value === targetId) {
      selectedConversationId.value = undefined
      router.push({ name: 'chat-new' })
    }

    toast.add({
      title: 'Conversation supprimée',
      description: 'La conversation a été supprimée avec succès.',
      color: 'success',
    })
  } catch (error) {
    toast.add({
      title: 'Erreur de suppression',
      description: 'Une erreur est survenue lors de la suppression de la conversation',
      color: 'error',
    })
  } finally {
    isDeleting.value = false
  }
}
</script>