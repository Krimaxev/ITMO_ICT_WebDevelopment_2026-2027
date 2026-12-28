<template>
  <v-card class="pa-3">
    <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>

    <v-tabs v-model="tab" color="primary" class="mb-3">
      <v-tab value="fuel">Виды ГСМ</v-tab>
      <v-tab value="cp">Контрагенты</v-tab>
    </v-tabs>

    <div v-if="tab === 'fuel'">
      <v-form class="d-flex flex-wrap ga-2 mb-3" @submit.prevent="saveFuel">
        <v-text-field v-model="fuelForm.name" label="Название (АИ-95)" required />
        <v-text-field v-model="fuelForm.category" label="Категория (бензин/дизель)" required />
        <v-text-field v-model="fuelForm.price_per_liter" label="Цена/л (₽)" type="number" step="0.01" required />
        <v-btn type="submit" color="primary">{{ fuelForm.fuel_type_id ? 'Сохранить' : 'Добавить' }}</v-btn>
        <v-btn v-if="fuelForm.fuel_type_id" variant="text" @click="resetFuel">Отмена</v-btn>
      </v-form>

      <v-table>
        <thead>
          <tr><th>Название</th><th>Категория</th><th>Цена/л</th><th>Действия</th></tr>
        </thead>
        <tbody>
          <tr v-for="f in fuelTypes" :key="f.fuel_type_id">
            <td>{{ f.name }}</td>
            <td>{{ f.category }}</td>
            <td>{{ f.price_per_liter }} ₽</td>
            <td class="text-no-wrap">
              <v-btn size="small" variant="text" @click="editFuel(f)">Изм.</v-btn>
              <v-btn size="small" variant="text" color="error" @click="deleteFuel(f.fuel_type_id)">Удал.</v-btn>
            </td>
          </tr>
        </tbody>
      </v-table>
    </div>

    <div v-else>
      <v-form class="d-flex flex-wrap ga-2 mb-3" @submit.prevent="saveCp">
        <v-text-field v-model="cpForm.name" label="Организация" required />
        <v-text-field v-model="cpForm.address" label="Адрес" required />
        <v-btn type="submit" color="primary">{{ cpForm.counterparty_id ? 'Сохранить' : 'Добавить' }}</v-btn>
        <v-btn v-if="cpForm.counterparty_id" variant="text" @click="resetCp">Отмена</v-btn>
      </v-form>

      <v-table>
        <thead>
          <tr><th>Организация</th><th>Адрес</th><th>Действия</th></tr>
        </thead>
        <tbody>
          <tr v-for="c in counterparties" :key="c.counterparty_id">
            <td>{{ c.name }}</td>
            <td>{{ c.address }}</td>
            <td class="text-no-wrap">
              <v-btn size="small" variant="text" @click="editCp(c)">Изм.</v-btn>
              <v-btn size="small" variant="text" color="error" @click="deleteCp(c.counterparty_id)">Удал.</v-btn>
            </td>
          </tr>
        </tbody>
      </v-table>
    </div>
  </v-card>
</template>

<script>
import { api, errorText } from '@/api'

export default {
  name: 'ReferencesView',
  data() {
    return {
      tab: 'fuel',
      fuelTypes: [],
      counterparties: [],
      error: '',
      fuelForm: { fuel_type_id: null, name: '', category: 'бензин', price_per_liter: '' },
      cpForm: { counterparty_id: null, name: '', address: '' },
    }
  },
  mounted() {
    this.loadData()
  },
  methods: {
    async loadData() {
      this.error = ''
      try {
        this.fuelTypes = (await api.get('/fuel-types/')).data
        this.counterparties = (await api.get('/counterparties/')).data
      } catch (err) {
        this.error = errorText(err)
      }
    },
    editFuel(f) {
      this.fuelForm = { fuel_type_id: f.fuel_type_id, name: f.name, category: f.category, price_per_liter: f.price_per_liter }
    },
    resetFuel() {
      this.fuelForm = { fuel_type_id: null, name: '', category: 'бензин', price_per_liter: '' }
    },
    async saveFuel() {
      this.error = ''
      try {
        const data = { name: this.fuelForm.name, category: this.fuelForm.category, price_per_liter: this.fuelForm.price_per_liter }
        if (this.fuelForm.fuel_type_id) await api.patch('/fuel-types/' + this.fuelForm.fuel_type_id + '/', data)
        else await api.post('/fuel-types/', data)
        this.resetFuel()
        await this.loadData()
      } catch (err) {
        this.error = errorText(err)
      }
    },
    async deleteFuel(id) {
      this.error = ''
      try {
        await api.delete('/fuel-types/' + id + '/')
        await this.loadData()
      } catch (err) {
        this.error = errorText(err)
      }
    },
    editCp(c) {
      this.cpForm = { counterparty_id: c.counterparty_id, name: c.name, address: c.address }
    },
    resetCp() {
      this.cpForm = { counterparty_id: null, name: '', address: '' }
    },
    async saveCp() {
      this.error = ''
      try {
        const data = { name: this.cpForm.name, address: this.cpForm.address }
        if (this.cpForm.counterparty_id) await api.patch('/counterparties/' + this.cpForm.counterparty_id + '/', data)
        else await api.post('/counterparties/', data)
        this.resetCp()
        await this.loadData()
      } catch (err) {
        this.error = errorText(err)
      }
    },
    async deleteCp(id) {
      this.error = ''
      try {
        await api.delete('/counterparties/' + id + '/')
        await this.loadData()
      } catch (err) {
        this.error = errorText(err)
      }
    },
  },
}
</script>
