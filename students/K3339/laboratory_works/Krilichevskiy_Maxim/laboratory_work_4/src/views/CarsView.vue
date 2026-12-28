<template>
  <v-card class="pa-3">
    <v-card-title>Автомобили</v-card-title>
    <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>

    <v-form class="d-flex flex-wrap ga-2 mb-3" @submit.prevent="saveCar">
      <v-select v-model="form.autobase" :items="autobases" item-title="name" item-value="autobase_id" label="Автобаза" required />
      <v-text-field v-model="form.reg_number" label="Гос. номер" required />
      <v-text-field v-model="form.brand" label="Марка" required />
      <v-btn type="submit" color="primary">{{ form.car_id ? 'Сохранить' : 'Добавить' }}</v-btn>
      <v-btn v-if="form.car_id" variant="text" @click="resetForm">Отмена</v-btn>
    </v-form>

    <v-table>
      <thead>
        <tr><th>Гос. номер</th><th>Марка</th><th>Автобаза</th><th>Действия</th></tr>
      </thead>
      <tbody>
        <tr v-for="car in cars" :key="car.car_id">
          <td>{{ car.reg_number }}</td>
          <td>{{ car.brand }}</td>
          <td>{{ car.autobase_name }}</td>
          <td class="text-no-wrap">
            <v-btn size="small" variant="text" @click="editCar(car)">Изм.</v-btn>
            <v-btn size="small" variant="text" color="error" @click="deleteCar(car.car_id)">Удал.</v-btn>
          </td>
        </tr>
      </tbody>
    </v-table>
  </v-card>
</template>

<script>
import { api, errorText } from '@/api'

export default {
  name: 'CarsView',
  data() {
    return {
      cars: [],
      autobases: [],
      error: '',
      form: { car_id: null, autobase: null, reg_number: '', brand: '' },
    }
  },
  mounted() {
    this.loadData()
  },
  methods: {
    async loadData() {
      this.error = ''
      try {
        this.autobases = (await api.get('/autobases/')).data
        this.cars = (await api.get('/cars/')).data
      } catch (err) {
        this.error = errorText(err)
      }
    },
    editCar(car) {
      this.form = { car_id: car.car_id, autobase: car.autobase, reg_number: car.reg_number, brand: car.brand }
    },
    resetForm() {
      this.form = { car_id: null, autobase: null, reg_number: '', brand: '' }
    },
    async saveCar() {
      this.error = ''
      try {
        const data = { autobase: this.form.autobase, reg_number: this.form.reg_number, brand: this.form.brand }
        if (this.form.car_id) {
          await api.patch('/cars/' + this.form.car_id + '/', data)
        } else {
          await api.post('/cars/', data)
        }
        this.resetForm()
        await this.loadData()
      } catch (err) {
        this.error = errorText(err)
      }
    },
    async deleteCar(id) {
      this.error = ''
      try {
        await api.delete('/cars/' + id + '/')
        await this.loadData()
      } catch (err) {
        this.error = errorText(err)
      }
    },
  },
}
</script>
