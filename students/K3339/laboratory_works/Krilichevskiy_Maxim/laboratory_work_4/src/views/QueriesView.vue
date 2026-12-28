<template>
  <v-card class="pa-3">
    <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>

    <v-tabs v-model="tab" color="primary" class="mb-4">
      <v-tab value="q1">1. Авто по автобазам</v-tab>
      <v-tab value="q2">2. Заправки в те же дни</v-tab>
      <v-tab value="q3">3. По путевым</v-tab>
      <v-tab value="q4">4. По видам ГСМ</v-tab>
      <v-tab value="q5">5. История водителя</v-tab>
    </v-tabs>

    <div v-if="tab === 'q1'">
      <v-btn color="primary" class="mb-3" @click="runQ1">Обновить</v-btn>
      <v-table>
        <thead><tr><th>Код</th><th>Автобаза</th><th>Автомобилей</th></tr></thead>
        <tbody>
          <tr v-for="r in q1" :key="r.code"><td>{{ r.code }}</td><td>{{ r.name }}</td><td>{{ r.car_count }}</td></tr>
        </tbody>
      </v-table>
    </div>

    <div v-if="tab === 'q2'">
      <div class="d-flex ga-2 align-center mb-3">
        <v-select v-model="driverId" :items="drivers" item-title="last_name" item-value="driver_id" label="Водитель" />
        <v-btn color="primary" :disabled="!driverId" @click="runQ2">Выполнить</v-btn>
      </div>
      <v-table>
        <thead><tr><th>ID</th><th>Фамилия</th><th>Имя</th><th>Отчество</th></tr></thead>
        <tbody>
          <tr v-for="d in q2" :key="d.driver_id"><td>{{ d.driver_id }}</td><td>{{ d.last_name }}</td><td>{{ d.first_name }}</td><td>{{ d.patronymic }}</td></tr>
        </tbody>
      </v-table>
    </div>

    <div v-if="tab === 'q3'">
      <div class="d-flex ga-2 align-center mb-3">
        <v-text-field v-model="startDate" label="С" type="date" />
        <v-text-field v-model="endDate" label="По" type="date" />
        <v-btn color="primary" @click="runQ3">Выполнить</v-btn>
      </div>
      <v-table>
        <thead><tr><th>Путевой лист</th><th>Литры</th><th>Кг</th></tr></thead>
        <tbody>
          <tr v-for="r in q3" :key="r.waybill_number"><td>{{ r.waybill_number }}</td><td>{{ r.total_liters }}</td><td>{{ r.total_kilograms }}</td></tr>
        </tbody>
      </v-table>
    </div>

    <div v-if="tab === 'q4'">
      <div class="d-flex ga-2 align-center mb-3">
        <v-text-field v-model="startDate" label="С" type="date" />
        <v-text-field v-model="endDate" label="По" type="date" />
        <v-btn color="primary" @click="runQ4">Выполнить</v-btn>
      </div>
      <v-table>
        <thead><tr><th>Вид ГСМ</th><th>Литры</th><th>Кг</th></tr></thead>
        <tbody>
          <tr v-for="r in q4" :key="r.fuel_type"><td>{{ r.fuel_type }}</td><td>{{ r.total_liters }}</td><td>{{ r.total_kilograms }}</td></tr>
        </tbody>
      </v-table>
    </div>

    <div v-if="tab === 'q5'">
      <div class="d-flex ga-2 align-center mb-3">
        <v-select v-model="driverId" :items="drivers" item-title="last_name" item-value="driver_id" label="Водитель" />
        <v-btn color="primary" :disabled="!driverId" @click="runQ5">Выполнить</v-btn>
      </div>
      <div v-if="q5">
        <p class="mb-2"><strong>Итого:</strong> {{ q5.totals.total_liters }} л / {{ q5.totals.total_kilograms }} кг</p>
        <v-table>
          <thead><tr><th>Дата</th><th>Путевой</th><th>ГСМ</th><th>Литры</th><th>Кг</th></tr></thead>
          <tbody>
            <tr v-for="(i, idx) in q5.issues" :key="idx">
              <td>{{ i.date }}</td><td>{{ i.waybill_number }}</td><td>{{ i.fuel_type }}</td><td>{{ i.liters }}</td><td>{{ i.kilograms }}</td>
            </tr>
          </tbody>
        </v-table>
      </div>
    </div>
  </v-card>
</template>

<script>
import { api, errorText } from '@/api'

export default {
  name: 'QueriesView',
  data() {
    const today = new Date().toISOString().slice(0, 10)
    return {
      tab: 'q1',
      error: '',
      drivers: [],
      driverId: null,
      startDate: today.slice(0, 4) + '-01-01',
      endDate: today,
      q1: [],
      q2: [],
      q3: [],
      q4: [],
      q5: null,
    }
  },
  async mounted() {
    try {
      this.drivers = (await api.get('/drivers/')).data
      await this.runQ1()
    } catch (err) {
      this.error = errorText(err)
    }
  },
  methods: {
    async runQ1() {
      this.error = ''
      try { this.q1 = (await api.get('/autobases/')).data } catch (err) { this.error = errorText(err) }
    },
    async runQ2() {
      this.error = ''
      try { this.q2 = (await api.get('/drivers/' + this.driverId + '/same-day-refuelings/')).data } catch (err) { this.error = errorText(err) }
    },
    async runQ3() {
      this.error = ''
      const params = { start_date: this.startDate, end_date: this.endDate }
      try { this.q3 = (await api.get('/fuel/by-waybill/', { params: params })).data } catch (err) { this.error = errorText(err) }
    },
    async runQ4() {
      this.error = ''
      const params = { start_date: this.startDate, end_date: this.endDate }
      try { this.q4 = (await api.get('/fuel/by-type/', { params: params })).data } catch (err) { this.error = errorText(err) }
    },
    async runQ5() {
      this.error = ''
      try { this.q5 = (await api.get('/drivers/' + this.driverId + '/refuelings/')).data } catch (err) { this.error = errorText(err) }
    },
  },
}
</script>
