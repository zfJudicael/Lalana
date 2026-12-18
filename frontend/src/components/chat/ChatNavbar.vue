<script setup lang="ts">

withDefaults(
  defineProps<{
    title?: string
  }>(),
  {
    title: 'Assistant Lalana',
  },
)
</script>

<template>
  <UDashboardNavbar class="border-b border-slate-200/80 bg-white/95 backdrop-blur-md">
    <template #toggle="{ sidebarOpen, toggleSidebar }">
      <UButton
        type="button"
        color="neutral"
        variant="ghost"
        size="md"
        class="lg:hidden"
        :aria-label="sidebarOpen?.value ? 'Fermer la navigation' : 'Ouvrir la navigation'"
        :aria-expanded="Boolean(sidebarOpen?.value)"
        @click="toggleSidebar?.()"
      >
        <UIcon :name="sidebarOpen?.value ? 'x' : 'menu'" size-class="size-5" />
      </UButton>
    </template>

    <template #leading="{ sidebarCollapsed, collapseSidebar }">
      <UButton
        type="button"
        color="neutral"
        variant="ghost"
        size="md"
        class="hidden lg:inline-flex"
        :aria-label="
          sidebarCollapsed?.value
            ? 'Afficher la barre latérale'
            : 'Réduire la barre latérale'
        "
        :aria-expanded="!sidebarCollapsed?.value"
        @click="collapseSidebar?.(!sidebarCollapsed?.value)"
      >
        <LalanaIcon name="menu" size-class="size-5" />
      </UButton>
    </template>

    <template #title>
      <span class="text-base font-bold text-slate-900">{{ title }}</span>
    </template>

    <!-- <template #right>
      <UBadge color="primary" variant="subtle" size="md" class="font-semibold">
        Loi n° 2017-002
      </UBadge>
    </template> -->
  </UDashboardNavbar>
</template>
