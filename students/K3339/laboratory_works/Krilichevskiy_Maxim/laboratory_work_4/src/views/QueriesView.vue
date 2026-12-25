<template>
  <div>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4" closable @click:close="error = ''">
      {{ error }}
    </v-alert>

    <v-card elevation="2">
      <v-tabs v-model="tab" color="primary" show-arrows>
        <v-tab value="q1">1. Авто по автобазам</v-tab>
        <v-tab value="q2">2. Заправки в те же дни</v-tab>
        <v-tab value="q3">3. Топливо по путевым</v-tab>
        <v-tab value="q4">4. Топливо по видам ГСМ</v-tab>
        <v-tab value="q5">5. История водителя</v-tab>
      </v-tabs>
      <v-divider />

      <v-window v-model="tab">
        <!-- Запрос 1: Автобазы с числом автомобилей -->
        <v-window-item value="q1">
          <v-card-text>
            <div class="d-flex align-center justify-space-between flex-wrap ga-2 mb-4">
              <div class="text-subtitle-1">
                Список автобаз и количество закреплённых за ними автомобилей
              </div>
              <v-btn color="primary" :loading="loading" prepend-icon="mdi-refresh" @click="runQ1">
                Обновить
              </v-btn>
            </div>
            <v-data-table :headers="q1Headers" :items="q1Data" :loading="loading" />
          </v-card-text>
        </v-window-item>

        <!-- Запрос 2: Водители, заправлявшиеся в те же дни -->
        <v-window-item value="q2">
          <v-card-text>
            <div class="text-subtitle-1 mb-3">
              Водители, заправлявшиеся в те же даты, что и выбранный водитель
            </div>
            <v-row align="center" class="mb-2">
              <v-col cols="12" sm="6" md="4">
                <v-select
                  v-model="q2DriverId"
                  :items="driverOptions"
                  item-title="label"
                  item-value="driver_id"
                  label="Выберите водителя"
                  variant="outlined"
                  density="compact"
                  hide-details
                />
              </v-col>
              <v-col cols="12" sm="auto">
                <v-btn color="primary" :loading="loading" :disabled="!q2DriverId" @click="runQ2">
                  Выполнить запрос
                </v-btn>
              </v-col>
            </v-row>
            <v-data-table
              v-if="q2Loaded"
              :headers="q2Headers"
              :items="q2Data"
              :loading="loading"
              no-data-text="Совпадений по датам заправок не найдено."
            />
          </v-card-text>
        </v-window-item>

        <!-- Запрос 3: Топливо по путевым листам за период -->
        <v-window-item value="q3">
          <v-card-text>
            <div class="text-subtitle-1 mb-3">
              Суммарное количество выданного топлива по путевым листам за период
            </div>
            <v-row align="center" class="mb-2">
              <v-col cols="12" sm="4" md="3">
                <v-text-field v-model="q3Start" label="Дата начала" type="date" variant="outlined" density="compact" hide-details />
              </v-col>
              <v-col cols="12" sm="4" md="3">
                <v-text-field v-model="q3End" label="Дата окончания" type="date" variant="outlined" density="compact" hide-details />
              </v-col>
              <v-col cols="12" sm="auto">
                <v-btn color="primary" :loading="loading" @click="runQ3">Выполнить запрос</v-btn>
              </v-col>
            </v-row>
            <v-data-table
              v-if="q3Loaded"
              :headers="q3Headers"
              :items="q3Data"
              :loading="loading"
              no-data-text="За выбранный период выдач не найдено."
            />
          </v-card-text>
        </v-window-item>

        <!-- Запрос 4: Топливо по видам ГСМ за период -->
        <v-window-item value="q4">
          <v-card-text>
            <div class="text-subtitle-1 mb-3">
              Суммарный отпуск топлива по видам ГСМ за период
            </div>
            <v-row align="center" class="mb-2">
              <v-col cols="12" sm="4" md="3">
                <v-text-field v-model="q4Start" label="Дата начала" type="date" variant="outlined" density="compact" hide-details />
              </v-col>
              <v-col cols="12" sm="4" md="3">
                <v-text-field v-model="q4End" label="Дата окончания" type="date" variant="outlined" density="compact" hide-details />
              </v-col>
              <v-col cols="12" sm="auto">
                <v-btn color="primary" :loading="loading" @click="runQ4">Выполнить запрос</v-btn>
              </v-col>
            </v-row>
            <v-data-table
              v-if="q4Loaded"
              :headers="q4Headers"
              :items="q4Data"
              :loading="loading"
              no-data-text="За выбранный период выдач не найдено."
            />
          </v-card-text>
        </v-window-item>

        <!-- Запрос 5: История заправок водителя -->
        <v-window-item value="q5">
          <v-card-text>
            <div class="text-subtitle-1 mb-3">
              История всех заправок и общий расход топлива по водителю
            </div>
            <v-row align="center" class="mb-3">
              <v-col cols="12" sm="6" md="4">
                <v-select
                  v-model="q5DriverId"
                  :items="driverOptions"
                  item-title="label"
                  item-value="driver_id"
                  label="Выберите водителя"
                  variant="outlined"
                  density="compact"
                  hide-details
                />
              </v-col>
              <v-col cols="12" sm="auto">
                <v-btn color="primary" :loading="loading" :disabled="!q5DriverId" @click="runQ5">
                  Выполнить запрос
                </v-btn>
              </v-col>
            </v-row>

            <div v-if="q5Data">
              <div class="d-flex ga-3 flex-wrap mb-3">
                <v-chip color="primary" variant="tonal" size="large">
                  Всего литров: <strong class="ml-1">{{ q5Data.totals.total_liters }} л</strong>
                </v-chip>
                <v-chip color="secondary" variant="tonal" size="large">
                  Всего килограммов: <strong class="ml-1">{{ q5Data.totals.total_kilograms }} кг</strong>
                </v-chip>
              </div>
              <v-data-table
                :headers="q5Headers"
                :items="q5Data.issues"
                :loading="loading"
                no-data-text="У водителя пока нет заправок."
              />
            </div>
          </v-card-text>
        </v-window-item>
      </v-window>
    </v-card>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { api, extractApiError } from '@/api/client'

const tab = ref('q1')
const loading = ref(false)
const error = ref('')
const drivers = ref([])

const today = new Date().toISOString().slice(0, 10)
const yearStart = `${today.slice(0, 4)}-01-01`

// Q1
const q1Data = ref([])
const q1Headers = [
  { title: 'Код автобазы', key: 'code' },
  { title: 'Название', key: 'name' },
  { title: 'Количество автомобилей', key: 'car_count', align: 'center' },
]

// Q2
const q2DriverId = ref(null)
const q2Data = ref([])
const q2Loaded = ref(false)
const q2Headers = [
  { title: 'ID', key: 'driver_id' },
  { title: 'Фамилия', key: 'last_name' },
  { title: 'Имя', key: 'first_name' },
  { title: 'Отчество', key: 'patronymic' },
]

// Q3
const q3Start = ref(yearStart)
const q3End = ref(today)
const q3Data = ref([])
const q3Loaded = ref(false)
const q3Headers = [
  { title: 'Номер путевого листа', key: 'waybill_number' },
  { title: 'Всего литров', key: 'total_liters', align: 'end' },
  { title: 'Всего кг', key: 'total_kilograms', align: 'end' },
]

// Q4
const q4Start = ref(yearStart)
const q4End = ref(today)
const q4Data = ref([])
const q4Loaded = ref(false)
const q4Headers = [
  { title: 'Вид ГСМ', key: 'fuel_type' },
  { title: 'Всего литров', key: 'total_liters', align: 'end' },
  { title: 'Всего кг', key: 'total_kilograms', align: 'end' },
]

// Q5
const q5DriverId = ref(null)
const q5Data = ref(null)
const q5Headers = [
  { title: 'Дата', key: 'date' },
  { title: 'Путевой лист', key: 'waybill_number' },
  { title: 'Вид ГСМ', key: 'fuel_type' },
  { title: 'Литры', key: 'liters', align: 'end' },
  { title: 'Кг', key: 'kilograms', align: 'end' },
]

const driverOptions = computed(() =>
  drivers.value.map((d) => ({
    driver_id: d.driver_id,
    label: `${d.last_name} ${d.first_name} ${d.patronymic || ''}`.trim() + ` (${d.autobase_name})`,
  })),
)

async function runQ1() {
  loading.value = true
  error.value = ''
  try {
    const { data } = await api.get('/autobases/')
    q1Data.value = data
  } catch (err) {
    error.value = extractApiError(err)
  } finally {
    loading.value = false
  }
}

async function runQ2() {
  loading.value = true
  error.value = ''
  try {
    const { data } = await api.get(`/drivers/${q2DriverId.value}/same-day-refuelings/`)
    q2Data.value = data
    q2Loaded.value = true
  } catch (err) {
    error.value = extractApiError(err)
  } finally {
    loading.value = false
  }
}

async function runQ3() {
  loading.value = true
  error.value = ''
  try {
    const { data } = await api.get('/fuel/by-waybill/', {
      params: { start_date: q3Start.value, end_date: q3End.value },
    })
    q3Data.value = data
    q3Loaded.value = true
  } catch (err) {
    error.value = extractApiError(err)
  } finally {
    loading.value = false
  }
}

async function runQ4() {
  loading.value = true
  error.value = ''
  try {
    const { data } = await api.get('/fuel/by-type/', {
      params: { start_date: q4Start.value, end_date: q4End.value },
    })
    q4Data.value = data
    q4Loaded.value = true
  } catch (err) {
    error.value = extractApiError(err)
  } finally {
    loading.value = false
  }
}

async function runQ5() {
  loading.value = true
  error.value = ''
  try {
    const { data } = await api.get(`/drivers/${q5DriverId.value}/refuelings/`)
    q5Data.value = data
  } catch (err) {
    error.value = extractApiError(err)
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  try {
    const [dRes] = await Promise.all([api.get('/drivers/'), runQ1()])
    drivers.value = dRes.data
  } catch (err) {
    error.value = extractApiError(err)
  }
})
</script>
