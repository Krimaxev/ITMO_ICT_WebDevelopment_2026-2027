<template>
  <v-card class="pa-3">
    <v-card-title class="d-flex justify-space-between align-center flex-wrap ga-2">
      <span>Ведомость № {{ sheet.number }} от {{ sheet.date }}</span>
      <div class="no-print">
        <v-btn size="small" color="secondary" variant="outlined" class="mr-2" @click="printSheet">Печать</v-btn>
        <v-btn icon="mdi-close" size="small" variant="text" @click="$emit('close')" />
      </div>
    </v-card-title>
    <v-card-subtitle>
      {{ sheet.autobase_name }} · {{ sheet.garage_name }} · Заправщик: {{ sheet.fueler_name }}
    </v-card-subtitle>

    <v-card-text>
      <v-alert v-if="error" type="error" class="mb-3 no-print">{{ error }}</v-alert>

      <v-table density="compact" class="mb-4">
        <thead>
          <tr><th>Путевой</th><th>Авто</th><th>ГСМ</th><th>Литры</th><th>Кг</th><th>Цена</th><th>Сумма</th><th class="no-print" /></tr>
        </thead>
        <tbody>
          <tr v-for="i in sheet.issues" :key="i.issue_id">
            <td>{{ i.waybill_number }}</td>
            <td>{{ i.car_display }}</td>
            <td>{{ i.fuel_type_name }}</td>
            <td>{{ i.liters }}</td>
            <td>{{ i.kilograms }}</td>
            <td class="text-no-wrap">{{ i.price_per_liter }} ₽</td>
            <td class="text-no-wrap">{{ (i.liters * i.price_per_liter).toFixed(2) }} ₽</td>
            <td class="no-print">
              <v-btn size="x-small" variant="text" color="error" @click="deleteIssue(i.issue_id)">Удал.</v-btn>
            </td>
          </tr>
        </tbody>
        <tfoot v-if="sheet.issues.length">
          <tr class="font-weight-bold">
            <td colspan="3">Итого:</td>
            <td>{{ totalLiters }}</td>
            <td>{{ totalKg }}</td>
            <td />
            <td class="text-no-wrap">{{ totalCost }} ₽</td>
            <td class="no-print" />
          </tr>
        </tfoot>
      </v-table>

      <v-form class="no-print" @submit.prevent="addIssue">
        <v-row dense>
          <v-col cols="12" sm="6">
            <v-select v-model="form.waybill" :items="matchingWaybills" item-title="number" item-value="waybill_id" label="Путевой лист" required />
          </v-col>
          <v-col cols="12" sm="6">
            <v-select v-model="form.fuel_type" :items="fuelTypes" item-title="name" item-value="fuel_type_id" label="Вид ГСМ" required @update:model-value="fillPrice" />
          </v-col>
          <v-col cols="4"><v-text-field v-model="form.liters" label="Литры" type="number" step="0.01" required /></v-col>
          <v-col cols="4"><v-text-field v-model="form.kilograms" label="Кг" type="number" step="0.01" required /></v-col>
          <v-col cols="4"><v-text-field v-model="form.price_per_liter" label="Цена/л" type="number" step="0.01" required /></v-col>
        </v-row>
        <v-btn type="submit" color="primary" size="small">Добавить выдачу</v-btn>
      </v-form>

      <div class="mt-6">Подпись заправщика: __________________ ({{ sheet.fueler_name }})</div>
    </v-card-text>
  </v-card>
</template>

<script>
import { api, errorText } from '@/api'

export default {
  name: 'SheetCard',
  props: {
    sheet: { type: Object, required: true },
    waybills: { type: Array, required: true },
    fuelTypes: { type: Array, required: true },
  },
  emits: ['close', 'changed'],
  data() {
    return {
      error: '',
      form: { waybill: null, fuel_type: null, liters: '', kilograms: '', price_per_liter: '' },
    }
  },
  computed: {
    matchingWaybills() {
      const baseId = this.sheet.autobase_id
      return this.waybills.filter(function (w) {
        return w.car_autobase_id === baseId
      })
    },
    totalLiters() {
      let sum = 0
      for (const i of this.sheet.issues) sum += Number(i.liters)
      return sum.toFixed(2)
    },
    totalKg() {
      let sum = 0
      for (const i of this.sheet.issues) sum += Number(i.kilograms)
      return sum.toFixed(2)
    },
    totalCost() {
      let sum = 0
      for (const i of this.sheet.issues) sum += Number(i.liters) * Number(i.price_per_liter)
      return sum.toFixed(2)
    },
  },
  methods: {
    fillPrice(fuelId) {
      for (const f of this.fuelTypes) {
        if (f.fuel_type_id === fuelId) this.form.price_per_liter = f.price_per_liter
      }
    },
    async addIssue() {
      this.error = ''
      try {
        await api.post('/fuel-issues/', {
          sheet: this.sheet.sheet_id,
          waybill: this.form.waybill,
          fuel_type: this.form.fuel_type,
          liters: this.form.liters,
          kilograms: this.form.kilograms,
          price_per_liter: this.form.price_per_liter,
        })
        this.form = { waybill: null, fuel_type: null, liters: '', kilograms: '', price_per_liter: '' }
        this.$emit('changed')
      } catch (err) {
        this.error = errorText(err)
      }
    },
    async deleteIssue(id) {
      this.error = ''
      try {
        await api.delete('/fuel-issues/' + id + '/')
        this.$emit('changed')
      } catch (err) {
        this.error = errorText(err)
      }
    },
    printSheet() {
      window.print()
    },
  },
}
</script>
