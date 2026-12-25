<template>
  <div>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4 no-print" closable @click:close="error = ''">
      {{ error }}
    </v-alert>

    <v-row>
      <!-- Левая колонка: список раздаточных ведомостей -->
      <v-col cols="12" :lg="selectedSheet ? 5 : 12" class="no-print">
        <v-card elevation="2">
          <v-card-title class="d-flex align-center justify-space-between flex-wrap ga-2">
            <span>Раздаточные ведомости</span>
            <v-btn color="primary" prepend-icon="mdi-plus" @click="openSheetDialog()">
              Новая ведомость
            </v-btn>
          </v-card-title>

          <v-card-text class="pb-0">
            <v-select
              v-model="garageFilter"
              :items="garages"
              item-title="name"
              item-value="garage_id"
              label="Фильтр по гаражу"
              variant="outlined"
              density="compact"
              clearable
              @update:model-value="loadSheets"
            />
          </v-card-text>

          <v-data-table
            :headers="sheetHeaders"
            :items="sheets"
            :loading="loading"
            item-value="sheet_id"
            hover
            @click:row="(_, { item }) => (selectedSheet = item)"
          >
            <template #item.issues_count="{ item }">
              <v-chip size="small" color="primary" variant="tonal">
                {{ item.issues.length }}
              </v-chip>
            </template>
            <template #item.actions="{ item }">
              <v-btn
                icon="mdi-eye"
                size="small"
                variant="text"
                color="primary"
                title="Открыть ведомость"
                @click.stop="selectedSheet = item"
              />
              <v-btn
                icon="mdi-pencil"
                size="small"
                variant="text"
                title="Редактировать"
                @click.stop="openSheetDialog(item)"
              />
              <v-btn
                icon="mdi-delete"
                size="small"
                variant="text"
                color="error"
                title="Удалить"
                @click.stop="deleteSheet(item)"
              />
            </template>
          </v-data-table>
        </v-card>
      </v-col>

      <!-- Правая колонка: выбранная ведомость (также используется для печати) -->
      <v-col v-if="selectedSheet" cols="12" lg="7">
        <v-card elevation="2" class="pa-2">
          <v-card-title class="d-flex align-center justify-space-between flex-wrap ga-2">
            <div>
              <div class="text-h6">Раздаточная ведомость № {{ selectedSheet.number }}</div>
              <div class="text-body-2 text-medium-emphasis">
                Дата: {{ selectedSheet.date }} · {{ selectedSheet.autobase_name }} · {{ selectedSheet.garage_name }}
              </div>
            </div>
            <div class="d-flex ga-2 no-print">
              <v-btn color="primary" variant="tonal" prepend-icon="mdi-plus" size="small" @click="openIssueDialog()">
                Добавить выдачу
              </v-btn>
              <v-btn color="secondary" variant="outlined" prepend-icon="mdi-printer" size="small" @click="printSheet">
                Печать
              </v-btn>
              <v-btn icon="mdi-close" size="small" variant="text" @click="selectedSheet = null" />
            </div>
          </v-card-title>

          <v-card-text>
            <div class="mb-3 text-body-2">
              <strong>Заправщик:</strong> {{ selectedSheet.fueler_name }}
            </div>

            <v-table density="comfortable">
              <thead>
                <tr>
                  <th>Путевой лист</th>
                  <th>Автомобиль / Водитель</th>
                  <th>Вид ГСМ</th>
                  <th class="text-right">Литры</th>
                  <th class="text-right">Кг</th>
                  <th class="text-right">Цена/л</th>
                  <th class="text-right">Сумма</th>
                  <th class="text-right no-print">Действия</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="issue in selectedSheet.issues" :key="issue.issue_id">
                  <td>{{ issue.waybill_number }}</td>
                  <td>
                    <div>{{ issue.car_display }}</div>
                    <div class="text-caption text-medium-emphasis">{{ issue.driver_name }}</div>
                  </td>
                  <td>{{ issue.fuel_type_name }}</td>
                  <td class="text-right">{{ issue.liters }}</td>
                  <td class="text-right">{{ issue.kilograms }}</td>
                  <td class="text-right text-no-wrap">{{ issue.price_per_liter }} ₽</td>
                  <td class="text-right text-no-wrap">{{ formatMoney(Number(issue.liters) * Number(issue.price_per_liter)) }}</td>
                  <td class="text-right text-no-wrap no-print">
                    <v-btn icon="mdi-pencil" size="x-small" variant="text" @click="openIssueDialog(issue)" />
                    <v-btn icon="mdi-delete" size="x-small" variant="text" color="error" @click="deleteIssue(issue)" />
                  </td>
                </tr>
                <tr v-if="!selectedSheet.issues.length">
                  <td colspan="8" class="text-center text-medium-emphasis py-4">
                    Позиций выдачи ГСМ пока нет.
                  </td>
                </tr>
              </tbody>
              <tfoot v-if="selectedSheet.issues.length">
                <tr class="font-weight-bold">
                  <td colspan="3">Итого по ведомости:</td>
                  <td class="text-right">{{ sheetTotals.liters.toFixed(2) }}</td>
                  <td class="text-right">{{ sheetTotals.kilograms.toFixed(2) }}</td>
                  <td />
                  <td class="text-right text-no-wrap">{{ formatMoney(sheetTotals.cost) }}</td>
                  <td class="no-print" />
                </tr>
              </tfoot>
            </v-table>

            <div class="mt-6 pt-4 border-t d-flex justify-space-between text-body-2">
              <span>Подпись заправщика: ______________________ ({{ selectedSheet.fueler_name }})</span>
              <span>Дата: {{ selectedSheet.date }}</span>
            </div>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <!-- Диалог создания/редактирования ведомости -->
    <v-dialog v-model="sheetDialog" max-width="520">
      <v-card>
        <v-card-title>{{ sheetForm.sheet_id ? 'Редактировать ведомость' : 'Новая раздаточная ведомость' }}</v-card-title>
        <v-card-text>
          <v-text-field v-model="sheetForm.number" label="Номер ведомости" variant="outlined" class="mb-2" required />
          <v-text-field v-model="sheetForm.date" label="Дата" type="date" variant="outlined" class="mb-2" required />
          <v-select
            v-model="sheetForm.garage"
            :items="garages"
            item-title="name"
            item-value="garage_id"
            label="Гараж"
            variant="outlined"
            class="mb-2"
            required
            @update:model-value="sheetForm.fueler = null"
          />
          <v-select
            v-model="sheetForm.fueler"
            :items="availableFuelers"
            item-title="label"
            item-value="employee_id"
            label="Заправщик этого гаража"
            variant="outlined"
            :no-data-text="sheetForm.garage ? 'В выбранном гараже нет сотрудников с должностью «заправщик»' : 'Сначала выберите гараж'"
            required
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="sheetDialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="saveSheet">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Диалог добавления/редактирования позиции выдачи ГСМ -->
    <v-dialog v-model="issueDialog" max-width="520">
      <v-card>
        <v-card-title>{{ issueForm.issue_id ? 'Редактировать выдачу ГСМ' : 'Добавить выдачу ГСМ' }}</v-card-title>
        <v-card-text>
          <v-select
            v-model="issueForm.waybill"
            :items="availableWaybills"
            item-title="label"
            item-value="waybill_id"
            label="Путевой лист (той же автобазы)"
            variant="outlined"
            class="mb-2"
            no-data-text="Нет путевых листов для автомобилей этой автобазы"
            required
          />
          <v-select
            v-model="issueForm.fuel_type"
            :items="fuelTypes"
            item-title="name"
            item-value="fuel_type_id"
            label="Вид ГСМ"
            variant="outlined"
            class="mb-2"
            required
            @update:model-value="onFuelTypeSelected"
          />
          <v-row dense>
            <v-col cols="12" sm="4">
              <v-text-field v-model="issueForm.liters" label="Литры" type="number" step="0.01" min="0" variant="outlined" required />
            </v-col>
            <v-col cols="12" sm="4">
              <v-text-field v-model="issueForm.kilograms" label="Килограммы" type="number" step="0.01" min="0" variant="outlined" required />
            </v-col>
            <v-col cols="12" sm="4">
              <v-text-field v-model="issueForm.price_per_liter" label="Цена/л (₽)" type="number" step="0.01" min="0" variant="outlined" required />
            </v-col>
          </v-row>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="issueDialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="saveIssue">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { api, extractApiError } from '@/api/client'
import { authState } from '@/stores/auth'

const sheets = ref([])
const garages = ref([])
const employees = ref([])
const waybills = ref([])
const fuelTypes = ref([])
const selectedSheet = ref(null)
const garageFilter = ref(null)
const loading = ref(false)
const saving = ref(false)
const error = ref('')

const sheetDialog = ref(false)
const sheetForm = reactive({
  sheet_id: null,
  number: '',
  date: new Date().toISOString().slice(0, 10),
  garage: null,
  fueler: null,
})

const issueDialog = ref(false)
const issueForm = reactive({
  issue_id: null,
  waybill: null,
  fuel_type: null,
  liters: '',
  kilograms: '',
  price_per_liter: '',
})

const sheetHeaders = [
  { title: 'Номер', key: 'number' },
  { title: 'Дата', key: 'date' },
  { title: 'Гараж', key: 'garage_name' },
  { title: 'Заправщик', key: 'fueler_name' },
  { title: 'Позиций', key: 'issues_count', align: 'center', sortable: false },
  { title: 'Действия', key: 'actions', sortable: false, align: 'end' },
]

// Только сотрудники выбранного гаража с должностью «заправщик»
const availableFuelers = computed(() =>
  employees.value
    .filter(
      (e) =>
        e.garage === sheetForm.garage &&
        String(e.position || '').toLowerCase() === 'заправщик',
    )
    .map((e) => ({
      employee_id: e.employee_id,
      label: `${e.last_name} ${e.first_name} ${e.patronymic || ''}`.trim(),
    })),
)

// Только путевые листы автомобилей той же автобазы, что и гараж ведомости
const availableWaybills = computed(() => {
  if (!selectedSheet.value) return []
  return waybills.value
    .filter((w) => w.car_autobase_id === selectedSheet.value.autobase_id)
    .map((w) => ({
      waybill_id: w.waybill_id,
      label: `№ ${w.number} (${w.issue_date}) — ${w.car_display}`,
    }))
})

const sheetTotals = computed(() => {
  const issues = selectedSheet.value?.issues || []
  return issues.reduce(
    (acc, i) => {
      const l = Number(i.liters) || 0
      const kg = Number(i.kilograms) || 0
      const p = Number(i.price_per_liter) || 0
      acc.liters += l
      acc.kilograms += kg
      acc.cost += l * p
      return acc
    },
    { liters: 0, kilograms: 0, cost: 0 },
  )
})

function formatMoney(val) {
  return `${Number(val || 0).toFixed(2)} ₽`
}

async function loadSheets() {
  loading.value = true
  error.value = ''
  try {
    const params = garageFilter.value ? { garage: garageFilter.value } : {}
    const { data } = await api.get('/distribution-sheets/', { params })
    sheets.value = data
    if (selectedSheet.value) {
      selectedSheet.value =
        data.find((s) => s.sheet_id === selectedSheet.value.sheet_id) || null
    }
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось загрузить ведомости.')
  } finally {
    loading.value = false
  }
}

function openSheetDialog(item = null) {
  sheetForm.sheet_id = item ? item.sheet_id : null
  sheetForm.number = item ? item.number : ''
  sheetForm.date = item ? item.date : new Date().toISOString().slice(0, 10)
  if (item) {
    sheetForm.garage = item.garage
    sheetForm.fueler = item.fueler
  } else {
    // Если текущий пользователь — привязанный заправщик, подставляем его гараж и его самого
    sheetForm.garage = authState.user?.garage_id || garageFilter.value || null
    sheetForm.fueler =
      authState.user?.employee_position?.toLowerCase() === 'заправщик'
        ? authState.user.employee_id
        : null
  }
  sheetDialog.value = true
}

async function saveSheet() {
  saving.value = true
  error.value = ''
  try {
    const payload = {
      number: sheetForm.number,
      date: sheetForm.date,
      garage: sheetForm.garage,
      fueler: sheetForm.fueler,
    }
    if (sheetForm.sheet_id) {
      await api.patch(`/distribution-sheets/${sheetForm.sheet_id}/`, payload)
    } else {
      const { data } = await api.post('/distribution-sheets/', payload)
      selectedSheet.value = data
    }
    sheetDialog.value = false
    await loadSheets()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось сохранить ведомость.')
  } finally {
    saving.value = false
  }
}

async function deleteSheet(item) {
  if (!confirm(`Удалить ведомость № ${item.number}?`)) return
  error.value = ''
  try {
    await api.delete(`/distribution-sheets/${item.sheet_id}/`)
    if (selectedSheet.value?.sheet_id === item.sheet_id) {
      selectedSheet.value = null
    }
    await loadSheets()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось удалить ведомость.')
  }
}

function openIssueDialog(issue = null) {
  issueForm.issue_id = issue ? issue.issue_id : null
  issueForm.waybill = issue ? issue.waybill : null
  issueForm.fuel_type = issue ? issue.fuel_type : null
  issueForm.liters = issue ? issue.liters : ''
  issueForm.kilograms = issue ? issue.kilograms : ''
  issueForm.price_per_liter = issue ? issue.price_per_liter : ''
  issueDialog.value = true
}

function onFuelTypeSelected(fuelTypeId) {
  const ft = fuelTypes.value.find((f) => f.fuel_type_id === fuelTypeId)
  if (ft && !issueForm.issue_id) {
    issueForm.price_per_liter = ft.price_per_liter
  }
}

async function saveIssue() {
  if (!selectedSheet.value) return
  saving.value = true
  error.value = ''
  try {
    const payload = {
      sheet: selectedSheet.value.sheet_id,
      waybill: issueForm.waybill,
      fuel_type: issueForm.fuel_type,
      liters: issueForm.liters,
      kilograms: issueForm.kilograms,
      price_per_liter: issueForm.price_per_liter,
    }
    if (issueForm.issue_id) {
      await api.patch(`/fuel-issues/${issueForm.issue_id}/`, payload)
    } else {
      await api.post('/fuel-issues/', payload)
    }
    issueDialog.value = false
    await loadSheets()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось сохранить позицию выдачи.')
  } finally {
    saving.value = false
  }
}

async function deleteIssue(issue) {
  if (!confirm('Удалить эту позицию выдачи ГСМ?')) return
  error.value = ''
  try {
    await api.delete(`/fuel-issues/${issue.issue_id}/`)
    await loadSheets()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось удалить позицию выдачи.')
  }
}

function printSheet() {
  window.print()
}

onMounted(async () => {
  try {
    const [gRes, eRes, wRes, fRes] = await Promise.all([
      api.get('/garages/'),
      api.get('/employees/'),
      api.get('/waybills/'),
      api.get('/fuel-types/'),
    ])
    garages.value = gRes.data
    employees.value = eRes.data
    waybills.value = wRes.data
    fuelTypes.value = fRes.data
    await loadSheets()
  } catch (err) {
    error.value = extractApiError(err)
  }
})
</script>
