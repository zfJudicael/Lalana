<script setup lang="ts">
import LalanaLogo from '@/components/Logo.vue'

interface Feature {
  title: string
  description: string
  badge: string
  icon: string
}

const features: Feature[] = [
  {
    title: 'Code de la Route malgache',
    description:
      'Posez vos questions sur les règles de circulation, le permis de conduire, les véhicules ou les sanctions, avec citation des articles de la Loi n° 2017-002.',
    badge: 'Loi n° 2017-002',
    icon: 'lucide:scale',
  },
  {
    title: 'Distances de freinage et d’arrêt',
    description:
      'Estimez la distance de réaction, de freinage et d’arrêt total selon la vitesse et l’état de la route (sec, mouillé, gravier ou boue), ou la vitesse maximale adaptée.',
    badge: 'Calculs de sécurité',
    icon: 'lucide:gauge',
  },
  {
    title: 'Météo des villes de Madagascar',
    description:
      'Consultez la météo actuelle et les prévisions jusqu’à 7 jours pour anticiper la pluie, la visibilité et l’adhérence avant de prendre la route.',
    badge: 'Open-Meteo · MG',
    icon: 'lucide:cloud-rain',
  },
]

const exampleQuestions: string[] = [
  'Quelle est la vitesse maximale autorisée en agglomération selon la loi ?',
  'Quelle distance d’arrêt faut-il à 80 km/h sur chaussée mouillée ?',
  'Quel temps fait-il à Antananarivo aujourd’hui et dois-je adapter ma vitesse ?',
  'Quelles sont les sanctions en cas de défaut de permis de conduire ?',
]
</script>

<template>
  <div class="flex min-h-dvh flex-col bg-slate-50 text-slate-900">
    <!-- En-tête de navigation -->
    <header class="sticky top-0 z-20 border-b border-slate-200/80 bg-white/95 backdrop-blur-md">
      <div class="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 py-3 sm:px-6">
        <RouterLink
          to="/"
          aria-current="page"
          class="inline-flex min-h-10 items-center gap-2.5 rounded-lg px-1 py-1 text-slate-900 no-underline transition-colors hover:text-blue-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700"
        >
          <LalanaLogo />
          <span class="flex flex-col leading-tight">
            <span class="text-base font-bold tracking-tight">Lalana</span>
            <span class="text-xs font-medium text-slate-600">Code de la Route</span>
          </span>
        </RouterLink>

        <nav aria-label="Navigation principale" class="flex flex-wrap items-center gap-2 sm:gap-5">
          <a
            href="#fonctionnalites"
            class="hidden rounded-lg px-2 py-1.5 text-sm font-medium text-slate-600 transition-colors hover:text-slate-900 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700 sm:inline-block"
          >
            Fonctionnalités
          </a>
          <a
            href="#exemples"
            class="hidden rounded-lg px-2 py-1.5 text-sm font-medium text-slate-600 transition-colors hover:text-slate-900 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700 sm:inline-block"
          >
            Exemples
          </a>
          <UButton
            to="/chat"
            color="primary"
            size="md"
            icon="lucide:message-square"
            class="min-h-10 font-semibold"
          >
            Ouvrir l’assistant
          </UButton>
        </nav>
      </div>
    </header>

    <!-- Contenu principal -->
    <main class="flex-1">
      <!-- Section d'accroche -->
      <section class="border-b border-slate-200/70 bg-white">
        <div class="mx-auto grid max-w-6xl items-center gap-10 px-4 py-14 sm:px-6 lg:grid-cols-12 lg:py-20">
          <div class="min-w-0 space-y-6 lg:col-span-7">
            <h1 class="home-hero-title font-bold tracking-tight text-slate-900">
              Votre assistant pour comprendre le Code de la Route à Madagascar
            </h1>

            <p class="max-w-2xl text-base leading-relaxed text-slate-600 sm:text-lg">
              Lalana vous aide à réviser le permis de conduire, vérifier la réglementation
              routière malgache avec ses articles officiels, et anticiper les distances
              d’arrêt selon la météo locale.
            </p>

            <div class="flex flex-wrap items-center gap-3 pt-1">
              <UButton
                to="/chat"
                color="primary"
                size="xl"
                trailing-icon="lucide:arrow-right"
                class="min-h-12 px-5 font-semibold"
              >
                Démarrer une discussion
              </UButton>

              <a
                href="#fonctionnalites"
                class="inline-flex min-h-12 items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 transition-colors hover:bg-slate-50 hover:text-slate-900 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700"
              >
                Découvrir l’application
              </a>
            </div>
          </div>
        </div>
      </section>

      <!-- Section Fonctionnalités -->
      <section id="fonctionnalites" class="mx-auto max-w-6xl px-4 py-14 sm:px-6 lg:py-16">
        <div class="max-w-2xl space-y-2">
          <h2 class="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
            Un assistant complet pour la route
          </h2>
          <p class="text-sm leading-relaxed text-slate-600 sm:text-base">
            Lalana combine les textes officiels du Code de la Route malgache avec des outils
            pratiques de sécurité routière.
          </p>
        </div>

        <div class="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          <article
            v-for="feature in features"
            :key="feature.title"
            class="flex flex-col justify-between gap-4 rounded-2xl border border-slate-200/80 bg-white p-6 shadow-2xs"
          >
            <div class="space-y-3">
              <div class="flex items-center justify-between gap-3">
                <span
                  class="inline-flex size-10 items-center justify-center rounded-xl bg-blue-50 text-blue-700"
                >
                  <UIcon :name="feature.icon" class="size-5" aria-hidden="true" />
                </span>
                <span class="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium text-slate-700">
                  {{ feature.badge }}
                </span>
              </div>

              <h3 class="text-lg font-semibold text-slate-900">
                {{ feature.title }}
              </h3>

              <p class="text-sm leading-relaxed text-slate-600">
                {{ feature.description }}
              </p>
            </div>
          </article>
        </div>
      </section>

      <!-- Section Exemples -->
      <section id="exemples" class="border-t border-slate-200/70 bg-white">
        <div class="mx-auto max-w-6xl px-4 py-14 sm:px-6 lg:py-16">
          <div class="flex flex-col gap-8 lg:flex-row lg:items-center lg:justify-between">
            <div class="max-w-xl space-y-3">
              <h2 class="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
                Exemples de questions à poser
              </h2>
              <p class="text-sm leading-relaxed text-slate-600 sm:text-base">
                Ouvrez le chat pour interroger Lalana sur un article de loi, une situation de
                conduite ou la météo d’une ville à Madagascar.
              </p>
            </div>

            <ul class="grid flex-1 gap-3 sm:grid-cols-2 lg:max-w-2xl">
              <li v-for="question in exampleQuestions" :key="question">
                <RouterLink
                  :to="{ name: 'chat-new' }"
                  class="flex h-full items-start gap-2.5 rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm font-medium text-slate-800 no-underline transition-colors hover:border-blue-300 hover:bg-blue-50/60 hover:text-blue-900 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700"
                >
                  <UIcon
                    name="lucide:message-circle-question"
                    class="mt-0.5 size-4 shrink-0 text-blue-700"
                    aria-hidden="true"
                  />
                  <span>{{ question }}</span>
                </RouterLink>
              </li>
            </ul>
          </div>
        </div>
      </section>
    </main>

    <!-- Pied de page -->
    <footer class="border-t border-slate-200/80 bg-slate-50">
      <div class="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 py-6 sm:px-6">
        <div class="flex items-center gap-2">
          <LalanaLogo class="size-5" />
          <div>
            <span class="font-semibold text-black">Lalana</span>
            <p class="text-xs">Votre assistant de droit routier</p>
          </div>
        </div>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.home-hero-title {
  font-size: clamp(1.875rem, 1.25rem + 2.2vw, 3rem);
  line-height: 1.15;
}
</style>
