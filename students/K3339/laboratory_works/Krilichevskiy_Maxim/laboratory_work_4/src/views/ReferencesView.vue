<template>
  <div>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4" closable @click:close="error = ''">
      {{ error }}
    </v-alert>

    <v-card elevation="2">
      <v-tabs v-model="tab" color="primary">
        <v-tab value="fuelTypes">Виды ГСМ</v-tab>
        <v-tab value="counterparties">Контрагенты</v-tab>
      </v-tabs>
      <v-divider />

      <v-window v-model="tab">
        <!-- Вкладка: Виды ГСМ -->
        <v-window-item value="fuelTypes">
          <v-card-title class="d-flex align-center justify-space-between flex-wrap ga-2">
            <span>Справочник видов ГСМ</span>
            <v-btn color="primary" prepend-icon="mdi-plus" @click="openFuelDialog()">
              Добавить вид ГСМ
            </v-btn>
          </v-card-title>
          <v-data-table :headers="fuelHeaders" :items="fuelTypes" :loading="loading" item-value="fuel_type_id">
            <template #item.price_per_liter="{ item }">
              {{ item.price_per_liter }} ₽/л
            </template>
            <template #item.actions="{ item }">
              <v-btn icon="mdi-pencil" size="small" variant="text" @click="openFuelDialog(item)" />
              <v-btn icon="mdi-delete" size="small" variant="text" color="error" @click="deleteFuel(item)" />
            </template>
          </v-data-table>
        </v-window-item>

        <!-- Вкладка: Контрагенты -->
        <v-window-item value="counterparties">
          <v-card-title class="d-flex align-center justify-space-between flex-wrap ga-2">
            <span>Контрагенты (грузоотправители и грузополучатели)</span>
            <v-btn color="primary" prepend-icon="mdi-plus" @click="openCpDialog()">
              Добавить контрагента
            </v-btn>
          </v-card-title>
          <v-data-table
            :headers="cpHeaders"
            :items="counterparties"
            :loading="loading"
            item-value="counterparty_id"
          >
            <template #item.actions="{ item }">
              <v-btn icon="mdi-pencil" size="small" variant="text" @click="openCpDialog(item)" />
              <v-btn icon="mdi-delete" size="small" variant="text" color="error" @click="deleteCp(item)" />
            </template>
          </v-data-table>
        </v-window-item>
      </v-window>
    </v-card>

    <!-- Диалог вида ГСМ -->
    <v-dialog v-model="fuelDialog" max-width="480">
      <v-card>
        <v-card-title>{{ fuelForm.fuel_type_id ? 'Редактировать вид ГСМ' : 'Новый вид ГСМ' }}</v-card-title>
        <v-card-text>
          <v-text-field v-model="fuelForm.name" label="Название (например, АИ-95)" variant="outlined" class="mb-2" required />
          <v-combobox
            v-model="fuelForm.category"
            :items="['бензин', 'дизель', 'масло', 'смазка']"
            label="Категория"
            variant="outlined"
            class="mb-2"
            required
          />
          <v-text-field
            v-model="fuelForm.price_per_liter"
            label="Цена за литр (₽)"
            type="number"
            step="0.01"
            min="0"
            variant="outlined"
            required
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="fuelDialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="saveFuel">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Диалог контрагента -->
    <v-dialog v-model="cpDialog" max-width="480">
      <v-card>
        <v-card-title>{{ cpForm.counterparty_id ? 'Редактировать контрагента' : 'Новый контрагент' }}</v-card-title>
        <v-card-text>
          <v-text-field v-model="cpForm.name" label="Название организации" variant="outlined" class="mb-2" required />
          <v-text-field v-model="cpForm.address" label="Адрес" variant="outlined" required />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="cpDialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="saveCp">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { api, extractApiError } from '@/api/client'

const tab = ref('fuelTypes')
const fuelTypes = ref([])
const counterparties = ref([])
const loading = ref(false)
const saving = ref(false)
const error = ref('')

const fuelDialog = ref(false)
const fuelForm = reactive({ fuel_type_id: null, name: '', category: 'бензин', price_per_liter: '' })

const cpDialog = ref(false)
const cpForm = reactive({ counterparty_id: null, name: '', address: '' })

const fuelHeaders = [
  { title: 'Название', key: 'name' },
  { title: 'Категория', key: 'category' },
  { title: 'Цена за литр', key: 'price_per_liter' },
  { title: 'Действия', key: 'actions', sortable: false, align: 'end' },
]

const cpHeaders = [
  { title: 'Организация', key: 'name' },
  { title: 'Адрес', key: 'address' },
  { title: 'Действия', key: 'actions', sortable: false, align: 'end' },
]

async function loadAll() {
  loading.value = true
  error.value = ''
  try {
    const [fRes, cRes] = await Promise.all([
      api.get('/fuel-types/'),
      api.get('/counterparties/'),
    ])
    fuelTypes.value = fRes.data
    counterparties.value = cRes.data
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось загрузить справочники.')
  } finally {
    loading.value = false
  }
}

function openFuelDialog(item = null) {
  fuelForm.fuel_type_id = item ? item.fuel_type_id : null
  fuelForm.name = item ? item.name : ''
  fuelForm.category = item ? item.category : 'бензин'
  fuelForm.price_per_liter = item ? item.price_per_liter : ''
  fuelDialog.value = true
}

async function saveFuel() {
  saving.value = true
  error.value = ''
  try {
    const payload = {
      name: fuelForm.name,
      category: fuelForm.category,
      price_per_liter: fuelForm.price_per_liter,
    }
    if (fuelForm.fuel_type_id) {
      await api.patch(`/fuel-types/${fuelForm.fuel_type_id}/`, payload)
    } else {
      await api.post('/fuel-types/', payload)
    }
    fuelDialog.value = false
    await loadAll()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось сохранить вид ГСМ.')
  } finally {
    saving.value = false
  }
}

async function deleteFuel(item) {
  if (!confirm(`Удалить вид ГСМ «${item.name}»?`)) return
  error.value = ''
  try {
    await api.delete(`/fuel-types/${item.fuel_type_id}/`)
    await loadAll()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось удалить вид ГСМ.')
  }
}

function openCpDialog(item = null) {
  cpForm.counterparty_id = item ? item.counterparty_id : null
  cpForm.name = item ? item.name : ''
  cpForm.address = item ? item.address : ''
  cpDialog.value = true
}

async function saveCp() {
  saving.value = true
  error.value = ''
  try {
    const payload = { name: cpForm.name, address: cpForm.address }
    if (cpForm.counterparty_id) {
      await api.patch(`/counterparties/${cpForm.counterparty_id}/`, payload)
    } else {
      await api.post('/counterparties/', payload)
    }
    cpDialog.value = false
    await loadAll()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось сохранить контрагента.')
  } finally {
    saving.value = false
  }
}

async function deleteCp(item) {
  if (!confirm(`Удалить контрагента «${item.name}»?`)) return
  error.value = ''
  try {
    await api.delete(`/counterparties/${item.counterparty_id}/`)
    await loadAll()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось удалить контрагента.')
  }
}

onMounted(loadAll)
</script>
