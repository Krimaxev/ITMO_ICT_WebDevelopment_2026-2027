<template>
  <div>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4" closable @click:close="error = ''">
      {{ error }}
    </v-alert>

    <v-card elevation="2">
      <v-tabs v-model="tab" color="primary">
        <v-tab value="drivers">Водители автобаз</v-tab>
        <v-tab value="employees">Сотрудники гаражей</v-tab>
      </v-tabs>
      <v-divider />

      <v-window v-model="tab">
        <!-- Вкладка: Водители -->
        <v-window-item value="drivers">
          <v-card-title class="d-flex align-center justify-space-between flex-wrap ga-2">
            <span>Водители</span>
            <v-btn color="primary" prepend-icon="mdi-plus" @click="openDriverDialog()">
              Добавить водителя
            </v-btn>
          </v-card-title>
          <v-card-text class="pb-0">
            <v-select
              v-model="driverAutobaseFilter"
              :items="autobases"
              item-title="name"
              item-value="autobase_id"
              label="Фильтр по автобазе"
              variant="outlined"
              density="compact"
              clearable
              style="max-width: 320px"
              @update:model-value="loadDrivers"
            />
          </v-card-text>
          <v-data-table :headers="driverHeaders" :items="drivers" :loading="loading" item-value="driver_id">
            <template #item.actions="{ item }">
              <v-btn icon="mdi-pencil" size="small" variant="text" @click="openDriverDialog(item)" />
              <v-btn icon="mdi-delete" size="small" variant="text" color="error" @click="deleteDriver(item)" />
            </template>
          </v-data-table>
        </v-window-item>

        <!-- Вкладка: Сотрудники гаражей -->
        <v-window-item value="employees">
          <v-card-title class="d-flex align-center justify-space-between flex-wrap ga-2">
            <span>Сотрудники гаражей (в том числе заправщики)</span>
            <v-btn color="primary" prepend-icon="mdi-plus" @click="openEmployeeDialog()">
              Добавить сотрудника
            </v-btn>
          </v-card-title>
          <v-card-text class="pb-0">
            <v-row>
              <v-col cols="12" sm="5" md="4">
                <v-select
                  v-model="empGarageFilter"
                  :items="garages"
                  item-title="name"
                  item-value="garage_id"
                  label="Фильтр по гаражу"
                  variant="outlined"
                  density="compact"
                  clearable
                  @update:model-value="loadEmployees"
                />
              </v-col>
              <v-col cols="12" sm="5" md="4" class="d-flex align-center">
                <v-switch
                  v-model="onlyFuelers"
                  label="Только заправщики"
                  color="primary"
                  density="compact"
                  hide-details
                  @update:model-value="loadEmployees"
                />
              </v-col>
            </v-row>
          </v-card-text>
          <v-data-table :headers="empHeaders" :items="employees" :loading="loading" item-value="employee_id">
            <template #item.position="{ item }">
              <v-chip
                size="small"
                :color="item.position.toLowerCase() === 'заправщик' ? 'success' : 'secondary'"
                variant="tonal"
              >
                {{ item.position }}
              </v-chip>
            </template>
            <template #item.actions="{ item }">
              <v-btn icon="mdi-pencil" size="small" variant="text" @click="openEmployeeDialog(item)" />
              <v-btn icon="mdi-delete" size="small" variant="text" color="error" @click="deleteEmployee(item)" />
            </template>
          </v-data-table>
        </v-window-item>
      </v-window>
    </v-card>

    <!-- Диалог водителя -->
    <v-dialog v-model="driverDialog" max-width="480">
      <v-card>
        <v-card-title>{{ driverForm.driver_id ? 'Редактировать водителя' : 'Новый водитель' }}</v-card-title>
        <v-card-text>
          <v-select
            v-model="driverForm.autobase"
            :items="autobases"
            item-title="name"
            item-value="autobase_id"
            label="Автобаза"
            variant="outlined"
            class="mb-2"
            required
          />
          <v-text-field v-model="driverForm.last_name" label="Фамилия" variant="outlined" class="mb-2" required />
          <v-text-field v-model="driverForm.first_name" label="Имя" variant="outlined" class="mb-2" required />
          <v-text-field v-model="driverForm.patronymic" label="Отчество" variant="outlined" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="driverDialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="saveDriver">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Диалог сотрудника -->
    <v-dialog v-model="empDialog" max-width="480">
      <v-card>
        <v-card-title>{{ empForm.employee_id ? 'Редактировать сотрудника' : 'Новый сотрудник гаража' }}</v-card-title>
        <v-card-text>
          <v-select
            v-model="empForm.garage"
            :items="garages"
            item-title="name"
            item-value="garage_id"
            label="Гараж"
            variant="outlined"
            class="mb-2"
            required
          />
          <v-text-field v-model="empForm.last_name" label="Фамилия" variant="outlined" class="mb-2" required />
          <v-text-field v-model="empForm.first_name" label="Имя" variant="outlined" class="mb-2" required />
          <v-text-field v-model="empForm.patronymic" label="Отчество" variant="outlined" class="mb-2" />
          <v-combobox
            v-model="empForm.position"
            :items="['заправщик', 'диспетчер', 'механик', 'начальник гаража']"
            label="Должность"
            hint="Для подписи ведомостей укажите «заправщик»"
            persistent-hint
            variant="outlined"
            required
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="empDialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="saveEmployee">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { api, extractApiError } from '@/api/client'

const tab = ref('drivers')
const autobases = ref([])
const garages = ref([])
const drivers = ref([])
const employees = ref([])
const loading = ref(false)
const saving = ref(false)
const error = ref('')

const driverAutobaseFilter = ref(null)
const empGarageFilter = ref(null)
const onlyFuelers = ref(false)

const driverDialog = ref(false)
const driverForm = reactive({ driver_id: null, autobase: null, last_name: '', first_name: '', patronymic: '' })

const empDialog = ref(false)
const empForm = reactive({
  employee_id: null,
  garage: null,
  last_name: '',
  first_name: '',
  patronymic: '',
  position: 'заправщик',
})

const driverHeaders = [
  { title: 'Фамилия', key: 'last_name' },
  { title: 'Имя', key: 'first_name' },
  { title: 'Отчество', key: 'patronymic' },
  { title: 'Автобаза', key: 'autobase_name' },
  { title: 'Действия', key: 'actions', sortable: false, align: 'end' },
]

const empHeaders = [
  { title: 'Фамилия', key: 'last_name' },
  { title: 'Имя', key: 'first_name' },
  { title: 'Отчество', key: 'patronymic' },
  { title: 'Должность', key: 'position' },
  { title: 'Гараж', key: 'garage_name' },
  { title: 'Автобаза', key: 'autobase_name' },
  { title: 'Действия', key: 'actions', sortable: false, align: 'end' },
]

async function loadDrivers() {
  loading.value = true
  try {
    const params = driverAutobaseFilter.value ? { autobase: driverAutobaseFilter.value } : {}
    const { data } = await api.get('/drivers/', { params })
    drivers.value = data
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось загрузить водителей.')
  } finally {
    loading.value = false
  }
}

async function loadEmployees() {
  loading.value = true
  try {
    const params = {}
    if (empGarageFilter.value) params.garage = empGarageFilter.value
    if (onlyFuelers.value) params.position = 'заправщик'
    const { data } = await api.get('/employees/', { params })
    employees.value = data
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось загрузить сотрудников.')
  } finally {
    loading.value = false
  }
}

function openDriverDialog(item = null) {
  driverForm.driver_id = item ? item.driver_id : null
  driverForm.autobase = item ? item.autobase : driverAutobaseFilter.value
  driverForm.last_name = item ? item.last_name : ''
  driverForm.first_name = item ? item.first_name : ''
  driverForm.patronymic = item ? item.patronymic : ''
  driverDialog.value = true
}

async function saveDriver() {
  saving.value = true
  error.value = ''
  try {
    const payload = {
      autobase: driverForm.autobase,
      last_name: driverForm.last_name,
      first_name: driverForm.first_name,
      patronymic: driverForm.patronymic,
    }
    if (driverForm.driver_id) {
      await api.patch(`/drivers/${driverForm.driver_id}/`, payload)
    } else {
      await api.post('/drivers/', payload)
    }
    driverDialog.value = false
    await loadDrivers()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось сохранить водителя.')
  } finally {
    saving.value = false
  }
}

async function deleteDriver(item) {
  if (!confirm(`Удалить водителя ${item.last_name} ${item.first_name}?`)) return
  error.value = ''
  try {
    await api.delete(`/drivers/${item.driver_id}/`)
    await loadDrivers()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось удалить водителя.')
  }
}

function openEmployeeDialog(item = null) {
  empForm.employee_id = item ? item.employee_id : null
  empForm.garage = item ? item.garage : empGarageFilter.value
  empForm.last_name = item ? item.last_name : ''
  empForm.first_name = item ? item.first_name : ''
  empForm.patronymic = item ? item.patronymic : ''
  empForm.position = item ? item.position : 'заправщик'
  empDialog.value = true
}

async function saveEmployee() {
  saving.value = true
  error.value = ''
  try {
    const payload = {
      garage: empForm.garage,
      last_name: empForm.last_name,
      first_name: empForm.first_name,
      patronymic: empForm.patronymic,
      position: empForm.position,
    }
    if (empForm.employee_id) {
      await api.patch(`/employees/${empForm.employee_id}/`, payload)
    } else {
      await api.post('/employees/', payload)
    }
    empDialog.value = false
    await loadEmployees()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось сохранить сотрудника.')
  } finally {
    saving.value = false
  }
}

async function deleteEmployee(item) {
  if (!confirm(`Удалить сотрудника ${item.last_name} ${item.first_name}?`)) return
  error.value = ''
  try {
    await api.delete(`/employees/${item.employee_id}/`)
    await loadEmployees()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось удалить сотрудника.')
  }
}

onMounted(async () => {
  try {
    const [bRes, gRes] = await Promise.all([api.get('/autobases/'), api.get('/garages/')])
    autobases.value = bRes.data
    garages.value = gRes.data
    await Promise.all([loadDrivers(), loadEmployees()])
  } catch (err) {
    error.value = extractApiError(err)
  }
})
</script>
