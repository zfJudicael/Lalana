<template>
    <article class="flex items-start gap-3">
        <div class="min-w-0 max-w-[88%] space-y-1 sm:max-w-[82%]">
            <div
                class="rounded-2xl rounded-tl-sm text-sm text-slate-800"
            >
                <div class="prose prose-slate max-w-none"
                    v-html="useRenderMarkdown(props.message.content)"
                />
                <div class="mt-3 flex flex-wrap items-top gap-2"
                    v-if="props.message.sources && props.message.sources.length > 0"
                >
                    <span class="text-xs font-semibold uppercase tracking-wide text-slate-500 mt-1">
                      Sources :
                    </span>
                    <ul class="border border-blue-200 bg-blue-50 text-xs rounded font-semibold text-blue-800">
                        <li v-for="(source, index) in props.message.sources" :key="index" class="px-2 py-1">
                            {{ source }}
                        </li>
                    </ul>
                </div>
            </div>
        </div>
    </article>
</template>

<script setup lang="ts">
import type { IMessage } from '@/interfaces/IMessage';
import useRenderMarkdown from '@/composables/renderMarkdown';

const props = defineProps<{
    message: IMessage
}>()
</script>