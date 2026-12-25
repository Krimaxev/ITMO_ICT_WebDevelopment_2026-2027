<template>
  <div>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4" closable @click:close="error = ''">
      {{ error }}
    </v-alert>

    <v-card elevation="2">
      <v-card-title class="d-flex align-center justify-space-between flex-wrap ga-3">
        <span>Парк автомобилей</span>
        <v-btn color="primary" prepend-icon="mdi-plus" @click="openDialog()">
          Добавить автомобиль
        </v-btn>
      </v-card-title>

      <v-card-text class="pb-0">
        <v-row>
          <v-col cols="12" sm="6" md="4">
            <v-select
              v-model="filterAutobase"
              :items="autobases"
              item-title="name"
              item-value="autobase_id"
              label="Фильтр по автобазе"
              variant="outlined"
              density="compact"
              clearable
              @update:model-value="loadCars"
            />
          </v-col>
          <v-col cols="12" sm="6" md="4">
            <v-text-field
              v-model="search"
              label="Поиск по марке или номеру"
              prepend-inner-icon="mdi-magnify"
              variant="outlined"
              density="compact"
              clearable
            />
          </v-col>
        </v-row>
      </v-card-text>

      <v-data-table
        :headers="headers"
        :items="cars"
        :search="search"
        :loading="loading"
        item-value="car_id"
      >
        <template #item.actions="{ item }">
          <v-btn icon="mdi-pencil" size="small" variant="text" @click="openDialog(item)" />
          <v-btn icon="mdi-delete" size="small" variant="text" color="error" @click="deleteCar(item)" />
        </template>
      </v-data-table>
    </v-card>

    <v-dialog v-model="dialog" max-width="480">
      <v-card>
        <v-card-title>{{ form.car_id ? 'Редактировать автомобиль' : 'Новый автомобиль' }}</v-card-title>
        <v-card-text>
          <v-select
            v-model="form.autobase"
            :items="autobases"
            item-title="name"
            item-value="autobase_id"
            label="Автобаза"
            variant="outlined"
            class="mb-2"
            required
          />
          <v-text-field v-model="form.reg_number" label="Гос. номер" variant="outlined" class="mb-2" required />
          <v-text-field v-model="form.brand" label="Марка автомобиля" variant="outlined" required />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="saveCar">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { api, extractApiError } from '@/api/client'

const cars = ref([])
const autobases = ref([])
const filterAutobase = ref(null)
const search = ref('')
const loading = ref(false)
const saving = ref(false)
const error = ref('')

const dialog = ref(false)
const form = reactive({ car_id: null, autobase: null, reg_number: '', brand: '' })

const headers = [
  { title: 'Гос. номер', key: 'reg_number' },
  { title: 'Марка', key: 'brand' },
  { title: 'Автобаза', key: 'autobase_name' },
  { title: 'Действия', key: 'actions', sortable: false, align: 'end' },
]

async function loadAutobases() {
  const { data } = await api.get('/autobases/')
  autobases.value = data
}

async function loadCars() {
  loading.value = true
  error.value = ''
  try {
    const params = filterAutobase.value ? { autobase: filterAutobase.value } : {}
    const { data } = await api.get('/cars/', { params })
    cars.value = data
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось загрузить автомобили.')
  } finally {
    loading.value = false
  }
}

function openDialog(item = null) {
  form.car_id = item ? item.car_id : null
  form.autobase = item ? item.autobase : filterAutobase.value
  form.reg_number = item ? item.reg_number : ''
  form.brand = item ? item.brand : ''
  dialog.value = true
}

async function saveCar() {
  saving.value = true
  error.value = ''
  try {
    const payload = {
      autobase: form.autobase,
      reg_number: form.reg_number,
      brand: form.brand,
    }
    if (form.car_id) {
      await api.patch(`/cars/${form.car_id}/`, payload)
    } else {
      await api.post('/cars/', payload)
    }
    dialog.value = false
    await loadCars()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось сохранить автомобиль.')
  } finally {
    saving.value = false
  }
}

async function deleteCar(item) {
  if (!confirm(`Удалить автомобиль ${item.brand} (${item.reg_number})?`)) return
  error.value = ''
  try {
    await api.delete(`/cars/${item.car_id}/`)
    await loadCars()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось удалить автомобиль.')
  }
}

onMounted(async () => {
  try {
    await Promise.all([loadAutobases(), loadCars()])
  } catch (err) {
    error.value = extractApiError(err)
  }
})
</script>
