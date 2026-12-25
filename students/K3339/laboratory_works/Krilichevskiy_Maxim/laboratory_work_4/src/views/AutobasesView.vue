<template>
  <div>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4" closable @click:close="error = ''">
      {{ error }}
    </v-alert>

    <v-row>
      <!-- Левая колонка: список автобаз -->
      <v-col cols="12" :md="selectedBase ? 6 : 12">
        <v-card elevation="2">
          <v-card-title class="d-flex align-center justify-space-between flex-wrap ga-2">
            <span>Автобазы предприятия</span>
            <div class="d-flex ga-2">
              <v-btn color="secondary" variant="outlined" prepend-icon="mdi-garage" @click="openGarageDialog()">
                Добавить гараж
              </v-btn>
              <v-btn color="primary" prepend-icon="mdi-plus" @click="openBaseDialog()">
                Добавить автобазу
              </v-btn>
            </div>
          </v-card-title>

          <v-data-table
            :headers="baseHeaders"
            :items="autobases"
            :loading="loading"
            item-value="autobase_id"
            hover
            @click:row="(_, { item }) => selectAutobase(item.autobase_id)"
          >
            <template #item.actions="{ item }">
              <div class="d-flex flex-nowrap justify-end">
                <v-btn
                  icon="mdi-eye"
                  size="small"
                  variant="text"
                  color="primary"
                  title="Открыть карточку"
                  @click.stop="selectAutobase(item.autobase_id)"
                />
                <v-btn
                  icon="mdi-pencil"
                  size="small"
                  variant="text"
                  title="Редактировать"
                  @click.stop="openBaseDialog(item)"
                />
                <v-btn
                  icon="mdi-delete"
                  size="small"
                  variant="text"
                  color="error"
                  title="Удалить"
                  @click.stop="deleteAutobase(item)"
                />
              </div>
            </template>
          </v-data-table>
        </v-card>

        <!-- Таблица всех гаражей -->
        <v-card elevation="2" class="mt-4">
          <v-card-title>Все гаражи</v-card-title>
          <v-data-table
            :headers="garageHeaders"
            :items="garages"
            :loading="loading"
            item-value="garage_id"
          >
            <template #item.actions="{ item }">
              <div class="d-flex flex-nowrap justify-end">
                <v-btn
                  icon="mdi-pencil"
                  size="small"
                  variant="text"
                  @click="openGarageDialog(item)"
                />
                <v-btn
                  icon="mdi-delete"
                  size="small"
                  variant="text"
                  color="error"
                  @click="deleteGarage(item)"
                />
              </div>
            </template>
          </v-data-table>
        </v-card>
      </v-col>

      <!-- Правая колонка: карточка выбранной автобазы -->
      <v-col v-if="selectedBase" cols="12" md="6">
        <v-card elevation="2" :loading="loadingDetail">
          <v-card-title class="d-flex align-center justify-space-between">
            <div>
              <span class="text-h6">{{ selectedBase.name }}</span>
              <v-chip size="small" color="primary" class="ml-2">{{ selectedBase.code }}</v-chip>
            </div>
            <v-btn icon="mdi-close" variant="text" size="small" @click="selectedBase = null" />
          </v-card-title>
          <v-card-subtitle>{{ selectedBase.address }}</v-card-subtitle>

          <v-tabs v-model="detailTab" color="primary" class="mt-2">
            <v-tab value="garages">Гаражи ({{ selectedBase.garages.length }})</v-tab>
            <v-tab value="cars">Автомобили ({{ selectedBase.cars.length }})</v-tab>
            <v-tab value="drivers">Водители ({{ selectedBase.drivers.length }})</v-tab>
          </v-tabs>
          <v-divider />

          <v-window v-model="detailTab">
            <v-window-item value="garages">
              <v-list v-if="selectedBase.garages.length">
                <v-list-item
                  v-for="g in selectedBase.garages"
                  :key="g.garage_id"
                  :title="g.name"
                  :subtitle="g.address"
                  prepend-icon="mdi-garage"
                />
              </v-list>
              <div v-else class="pa-4 text-medium-emphasis">Гаражей пока нет.</div>
            </v-window-item>

            <v-window-item value="cars">
              <v-list v-if="selectedBase.cars.length">
                <v-list-item
                  v-for="c in selectedBase.cars"
                  :key="c.car_id"
                  :title="c.brand"
                  :subtitle="c.reg_number"
                  prepend-icon="mdi-truck"
                />
              </v-list>
              <div v-else class="pa-4 text-medium-emphasis">Автомобилей пока нет.</div>
            </v-window-item>

            <v-window-item value="drivers">
              <v-list v-if="selectedBase.drivers.length">
                <v-list-item
                  v-for="d in selectedBase.drivers"
                  :key="d.driver_id"
                  :title="`${d.last_name} ${d.first_name} ${d.patronymic || ''}`.trim()"
                  prepend-icon="mdi-account-hard-hat"
                />
              </v-list>
              <div v-else class="pa-4 text-medium-emphasis">Водителей пока нет.</div>
            </v-window-item>
          </v-window>
        </v-card>
      </v-col>
    </v-row>

    <!-- Диалог создания/редактирования автобазы -->
    <v-dialog v-model="baseDialog" max-width="500">
      <v-card>
        <v-card-title>{{ baseForm.autobase_id ? 'Редактировать автобазу' : 'Новая автобаза' }}</v-card-title>
        <v-card-text>
          <v-text-field v-model="baseForm.code" label="Код автобазы" variant="outlined" class="mb-2" required />
          <v-text-field v-model="baseForm.name" label="Название" variant="outlined" class="mb-2" required />
          <v-text-field v-model="baseForm.address" label="Адрес" variant="outlined" required />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="baseDialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="saveAutobase">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Диалог создания/редактирования гаража -->
    <v-dialog v-model="garageDialog" max-width="500">
      <v-card>
        <v-card-title>{{ garageForm.garage_id ? 'Редактировать гараж' : 'Новый гараж' }}</v-card-title>
        <v-card-text>
          <v-select
            v-model="garageForm.autobase"
            :items="autobases"
            item-title="name"
            item-value="autobase_id"
            label="Автобаза"
            variant="outlined"
            class="mb-2"
            required
          />
          <v-text-field v-model="garageForm.name" label="Название гаража" variant="outlined" class="mb-2" required />
          <v-text-field v-model="garageForm.address" label="Адрес" variant="outlined" required />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="garageDialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="saveGarage">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { api, extractApiError } from '@/api/client'

const autobases = ref([])
const garages = ref([])
const selectedBase = ref(null)
const detailTab = ref('garages')
const loading = ref(false)
const loadingDetail = ref(false)
const saving = ref(false)
const error = ref('')

const baseDialog = ref(false)
const baseForm = reactive({ autobase_id: null, code: '', name: '', address: '' })

const garageDialog = ref(false)
const garageForm = reactive({ garage_id: null, autobase: null, name: '', address: '' })

const baseHeaders = [
  { title: 'Код', key: 'code' },
  { title: 'Название', key: 'name' },
  { title: 'Адрес', key: 'address' },
  { title: 'Гаражи', key: 'garage_count', align: 'center' },
  { title: 'Авто', key: 'car_count', align: 'center' },
  { title: 'Водители', key: 'driver_count', align: 'center' },
  { title: 'Действия', key: 'actions', sortable: false, align: 'end' },
]

const garageHeaders = [
  { title: 'Название', key: 'name' },
  { title: 'Автобаза', key: 'autobase_name' },
  { title: 'Адрес', key: 'address' },
  { title: 'Действия', key: 'actions', sortable: false, align: 'end' },
]

async function loadAll() {
  loading.value = true
  error.value = ''
  try {
    const [basesRes, garagesRes] = await Promise.all([
      api.get('/autobases/'),
      api.get('/garages/'),
    ])
    autobases.value = basesRes.data
    garages.value = garagesRes.data
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось загрузить автобазы и гаражи.')
  } finally {
    loading.value = false
  }
}

async function selectAutobase(id) {
  loadingDetail.value = true
  error.value = ''
  try {
    const { data } = await api.get(`/autobases/${id}/`)
    selectedBase.value = data
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось загрузить карточку автобазы.')
  } finally {
    loadingDetail.value = false
  }
}

function openBaseDialog(item = null) {
  baseForm.autobase_id = item ? item.autobase_id : null
  baseForm.code = item ? item.code : ''
  baseForm.name = item ? item.name : ''
  baseForm.address = item ? item.address : ''
  baseDialog.value = true
}

async function saveAutobase() {
  saving.value = true
  error.value = ''
  try {
    const payload = { code: baseForm.code, name: baseForm.name, address: baseForm.address }
    if (baseForm.autobase_id) {
      await api.patch(`/autobases/${baseForm.autobase_id}/`, payload)
    } else {
      await api.post('/autobases/', payload)
    }
    baseDialog.value = false
    await loadAll()
    if (selectedBase.value && selectedBase.value.autobase_id === baseForm.autobase_id) {
      await selectAutobase(baseForm.autobase_id)
    }
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось сохранить автобазу.')
  } finally {
    saving.value = false
  }
}

async function deleteAutobase(item) {
  if (!confirm(`Удалить автобазу «${item.name}»?`)) return
  error.value = ''
  try {
    await api.delete(`/autobases/${item.autobase_id}/`)
    if (selectedBase.value?.autobase_id === item.autobase_id) {
      selectedBase.value = null
    }
    await loadAll()
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось удалить автобазу.')
  }
}

function openGarageDialog(item = null) {
  garageForm.garage_id = item ? item.garage_id : null
  garageForm.autobase = item ? item.autobase : selectedBase.value?.autobase_id || null
  garageForm.name = item ? item.name : ''
  garageForm.address = item ? item.address : ''
  garageDialog.value = true
}

async function saveGarage() {
  saving.value = true
  error.value = ''
  try {
    const payload = {
      autobase: garageForm.autobase,
      name: garageForm.name,
      address: garageForm.address,
    }
    if (garageForm.garage_id) {
      await api.patch(`/garages/${garageForm.garage_id}/`, payload)
    } else {
      await api.post('/garages/', payload)
    }
    garageDialog.value = false
    await loadAll()
    if (selectedBase.value) {
      await selectAutobase(selectedBase.value.autobase_id)
    }
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось сохранить гараж.')
  } finally {
    saving.value = false
  }
}

async function deleteGarage(item) {
  if (!confirm(`Удалить гараж «${item.name}»?`)) return
  error.value = ''
  try {
    await api.delete(`/garages/${item.garage_id}/`)
    await loadAll()
    if (selectedBase.value) {
      await selectAutobase(selectedBase.value.autobase_id)
    }
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось удалить гараж.')
  }
}

onMounted(loadAll)
</script>
