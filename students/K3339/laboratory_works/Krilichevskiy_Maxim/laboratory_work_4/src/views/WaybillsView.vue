<template>
  <div>
    <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>

    <v-row>
      <v-col cols="12" :lg="selected ? 7 : 12">
        <v-card class="pa-3">
          <v-card-title>Путевые листы</v-card-title>

          <v-form class="mb-4" @submit.prevent="saveWaybill">
            <v-row dense>
              <v-col cols="12" sm="4"><v-text-field v-model="form.number" label="Номер" required /></v-col>
              <v-col cols="12" sm="4"><v-text-field v-model="form.issue_date" label="Дата" type="date" required /></v-col>
              <v-col cols="12" sm="4"><v-select v-model="form.car" :items="cars" item-title="reg_number" item-value="car_id" label="Автомобиль" required /></v-col>
              <v-col cols="12" sm="4"><v-select v-model="form.driver" :items="drivers" item-title="last_name" item-value="driver_id" label="Водитель" required /></v-col>
              <v-col cols="12" sm="4"><v-select v-model="form.shipper" :items="counterparties" item-title="name" item-value="counterparty_id" label="Отправитель" required /></v-col>
              <v-col cols="12" sm="4"><v-select v-model="form.consignee" :items="counterparties" item-title="name" item-value="counterparty_id" label="Получатель" required /></v-col>
              <v-col cols="12" sm="6"><v-text-field v-model="form.loading_point" label="Пункт погрузки" required /></v-col>
              <v-col cols="12" sm="6"><v-text-field v-model="form.unloading_point" label="Пункт разгрузки" required /></v-col>
              <v-col cols="6" sm="3"><v-text-field v-model="form.total_mileage" label="Общий пробег" type="number" step="0.01" required /></v-col>
              <v-col cols="6" sm="3"><v-text-field v-model="form.loaded_mileage" label="С грузом" type="number" step="0.01" required /></v-col>
              <v-col cols="6" sm="3"><v-text-field v-model="form.duty_days" label="Дней" type="number" /></v-col>
              <v-col cols="6" sm="3"><v-text-field v-model="form.duty_hours" label="Часов" type="number" step="0.5" /></v-col>
            </v-row>
            <v-btn type="submit" color="primary" class="mr-2">{{ form.waybill_id ? 'Сохранить' : 'Оформить' }}</v-btn>
            <v-btn v-if="form.waybill_id" variant="text" @click="resetForm">Отмена</v-btn>
          </v-form>

          <v-table>
            <thead>
              <tr><th>Номер</th><th>Дата</th><th>Авто</th><th>Водитель</th><th>ГСМ</th><th>Действия</th></tr>
            </thead>
            <tbody>
              <tr v-for="w in waybills" :key="w.waybill_id">
                <td>{{ w.number }}</td>
                <td>{{ w.issue_date }}</td>
                <td>{{ w.car_display }}</td>
                <td>{{ w.driver.last_name }} {{ w.driver.first_name }}</td>
                <td>{{ w.fuel_issues.length }}</td>
                <td class="text-no-wrap">
                  <v-btn size="small" variant="text" color="primary" @click="selected = w">ГСМ</v-btn>
                  <v-btn size="small" variant="text" @click="editWaybill(w)">Изм.</v-btn>
                  <v-btn size="small" variant="text" color="error" @click="deleteWaybill(w.waybill_id)">Удал.</v-btn>
                </td>
              </tr>
            </tbody>
          </v-table>
        </v-card>
      </v-col>

      <v-col v-if="selected" cols="12" lg="5">
        <WaybillCard :waybill="selected" @close="selected = null" />
      </v-col>
    </v-row>
  </div>
</template>

<script>
import WaybillCard from '@/components/WaybillCard.vue'
import { api, errorText } from '@/api'

export default {
  name: 'WaybillsView',
  components: { WaybillCard },
  data() {
    return {
      waybills: [],
      cars: [],
      drivers: [],
      counterparties: [],
      selected: null,
      error: '',
      form: this.emptyForm(),
    }
  },
  mounted() {
    this.loadData()
  },
  methods: {
    emptyForm() {
      return {
        waybill_id: null,
        number: '',
        issue_date: new Date().toISOString().slice(0, 10),
        car: null,
        driver: null,
        shipper: null,
        consignee: null,
        loading_point: '',
        unloading_point: '',
        total_mileage: '',
        loaded_mileage: '',
        duty_days: '',
        duty_hours: '',
      }
    },
    async loadData() {
      this.error = ''
      try {
        this.cars = (await api.get('/cars/')).data
        this.drivers = (await api.get('/drivers/')).data
        this.counterparties = (await api.get('/counterparties/')).data
        this.waybills = (await api.get('/waybills/with-fuel/')).data
      } catch (err) {
        this.error = errorText(err)
      }
    },
    editWaybill(w) {
      this.form = {
        waybill_id: w.waybill_id,
        number: w.number,
        issue_date: w.issue_date,
        car: w.car,
        driver: w.driver.driver_id,
        shipper: w.shipper,
        consignee: w.consignee,
        loading_point: w.loading_point,
        unloading_point: w.unloading_point,
        total_mileage: w.total_mileage,
        loaded_mileage: w.loaded_mileage,
        duty_days: w.duty_days === null ? '' : w.duty_days,
        duty_hours: w.duty_hours === null ? '' : w.duty_hours,
      }
    },
    resetForm() {
      this.form = this.emptyForm()
    },
    async saveWaybill() {
      this.error = ''
      try {
        const data = {
          number: this.form.number,
          issue_date: this.form.issue_date,
          car: this.form.car,
          driver: this.form.driver,
          shipper: this.form.shipper,
          consignee: this.form.consignee,
          loading_point: this.form.loading_point,
          unloading_point: this.form.unloading_point,
          total_mileage: this.form.total_mileage,
          loaded_mileage: this.form.loaded_mileage,
          duty_days: this.form.duty_days === '' ? null : Number(this.form.duty_days),
          duty_hours: this.form.duty_hours === '' ? null : this.form.duty_hours,
        }
        if (this.form.waybill_id) await api.patch('/waybills/' + this.form.waybill_id + '/', data)
        else await api.post('/waybills/', data)
        this.resetForm()
        await this.loadData()
      } catch (err) {
        this.error = errorText(err)
      }
    },
    async deleteWaybill(id) {
      this.error = ''
      try {
        await api.delete('/waybills/' + id + '/')
        if (this.selected && this.selected.waybill_id === id) this.selected = null
        await this.loadData()
      } catch (err) {
        this.error = errorText(err)
      }
    },
  },
}
</script>
