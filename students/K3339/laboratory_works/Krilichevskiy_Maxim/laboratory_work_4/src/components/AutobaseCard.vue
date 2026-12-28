<template>
  <v-card class="pa-3">
    <v-card-title class="d-flex justify-space-between align-center">
      <span>{{ autobase.name }} ({{ autobase.code }})</span>
      <v-btn icon="mdi-close" size="small" variant="text" @click="$emit('close')" />
    </v-card-title>
    <v-card-subtitle>{{ autobase.address }}</v-card-subtitle>

    <v-card-text>
      <h4>Гаражи ({{ autobase.garages.length }})</h4>
      <v-list density="compact">
        <v-list-item v-for="g in autobase.garages" :key="g.garage_id" :title="g.name" :subtitle="g.address" />
      </v-list>

      <h4 class="mt-3">Автомобили ({{ autobase.cars.length }})</h4>
      <v-list density="compact">
        <v-list-item v-for="c in autobase.cars" :key="c.car_id" :title="c.brand" :subtitle="c.reg_number" />
      </v-list>

      <h4 class="mt-3">Водители ({{ autobase.drivers.length }})</h4>
      <v-list density="compact">
        <v-list-item
          v-for="d in autobase.drivers"
          :key="d.driver_id"
          :title="d.last_name + ' ' + d.first_name + ' ' + (d.patronymic || '')"
        />
      </v-list>
    </v-card-text>
  </v-card>
</template>

<script>
export default {
  name: 'AutobaseCard',
  props: {
    autobase: { type: Object, required: true },
  },
  emits: ['close'],
}
</script>
