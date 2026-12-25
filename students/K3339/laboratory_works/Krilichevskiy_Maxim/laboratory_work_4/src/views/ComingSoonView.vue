<template>
  <v-card elevation="2" class="pa-6 text-center">
    <v-icon size="48" color="primary" class="mb-2">mdi-tools</v-icon>
    <h2 class="text-h6 mb-2">{{ route.meta?.title || 'Раздел' }}</h2>
    <p class="text-body-2 text-medium-emphasis">
      Этот экран мы реализуем на следующем шаге.
    </p>
  </v-card>
</template>

<script setup>
import { useRoute } from 'vue-router'
const route = useRoute()
</script>
