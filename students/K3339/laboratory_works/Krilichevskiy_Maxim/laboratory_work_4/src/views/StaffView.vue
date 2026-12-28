<template>
  <v-card class="pa-3">
    <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>

    <v-tabs v-model="tab" color="primary" class="mb-3">
      <v-tab value="drivers">Водители</v-tab>
      <v-tab value="employees">Сотрудники гаражей</v-tab>
    </v-tabs>

    <div v-if="tab === 'drivers'">
      <v-form class="d-flex flex-wrap ga-2 mb-3" @submit.prevent="saveDriver">
        <v-select v-model="driverForm.autobase" :items="autobases" item-title="name" item-value="autobase_id" label="Автобаза" required />
        <v-text-field v-model="driverForm.last_name" label="Фамилия" required />
        <v-text-field v-model="driverForm.first_name" label="Имя" required />
        <v-text-field v-model="driverForm.patronymic" label="Отчество" />
        <v-btn type="submit" color="primary">{{ driverForm.driver_id ? 'Сохранить' : 'Добавить' }}</v-btn>
        <v-btn v-if="driverForm.driver_id" variant="text" @click="resetDriver">Отмена</v-btn>
      </v-form>

      <v-table>
        <thead>
          <tr><th>ФИО</th><th>Автобаза</th><th>Действия</th></tr>
        </thead>
        <tbody>
          <tr v-for="d in drivers" :key="d.driver_id">
            <td>{{ d.last_name }} {{ d.first_name }} {{ d.patronymic }}</td>
            <td>{{ d.autobase_name }}</td>
            <td class="text-no-wrap">
              <v-btn size="small" variant="text" @click="editDriver(d)">Изм.</v-btn>
              <v-btn size="small" variant="text" color="error" @click="deleteDriver(d.driver_id)">Удал.</v-btn>
            </td>
          </tr>
        </tbody>
      </v-table>
    </div>

    <div v-else>
      <v-form class="d-flex flex-wrap ga-2 mb-3" @submit.prevent="saveEmployee">
        <v-select v-model="empForm.garage" :items="garages" item-title="name" item-value="garage_id" label="Гараж" required />
        <v-text-field v-model="empForm.last_name" label="Фамилия" required />
        <v-text-field v-model="empForm.first_name" label="Имя" required />
        <v-text-field v-model="empForm.position" label="Должность (напр. заправщик)" required />
        <v-btn type="submit" color="primary">{{ empForm.employee_id ? 'Сохранить' : 'Добавить' }}</v-btn>
        <v-btn v-if="empForm.employee_id" variant="text" @click="resetEmp">Отмена</v-btn>
      </v-form>

      <v-table>
        <thead>
          <tr><th>ФИО</th><th>Должность</th><th>Гараж</th><th>Действия</th></tr>
        </thead>
        <tbody>
          <tr v-for="e in employees" :key="e.employee_id">
            <td>{{ e.last_name }} {{ e.first_name }} {{ e.patronymic }}</td>
            <td>{{ e.position }}</td>
            <td>{{ e.garage_name }}</td>
            <td class="text-no-wrap">
              <v-btn size="small" variant="text" @click="editEmp(e)">Изм.</v-btn>
              <v-btn size="small" variant="text" color="error" @click="deleteEmp(e.employee_id)">Удал.</v-btn>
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
  name: 'StaffView',
  data() {
    return {
      tab: 'drivers',
      autobases: [],
      garages: [],
      drivers: [],
      employees: [],
      error: '',
      driverForm: { driver_id: null, autobase: null, last_name: '', first_name: '', patronymic: '' },
      empForm: { employee_id: null, garage: null, last_name: '', first_name: '', patronymic: '', position: 'заправщик' },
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
        this.garages = (await api.get('/garages/')).data
        this.drivers = (await api.get('/drivers/')).data
        this.employees = (await api.get('/employees/')).data
      } catch (err) {
        this.error = errorText(err)
      }
    },
    editDriver(d) {
      this.driverForm = { driver_id: d.driver_id, autobase: d.autobase, last_name: d.last_name, first_name: d.first_name, patronymic: d.patronymic }
    },
    resetDriver() {
      this.driverForm = { driver_id: null, autobase: null, last_name: '', first_name: '', patronymic: '' }
    },
    async saveDriver() {
      this.error = ''
      try {
        const data = { autobase: this.driverForm.autobase, last_name: this.driverForm.last_name, first_name: this.driverForm.first_name, patronymic: this.driverForm.patronymic }
        if (this.driverForm.driver_id) await api.patch('/drivers/' + this.driverForm.driver_id + '/', data)
        else await api.post('/drivers/', data)
        this.resetDriver()
        await this.loadData()
      } catch (err) {
        this.error = errorText(err)
      }
    },
    async deleteDriver(id) {
      this.error = ''
      try {
        await api.delete('/drivers/' + id + '/')
        await this.loadData()
      } catch (err) {
        this.error = errorText(err)
      }
    },
    editEmp(e) {
      this.empForm = { employee_id: e.employee_id, garage: e.garage, last_name: e.last_name, first_name: e.first_name, patronymic: e.patronymic, position: e.position }
    },
    resetEmp() {
      this.empForm = { employee_id: null, garage: null, last_name: '', first_name: '', patronymic: '', position: 'заправщик' }
    },
    async saveEmployee() {
      this.error = ''
      try {
        const data = { garage: this.empForm.garage, last_name: this.empForm.last_name, first_name: this.empForm.first_name, patronymic: this.empForm.patronymic, position: this.empForm.position }
        if (this.empForm.employee_id) await api.patch('/employees/' + this.empForm.employee_id + '/', data)
        else await api.post('/employees/', data)
        this.resetEmp()
        await this.loadData()
      } catch (err) {
        this.error = errorText(err)
      }
    },
    async deleteEmp(id) {
      this.error = ''
      try {
        await api.delete('/employees/' + id + '/')
        await this.loadData()
      } catch (err) {
        this.error = errorText(err)
      }
    },
  },
}
</script>
