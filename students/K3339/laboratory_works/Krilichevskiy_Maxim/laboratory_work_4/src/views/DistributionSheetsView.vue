<template>
  <div>
    <v-alert v-if="error" type="error" class="mb-3 no-print">{{ error }}</v-alert>

    <v-row>
      <v-col cols="12" :lg="selected ? 5 : 12" class="no-print">
        <v-card class="pa-3">
          <v-card-title>Раздаточные ведомости</v-card-title>

          <v-form class="mb-3" @submit.prevent="saveSheet">
            <v-text-field v-model="form.number" label="Номер ведомости" required />
            <v-text-field v-model="form.date" label="Дата" type="date" required />
            <v-select v-model="form.garage" :items="garages" item-title="name" item-value="garage_id" label="Гараж" required @update:model-value="form.fueler = null" />
            <v-select v-model="form.fueler" :items="fuelers" item-title="last_name" item-value="employee_id" label="Заправщик этого гаража" required />
            <v-btn type="submit" color="primary" class="mr-2">{{ form.sheet_id ? 'Сохранить' : 'Создать' }}</v-btn>
            <v-btn v-if="form.sheet_id" variant="text" @click="resetForm">Отмена</v-btn>
          </v-form>

          <v-table>
            <thead>
              <tr><th>Номер</th><th>Дата</th><th>Гараж</th><th>Позиций</th><th>Действия</th></tr>
            </thead>
            <tbody>
              <tr v-for="s in sheets" :key="s.sheet_id">
                <td>{{ s.number }}</td>
                <td>{{ s.date }}</td>
                <td>{{ s.garage_name }}</td>
                <td>{{ s.issues.length }}</td>
                <td class="text-no-wrap">
                  <v-btn size="small" variant="text" color="primary" @click="selected = s">Открыть</v-btn>
                  <v-btn size="small" variant="text" @click="editSheet(s)">Изм.</v-btn>
                  <v-btn size="small" variant="text" color="error" @click="deleteSheet(s.sheet_id)">Удал.</v-btn>
                </td>
              </tr>
            </tbody>
          </v-table>
        </v-card>
      </v-col>

      <v-col v-if="selected" cols="12" lg="7">
        <SheetCard
          :sheet="selected"
          :waybills="waybills"
          :fuel-types="fuelTypes"
          @close="selected = null"
          @changed="loadSheets"
        />
      </v-col>
    </v-row>
  </div>
</template>

<script>
import SheetCard from '@/components/SheetCard.vue'
import { api, errorText } from '@/api'

export default {
  name: 'DistributionSheetsView',
  components: { SheetCard },
  data() {
    return {
      sheets: [],
      garages: [],
      employees: [],
      waybills: [],
      fuelTypes: [],
      selected: null,
      error: '',
      form: { sheet_id: null, number: '', date: new Date().toISOString().slice(0, 10), garage: null, fueler: null },
    }
  },
  computed: {
    fuelers() {
      const garageId = this.form.garage
      return this.employees.filter(function (e) {
        return e.garage === garageId && e.position.toLowerCase() === 'заправщик'
      })
    },
  },
  async mounted() {
    try {
      this.garages = (await api.get('/garages/')).data
      this.employees = (await api.get('/employees/')).data
      this.waybills = (await api.get('/waybills/')).data
      this.fuelTypes = (await api.get('/fuel-types/')).data
      await this.loadSheets()
    } catch (err) {
      this.error = errorText(err)
    }
  },
  methods: {
    async loadSheets() {
      this.error = ''
      try {
        this.sheets = (await api.get('/distribution-sheets/')).data
        if (this.selected) {
          const id = this.selected.sheet_id
          this.selected = this.sheets.find(function (s) { return s.sheet_id === id }) || null
        }
      } catch (err) {
        this.error = errorText(err)
      }
    },
    editSheet(s) {
      this.form = { sheet_id: s.sheet_id, number: s.number, date: s.date, garage: s.garage, fueler: s.fueler }
    },
    resetForm() {
      this.form = { sheet_id: null, number: '', date: new Date().toISOString().slice(0, 10), garage: null, fueler: null }
    },
    async saveSheet() {
      this.error = ''
      try {
        const data = { number: this.form.number, date: this.form.date, garage: this.form.garage, fueler: this.form.fueler }
        if (this.form.sheet_id) {
          await api.patch('/distribution-sheets/' + this.form.sheet_id + '/', data)
        } else {
          const response = await api.post('/distribution-sheets/', data)
          this.selected = response.data
        }
        this.resetForm()
        await this.loadSheets()
      } catch (err) {
        this.error = errorText(err)
      }
    },
    async deleteSheet(id) {
      this.error = ''
      try {
        await api.delete('/distribution-sheets/' + id + '/')
        if (this.selected && this.selected.sheet_id === id) this.selected = null
        await this.loadSheets()
      } catch (err) {
        this.error = errorText(err)
      }
    },
  },
}
</script>
