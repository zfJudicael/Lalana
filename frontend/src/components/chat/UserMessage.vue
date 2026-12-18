<template>
    <article class="flex justify-end">
        <div class="max-w-[85%] space-y-1 sm:max-w-[75%]">
          <div
            class="rounded-2xl rounded-tr-sm bg-blue-700 px-4 py-3 text-sm leading-relaxed text-white shadow-sm"
          >
            <p>{{ props.message.content }}</p>
          </div>
        </div>
    </article>
</template>

<script setup lang="ts">
const props = defineProps<{
    message: {
        id: number,
        role: 'user' | 'assistant',
        content: string,
        source?: string,
    }
}>()
</script>