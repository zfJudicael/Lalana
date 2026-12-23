<template>
    <form class="flex flex-col gap-2" @submit.prevent>
        <label for="chat-message-input" class="hidden">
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
                @keydown.enter.exact.prevent="()=>{
                    if(message.trim().length > 0 && !isLoading) $emit('sendMessage')
                }"
                @keydown.shift.enter.stop
            />
    
            <UButton
                type="submit"
                color="primary"
                size="lg"
                icon="lucide:arrow-right"
                aria-label="Envoyer le message"
                class="min-h-10 shrink-0 rounded-xl"
                :disabled="message.trim().length == 0 || isLoading"
                @click="$emit('sendMessage')"
                :loading="isLoading"
            />
        </div>
    </form>
</template>

<script setup lang="ts">
const isLoading = defineModel('isLoading', { 
    type: Boolean,
    required: true,
    default: false
})

const message = defineModel('message', { 
    type: String,
    required: true
})

defineEmits(['sendMessage'])
</script>