<template>
  <v-card class="pa-3">
    <v-card-title class="d-flex justify-space-between align-center">
      <span>Путевой лист № {{ waybill.number }}</span>
      <v-btn icon="mdi-close" size="small" variant="text" @click="$emit('close')" />
    </v-card-title>
    <v-card-subtitle>Дата: {{ waybill.issue_date }}</v-card-subtitle>

    <v-card-text>
      <div><strong>Автомобиль:</strong> {{ waybill.car_display }}</div>
      <div><strong>Водитель:</strong> {{ waybill.driver.last_name }} {{ waybill.driver.first_name }}</div>
      <div><strong>Контрагенты:</strong> {{ waybill.shipper_name }} → {{ waybill.consignee_name }}</div>
      <div><strong>Маршрут:</strong> {{ waybill.loading_point }} → {{ waybill.unloading_point }}</div>
      <div><strong>Пробег:</strong> {{ waybill.loaded_mileage }} / {{ waybill.total_mileage }} км</div>

      <h4 class="mt-4 mb-2">Выданные ГСМ</h4>
      <v-table v-if="waybill.fuel_issues.length" density="compact">
        <thead>
          <tr><th>Ведомость</th><th>ГСМ</th><th>Литры</th><th>Кг</th><th>Цена</th></tr>
        </thead>
        <tbody>
          <tr v-for="i in waybill.fuel_issues" :key="i.issue_id">
            <td>{{ i.sheet_number }}</td>
            <td>{{ i.fuel_type_name }}</td>
            <td>{{ i.liters }}</td>
            <td>{{ i.kilograms }}</td>
            <td>{{ i.price_per_liter }} ₽</td>
          </tr>
        </tbody>
      </v-table>
      <p v-else class="text-medium-emphasis">Выдач ГСМ по этому рейсу нет.</p>
    </v-card-text>
  </v-card>
</template>

<script>
export default {
  name: 'WaybillCard',
  props: {
    waybill: { type: Object, required: true },
  },
  emits: ['close'],
}
</script>
