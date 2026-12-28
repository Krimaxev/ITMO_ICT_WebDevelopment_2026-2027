<template>
  <v-card class="pa-4">
    <v-card-title>Сводный отчёт по выдаче ГСМ</v-card-title>
    <v-alert v-if="error" type="error" class="mb-3 no-print">{{ error }}</v-alert>

    <div class="d-flex flex-wrap ga-2 align-center mb-4 no-print">
      <v-text-field v-model="startDate" label="Дата начала" type="date" />
      <v-text-field v-model="endDate" label="Дата окончания" type="date" />
      <v-btn color="primary" @click="loadReport">Сформировать</v-btn>
      <v-btn v-if="report" color="secondary" variant="outlined" @click="printReport">Печать / PDF</v-btn>
    </div>

    <div v-if="report">
      <p class="mb-4">
        <strong>Итого по предприятию ({{ startDate }} — {{ endDate }}):</strong>
        {{ num(report.enterprise_totals.total_liters) }} л ·
        {{ num(report.enterprise_totals.total_kilograms) }} кг ·
        {{ num(report.enterprise_totals.total_cost) }} ₽
      </p>

      <h3 class="mb-2">Ведомости по автобазам</h3>
      <v-table density="compact" class="mb-4">
        <thead>
          <tr><th>Автобаза</th><th>Ведомость</th><th>Дата</th><th>Автомобилей</th></tr>
        </thead>
        <tbody>
          <tr v-for="s in report.sheets" :key="s.number">
            <td>{{ s.autobase_code }}</td>
            <td>{{ s.number }}</td>
            <td>{{ s.date }}</td>
            <td>{{ s.car_count }}</td>
          </tr>
        </tbody>
      </v-table>

      <h3 class="mb-2">Количество и стоимость ГСМ по ведомостям</h3>
      <v-table density="compact" class="mb-4">
        <thead>
          <tr><th>Автобаза</th><th>Ведомость</th><th>Вид ГСМ</th><th>Литры</th><th>Кг</th><th>Стоимость</th></tr>
        </thead>
        <tbody>
          <tr v-for="(r, idx) in report.fuel_by_sheet" :key="idx">
            <td>{{ r.autobase_code }}</td>
            <td>{{ r.sheet_number }}</td>
            <td>{{ r.fuel_type }}</td>
            <td>{{ num(r.total_liters) }}</td>
            <td>{{ num(r.total_kilograms) }}</td>
            <td class="text-no-wrap">{{ num(r.total_cost) }} ₽</td>
          </tr>
        </tbody>
      </v-table>

      <h3 class="mb-2">Отпуск по видам ГСМ и автобазам</h3>
      <v-table density="compact" class="mb-4">
        <thead>
          <tr><th>Автобаза</th><th>Вид ГСМ</th><th>Литры</th><th>Кг</th><th>Стоимость</th></tr>
        </thead>
        <tbody>
          <tr v-for="(r, idx) in report.fuel_by_autobase" :key="idx">
            <td>{{ r.autobase_code }}</td>
            <td>{{ r.fuel_type }}</td>
            <td>{{ num(r.total_liters) }}</td>
            <td>{{ num(r.total_kilograms) }}</td>
            <td>{{ num(r.total_cost) }} ₽</td>
          </tr>
        </tbody>
      </v-table>

      <h3 class="mb-2">Итоги по автобазам</h3>
      <v-table density="compact">
        <thead>
          <tr><th>Автобаза</th><th>Литры</th><th>Кг</th><th>Стоимость</th></tr>
        </thead>
        <tbody>
          <tr v-for="t in report.autobase_totals" :key="t.autobase_code">
            <td>{{ t.autobase_code }}</td>
            <td>{{ num(t.total_liters) }}</td>
            <td>{{ num(t.total_kilograms) }}</td>
            <td>{{ num(t.total_cost) }} ₽</td>
          </tr>
        </tbody>
      </v-table>
    </div>
  </v-card>
</template>

<script>
import { api, errorText } from '@/api'

export default {
  name: 'ReportView',
  data() {
    const today = new Date().toISOString().slice(0, 10)
    return {
      startDate: today.slice(0, 4) + '-01-01',
      endDate: today,
      report: null,
      error: '',
    }
  },
  mounted() {
    this.loadReport()
  },
  methods: {
    num(val) {
      return Number(val || 0).toFixed(2)
    },
    async loadReport() {
      this.error = ''
      try {
        const params = { start_date: this.startDate, end_date: this.endDate }
        this.report = (await api.get('/reports/fuel-distribution/', { params: params })).data
      } catch (err) {
        this.error = errorText(err)
      }
    },
    printReport() {
      window.print()
    },
  },
}
</script>
