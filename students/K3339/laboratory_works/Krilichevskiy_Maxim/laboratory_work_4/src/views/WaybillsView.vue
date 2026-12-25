<template>
  <div>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4" closable @click:close="error = ''">
      {{ error }}
    </v-alert>

    <v-row>
      <!-- Список путевых листов -->
      <v-col cols="12" :lg="selectedWaybill ? 7 : 12">
        <v-card elevation="2">
          <v-card-title class="d-flex align-center justify-space-between flex-wrap ga-2">
            <span>Путевые листы</span>
            <v-btn color="primary" prepend-icon="mdi-plus" @click="openDialog()">
              Оформить путевой лист
            </v-btn>
          </v-card-title>

          <v-card-text class="pb-0">
            <v-text-field
              v-model="search"
              label="Поиск по номеру, автомобилю или маршруту"
              prepend-inner-icon="mdi-magnify"
              variant="outlined"
              density="compact"
              clearable
              style="max-width: 400px"
            />
          </v-card-text>

          <v-data-table
            :headers="headers"
            :items="waybills"
            :search="search"
            :loading="loading"
            item-value="waybill_id"
            hover
            @click:row="(_, { item }) => (selectedWaybill = item)"
          >
            <template #item.driver_name="{ item }">
              {{ formatDriver(item.driver) }}
            </template>
            <template #item.mileage="{ item }">
              {{ item.loaded_mileage }} / {{ item.total_mileage }} км
            </template>
            <template #item.fuel_count="{ item }">
              <v-chip size="small" :color="item.fuel_issues.length ? 'primary' : 'grey'" variant="tonal">
                {{ item.fuel_issues.length }}
              </v-chip>
            </template>
            <template #item.actions="{ item }">
              <v-btn
                icon="mdi-eye"
                size="small"
                variant="text"
                color="primary"
                title="Выданные ГСМ"
                @click.stop="selectedWaybill = item"
              />
              <v-btn
                icon="mdi-pencil"
                size="small"
                variant="text"
                title="Редактировать"
                @click.stop="openDialog(item)"
              />
              <v-btn
                icon="mdi-delete"
                size="small"
                variant="text"
                color="error"
                title="Удалить"
                @click.stop="deleteWaybill(item)"
              />
            </template>
          </v-data-table>
        </v-card>
      </v-col>

      <!-- Карточка выбранного путевого листа и выданные по нему ГСМ -->
      <v-col v-if="selectedWaybill" cols="12" lg="5">
        <v-card elevation="2">
          <v-card-title class="d-flex align-center justify-space-between">
            <span>Путевой лист № {{ selectedWaybill.number }}</span>
            <v-btn icon="mdi-close" size="small" variant="text" @click="selectedWaybill = null" />
          </v-card-title>
          <v-card-subtitle>Дата выдачи: {{ selectedWaybill.issue_date }}</v-card-subtitle>

          <v-card-text>
            <v-list density="compact">
              <v-list-item title="Автомобиль" :subtitle="selectedWaybill.car_display" />
              <v-list-item title="Водитель" :subtitle="formatDriver(selectedWaybill.driver)" />
              <v-list-item
                title="Грузоотправитель → Грузополучатель"
                :subtitle="`${selectedWaybill.shipper_name} → ${selectedWaybill.consignee_name}`"
              />
              <v-list-item
                title="Маршрут"
                :subtitle="`${selectedWaybill.loading_point} → ${selectedWaybill.unloading_point}`"
              />
              <v-list-item
                title="Пробег (с грузом / общий)"
                :subtitle="`${selectedWaybill.loaded_mileage} / ${selectedWaybill.total_mileage} км`"
              />
              <v-list-item
                title="Время в наряде"
                :subtitle="formatDuty(selectedWaybill)"
              />
            </v-list>

            <v-divider class="my-3" />
            <div class="text-subtitle-1 font-weight-medium mb-2">
              Выданные по рейсу виды ГСМ
            </div>

            <v-table v-if="selectedWaybill.fuel_issues.length" density="compact">
              <thead>
                <tr>
                  <th>Ведомость</th>
                  <th>Вид ГСМ</th>
                  <th class="text-right">Литры</th>
                  <th class="text-right">Кг</th>
                  <th class="text-right">Цена</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="issue in selectedWaybill.fuel_issues" :key="issue.issue_id">
                  <td>{{ issue.sheet_number }} ({{ issue.sheet_date }})</td>
                  <td>{{ issue.fuel_type_name }}</td>
                  <td class="text-right">{{ issue.liters }}</td>
                  <td class="text-right">{{ issue.kilograms }}</td>
                  <td class="text-right">{{ issue.price_per_liter }} ₽</td>
                </tr>
              </tbody>
            </v-table>
            <v-alert v-else type="info" variant="tonal" density="compact">
              По этому путевому листу ещё не оформлено выдач ГСМ. Их можно добавить в разделе «Раздаточные ведомости».
            </v-alert>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <!-- Диалог оформления/редактирования путевого листа -->
    <v-dialog v-model="dialog" max-width="680">
      <v-card>
        <v-card-title>{{ form.waybill_id ? 'Редактировать путевой лист' : 'Новый путевой лист' }}</v-card-title>
        <v-card-text>
          <v-row dense>
            <v-col cols="12" sm="6">
              <v-text-field v-model="form.number" label="Номер путевого листа" variant="outlined" required />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field v-model="form.issue_date" label="Дата выдачи" type="date" variant="outlined" required />
            </v-col>

            <v-col cols="12" sm="6">
              <v-select
                v-model="form.car"
                :items="carOptions"
                item-title="label"
                item-value="car_id"
                label="Автомобиль"
                variant="outlined"
                required
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-select
                v-model="form.driver"
                :items="driverOptions"
                item-title="label"
                item-value="driver_id"
                label="Водитель"
                variant="outlined"
                required
              />
            </v-col>

            <v-col cols="12" sm="6">
              <v-select
                v-model="form.shipper"
                :items="counterparties"
                item-title="name"
                item-value="counterparty_id"
                label="Грузоотправитель"
                variant="outlined"
                required
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-select
                v-model="form.consignee"
                :items="counterparties"
                item-title="name"
                item-value="counterparty_id"
                label="Грузополучатель"
                variant="outlined"
                required
              />
            </v-col>

            <v-col cols="12" sm="6">
              <v-text-field v-model="form.loading_point" label="Пункт погрузки" variant="outlined" required />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field v-model="form.unloading_point" label="Пункт разгрузки" variant="outlined" required />
            </v-col>

            <v-col cols="12" sm="6">
              <v-text-field
                v-model="form.total_mileage"
                label="Общий пробег (км)"
                type="number"
                step="0.01"
                min="0"
                variant="outlined"
                required
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field
                v-model="form.loaded_mileage"
                label="Пробег с грузом (км)"
                type="number"
                step="0.01"
                min="0"
                variant="outlined"
                required
              />
            </v-col>

            <v-col cols="12" sm="6">
              <v-text-field
                v-model="form.duty_days"
                label="Дней в наряде"
                type="number"
                min="0"
                variant="outlined"
                hint="Укажите дни и/или часы"
                persistent-hint
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field
                v-model="form.duty_hours"
                label="Часов в наряде"
                type="number"
                step="0.5"
                min="0"
                variant="outlined"
              />
            </v-col>
          </v-row>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="saveWaybill">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { api, extractApiError } from '@/api/client'

const waybills = ref([])
const cars = ref([])
const drivers = ref([])
const counterparties = ref([])
const selectedWaybill = ref(null)
const search = ref('')
const loading = ref(false)
const saving = ref(false)
const error = ref('')

const dialog = ref(false)
const form = reactive({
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
})

const headers = [
  { title: 'Номер', key: 'number' },
  { title: 'Дата', key: 'issue_date' },
  { title: 'Автомобиль', key: 'car_display' },
  { title: 'Водитель', key: 'driver_name', sortable: false },
  { title: 'Пробег', key: 'mileage', sortable: false },
  { title: 'Выдач ГСМ', key: 'fuel_count', align: 'center', sortable: false },
  { title: 'Действия', key: 'actions', sortable: false, align: 'end' },
]

const carOptions = computed(() =>
  cars.value.map((c) => ({
    car_id: c.car_id,
    label: `${c.brand} (${c.reg_number}) — ${c.autobase_name}`,
  })),
)

const driverOptions = computed(() =>
  drivers.value.map((d) => ({
    driver_id: d.driver_id,
    label: `${d.last_name} ${d.first_name} ${d.patronymic || ''}`.trim() + ` (${d.autobase_name})`,
  })),
)

function formatDriver(driver) {
  if (!driver) return '—'
  return `${driver.last_name} ${driver.first_name} ${driver.patronymic || ''}`.trim()
}

function formatDuty(w) {
  const parts = []
  if (w.duty_days !== null && w.duty_days !== '') parts.push(`${w.duty_days} дн.`)
  if (w.duty_hours !== null && w.duty_hours !== '') parts.push(`${w.duty_hours} ч.`)
  return parts.length ? parts.join(' ') : '—'
}

async function loadWaybills() {
  loading.value = true
  error.value = ''
  try {
    const { data } = await api.get('/waybills/with-fuel/')
    waybills.value = data
    if (selectedWaybill.value) {
      selectedWaybill.value =
        data.find((w) => w.waybill_id === selectedWaybill.value.waybill_id) || null
    }
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось загрузить путевые листы.')
  } finally {
    loading.value = false
  }
}

function openDialog(item = null) {
  form.waybill_id = item ? item.waybill_id : null
  form.number = item ? item.number : ''
  form.issue_date = item ? item.issue_date : new Date().toISOString().slice(0, 10)
  form.car = item ? item.car : null
  form.driver = item ? item.driver?.driver_id || item.driver : null
  form.shipper = item ? item.shipper : null
  form.consignee = item ? item.consignee : null
  form.loading_point = item ? item.loading_point : ''
  form.unloading_point = item ? item.unloading_point : ''
  form.total_mileage = item ? item.total_mileage : ''
  form.loaded_mileage = item ? item.loaded_mileage : ''
  form.duty_days = item?.duty_days ?? ''
  form.duty_hours = item?.duty_hours ?? ''
  dialog.value = true
}

async function saveWaybill() {
  saving.value = true
  error.value = ''
  try {
    const payload = {
      number: form.number,
      issue_date: form.issue_date,
      car: form.car,
      driver: form.driver,
      shipper: form.shipper,
      consignee: form.consignee,
      loading_point: form.loading_point,
      unloading_point: form.unloading_point,
      total_mileage: form.total_mileage,
      loaded_mileage: form.loaded_mileage,
      duty_days: form.duty_days === '' || form.duty_days === null ? null : Number(form.duty_days),
      duty_hours: form.duty_hours === '' || form.duty_hours === null ? null : form.duty_hours,
    }
    if (form.waybill_id) {
      await api.patch(`/waybills/${form.waybill_id}/`, payload)
    } else {
      await api.post('/waybills/', payload)
    }
    dialog.value = false
    await loadWaybills()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось сохранить путевой лист.')
  } finally {
    saving.value = false
  }
}

async function deleteWaybill(item) {
  if (!confirm(`Удалить путевой лист № ${item.number}?`)) return
  error.value = ''
  try {
    await api.delete(`/waybills/${item.waybill_id}/`)
    if (selectedWaybill.value?.waybill_id === item.waybill_id) {
      selectedWaybill.value = null
    }
    await loadWaybills()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось удалить путевой лист.')
  }
}

onMounted(async () => {
  try {
    const [carsRes, driversRes, cpRes] = await Promise.all([
      api.get('/cars/'),
      api.get('/drivers/'),
      api.get('/counterparties/'),
    ])
    cars.value = carsRes.data
    drivers.value = driversRes.data
    counterparties.value = cpRes.data
    await loadWaybills()
  } catch (err) {
    error.value = extractApiError(err)
  }
})
</script>
