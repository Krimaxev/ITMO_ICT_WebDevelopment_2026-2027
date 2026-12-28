<template>
  <div>
    <v-alert v-if="error" type="error" class="mb-3">{{ error }}</v-alert>

    <v-row>
      <v-col cols="12" :md="selectedBase ? 7 : 12">
        <v-card class="pa-3 mb-4">
          <v-card-title>Автобазы</v-card-title>
          <v-form class="d-flex flex-wrap ga-2 mb-3" @submit.prevent="saveBase">
            <v-text-field v-model="baseForm.code" label="Код" required />
            <v-text-field v-model="baseForm.name" label="Название" required />
            <v-text-field v-model="baseForm.address" label="Адрес" required />
            <v-btn type="submit" color="primary">{{ baseForm.autobase_id ? 'Сохранить' : 'Добавить' }}</v-btn>
            <v-btn v-if="baseForm.autobase_id" variant="text" @click="resetBaseForm">Отмена</v-btn>
          </v-form>

          <v-table>
            <thead>
              <tr><th>Код</th><th>Название</th><th>Адрес</th><th>Авто</th><th>Действия</th></tr>
            </thead>
            <tbody>
              <tr v-for="b in autobases" :key="b.autobase_id">
                <td>{{ b.code }}</td>
                <td>{{ b.name }}</td>
                <td>{{ b.address }}</td>
                <td>{{ b.car_count }}</td>
                <td class="text-no-wrap">
                  <v-btn size="small" variant="text" color="primary" @click="openCard(b.autobase_id)">Карточка</v-btn>
                  <v-btn size="small" variant="text" @click="editBase(b)">Изм.</v-btn>
                  <v-btn size="small" variant="text" color="error" @click="deleteBase(b.autobase_id)">Удал.</v-btn>
                </td>
              </tr>
            </tbody>
          </v-table>
        </v-card>

        <v-card class="pa-3">
          <v-card-title>Гаражи</v-card-title>
          <v-form class="d-flex flex-wrap ga-2 mb-3" @submit.prevent="saveGarage">
            <v-select v-model="garageForm.autobase" :items="autobases" item-title="name" item-value="autobase_id" label="Автобаза" required />
            <v-text-field v-model="garageForm.name" label="Название гаража" required />
            <v-text-field v-model="garageForm.address" label="Адрес" required />
            <v-btn type="submit" color="primary">{{ garageForm.garage_id ? 'Сохранить' : 'Добавить' }}</v-btn>
            <v-btn v-if="garageForm.garage_id" variant="text" @click="resetGarageForm">Отмена</v-btn>
          </v-form>

          <v-table>
            <thead>
              <tr><th>Название</th><th>Автобаза</th><th>Адрес</th><th>Действия</th></tr>
            </thead>
            <tbody>
              <tr v-for="g in garages" :key="g.garage_id">
                <td>{{ g.name }}</td>
                <td>{{ g.autobase_name }}</td>
                <td>{{ g.address }}</td>
                <td class="text-no-wrap">
                  <v-btn size="small" variant="text" @click="editGarage(g)">Изм.</v-btn>
                  <v-btn size="small" variant="text" color="error" @click="deleteGarage(g.garage_id)">Удал.</v-btn>
                </td>
              </tr>
            </tbody>
          </v-table>
        </v-card>
      </v-col>

      <v-col v-if="selectedBase" cols="12" md="5">
        <AutobaseCard :autobase="selectedBase" @close="selectedBase = null" />
      </v-col>
    </v-row>
  </div>
</template>

<script>
import AutobaseCard from '@/components/AutobaseCard.vue'
import { api, errorText } from '@/api'

export default {
  name: 'AutobasesView',
  components: { AutobaseCard },
  data() {
    return {
      autobases: [],
      garages: [],
      selectedBase: null,
      error: '',
      baseForm: { autobase_id: null, code: '', name: '', address: '' },
      garageForm: { garage_id: null, autobase: null, name: '', address: '' },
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
      } catch (err) {
        this.error = errorText(err)
      }
    },
    async openCard(id) {
      this.error = ''
      try {
        this.selectedBase = (await api.get('/autobases/' + id + '/')).data
      } catch (err) {
        this.error = errorText(err)
      }
    },
    editBase(b) {
      this.baseForm = { autobase_id: b.autobase_id, code: b.code, name: b.name, address: b.address }
    },
    resetBaseForm() {
      this.baseForm = { autobase_id: null, code: '', name: '', address: '' }
    },
    async saveBase() {
      this.error = ''
      try {
        const data = { code: this.baseForm.code, name: this.baseForm.name, address: this.baseForm.address }
        if (this.baseForm.autobase_id) {
          await api.patch('/autobases/' + this.baseForm.autobase_id + '/', data)
        } else {
          await api.post('/autobases/', data)
        }
        this.resetBaseForm()
        await this.loadData()
      } catch (err) {
        this.error = errorText(err)
      }
    },
    async deleteBase(id) {
      this.error = ''
      try {
        await api.delete('/autobases/' + id + '/')
        if (this.selectedBase && this.selectedBase.autobase_id === id) this.selectedBase = null
        await this.loadData()
      } catch (err) {
        this.error = errorText(err)
      }
    },
    editGarage(g) {
      this.garageForm = { garage_id: g.garage_id, autobase: g.autobase, name: g.name, address: g.address }
    },
    resetGarageForm() {
      this.garageForm = { garage_id: null, autobase: null, name: '', address: '' }
    },
    async saveGarage() {
      this.error = ''
      try {
        const data = { autobase: this.garageForm.autobase, name: this.garageForm.name, address: this.garageForm.address }
        if (this.garageForm.garage_id) {
          await api.patch('/garages/' + this.garageForm.garage_id + '/', data)
        } else {
          await api.post('/garages/', data)
        }
        this.resetGarageForm()
        await this.loadData()
      } catch (err) {
        this.error = errorText(err)
      }
    },
    async deleteGarage(id) {
      this.error = ''
      try {
        await api.delete('/garages/' + id + '/')
        await this.loadData()
      } catch (err) {
        this.error = errorText(err)
      }
    },
  },
}
</script>
