<template>
  <div>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4 no-print" closable @click:close="error = ''">
      {{ error }}
    </v-alert>

    <!-- Панель выбора периода -->
    <v-card elevation="2" class="mb-4 no-print">
      <v-card-title>Сводный отчёт о выдаче ГСМ</v-card-title>
      <v-card-text>
        <v-row align="center">
          <v-col cols="12" sm="4" md="3">
            <v-text-field
              v-model="startDate"
              label="Дата начала"
              type="date"
              variant="outlined"
              density="compact"
              hide-details
            />
          </v-col>
          <v-col cols="12" sm="4" md="3">
            <v-text-field
              v-model="endDate"
              label="Дата окончания"
              type="date"
              variant="outlined"
              density="compact"
              hide-details
            />
          </v-col>
          <v-col cols="12" sm="auto" class="d-flex flex-wrap ga-2 align-center">
            <v-btn color="primary" :loading="loading" prepend-icon="mdi-file-chart" @click="loadReport">
              Сформировать отчёт
            </v-btn>
            <v-btn
              v-if="report"
              color="success"
              variant="tonal"
              prepend-icon="mdi-file-pdf-box"
              @click="downloadPdf"
            >
              Скачать PDF
            </v-btn>
            <v-btn
              v-if="report"
              color="secondary"
              variant="outlined"
              prepend-icon="mdi-printer"
              @click="printReport"
            >
              Печать
            </v-btn>
            <span v-if="lastUpdated" class="text-caption text-medium-emphasis ml-2">
              Обновлено в {{ lastUpdated }}
            </span>
          </v-col>
        </v-row>
      </v-card-text>
    </v-card>

    <!-- Тело отчёта -->
    <div v-if="report">
      <h2 class="text-h6 mb-3">
        Отчёт по выдаче ГСМ за период с {{ startDate }} по {{ endDate }}
      </h2>

      <!-- Итоги по предприятию -->
      <v-row class="mb-4">
        <v-col cols="12" sm="4">
          <v-card elevation="2" color="primary" variant="tonal" class="h-100">
            <v-card-text>
              <div class="text-caption">Итого по предприятию (литры)</div>
              <div class="text-h5 font-weight-bold">{{ formatNum(report.enterprise_totals.total_liters) }} л</div>
            </v-card-text>
          </v-card>
        </v-col>
        <v-col cols="12" sm="4">
          <v-card elevation="2" color="secondary" variant="tonal" class="h-100">
            <v-card-text>
              <div class="text-caption">Итого по предприятию (килограммы)</div>
              <div class="text-h5 font-weight-bold">{{ formatNum(report.enterprise_totals.total_kilograms) }} кг</div>
            </v-card-text>
          </v-card>
        </v-col>
        <v-col cols="12" sm="4">
          <v-card elevation="2" color="success" variant="tonal" class="h-100">
            <v-card-text>
              <div class="text-caption">Общая стоимость ГСМ</div>
              <div class="text-h5 font-weight-bold">{{ formatNum(report.enterprise_totals.total_cost) }} ₽</div>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>

      <v-alert v-if="!groupedByAutobase.length" type="info" variant="tonal">
        За выбранный период раздаточных ведомостей не найдено.
      </v-alert>

      <!-- Карточка по каждой автобазе -->
      <v-card
        v-for="group in groupedByAutobase"
        :key="group.code"
        elevation="2"
        class="mb-4"
      >
        <v-card-title class="bg-grey-lighten-3 d-flex justify-space-between align-center flex-wrap">
          <span>Автобаза: {{ group.code }}</span>
          <span class="text-body-2">
            Итого: <strong>{{ formatNum(group.totals.total_liters) }} л</strong> ·
            <strong>{{ formatNum(group.totals.total_kilograms) }} кг</strong> ·
            <strong>{{ formatNum(group.totals.total_cost) }} ₽</strong>
          </span>
        </v-card-title>

        <v-card-text class="pt-4">
          <div class="text-subtitle-2 mb-2">Ведомости автобазы</div>
          <v-table density="compact" class="mb-4">
            <thead>
              <tr>
                <th>Номер ведомости</th>
                <th>Дата</th>
                <th class="text-center">Автомобилей</th>
                <th>Отпуск по видам ГСМ</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="sheet in group.sheets" :key="sheet.number">
                <td class="font-weight-medium">{{ sheet.number }}</td>
                <td>{{ sheet.date }}</td>
                <td class="text-center">{{ sheet.car_count }}</td>
                <td>
                  <div v-if="sheet.fuelRows.length">
                    <div v-for="row in sheet.fuelRows" :key="row.fuel_type">
                      {{ row.fuel_type }}: {{ formatNum(row.total_liters) }} л /
                      {{ formatNum(row.total_kilograms) }} кг —
                      <strong>{{ formatNum(row.total_cost) }} ₽</strong>
                    </div>
                  </div>
                  <span v-else class="text-medium-emphasis">Нет позиций</span>
                </td>
              </tr>
            </tbody>
          </v-table>

          <div class="text-subtitle-2 mb-2">Итоги по видам ГСМ автобазы {{ group.code }}</div>
          <v-table density="compact">
            <thead>
              <tr>
                <th>Вид ГСМ</th>
                <th class="text-right">Литры</th>
                <th class="text-right">Килограммы</th>
                <th class="text-right">Стоимость</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in group.fuelByAutobase" :key="row.fuel_type">
                <td>{{ row.fuel_type }}</td>
                <td class="text-right">{{ formatNum(row.total_liters) }}</td>
                <td class="text-right">{{ formatNum(row.total_kilograms) }}</td>
                <td class="text-right">{{ formatNum(row.total_cost) }} ₽</td>
              </tr>
              <tr v-if="!group.fuelByAutobase.length">
                <td colspan="4" class="text-center text-medium-emphasis">Нет выдач ГСМ</td>
              </tr>
            </tbody>
            <tfoot>
              <tr class="font-weight-bold">
                <td>Итого по автобазе {{ group.code }}</td>
                <td class="text-right">{{ formatNum(group.totals.total_liters) }}</td>
                <td class="text-right">{{ formatNum(group.totals.total_kilograms) }}</td>
                <td class="text-right">{{ formatNum(group.totals.total_cost) }} ₽</td>
              </tr>
            </tfoot>
          </v-table>
        </v-card-text>
      </v-card>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import pdfMake from 'pdfmake/build/pdfmake'
import pdfFonts from 'pdfmake/build/vfs_fonts'
import { api, extractApiError } from '@/api/client'

pdfMake.addVirtualFileSystem(pdfFonts)

const today = new Date().toISOString().slice(0, 10)
const startDate = ref(`${today.slice(0, 4)}-01-01`)
const endDate = ref(today)

const report = ref(null)
const loading = ref(false)
const error = ref('')
const lastUpdated = ref('')

function formatNum(val) {
  return Number(val || 0).toFixed(2)
}

const groupedByAutobase = computed(() => {
  if (!report.value) return []
  const codes = new Set()
  report.value.sheets.forEach((s) => codes.add(s.autobase_code))
  report.value.autobase_totals.forEach((t) => codes.add(t.autobase_code))

  return Array.from(codes)
    .sort()
    .map((code) => {
      const sheets = report.value.sheets
        .filter((s) => s.autobase_code === code)
        .map((s) => ({
          ...s,
          fuelRows: report.value.fuel_by_sheet.filter(
            (f) => f.autobase_code === code && f.sheet_number === s.number,
          ),
        }))
      const fuelByAutobase = report.value.fuel_by_autobase.filter(
        (f) => f.autobase_code === code,
      )
      const totals = report.value.autobase_totals.find((t) => t.autobase_code === code) || {
        total_liters: 0,
        total_kilograms: 0,
        total_cost: 0,
      }
      return { code, sheets, fuelByAutobase, totals }
    })
})

async function loadReport() {
  loading.value = true
  error.value = ''
  try {
    const { data } = await api.get('/reports/fuel-distribution/', {
      params: { start_date: startDate.value, end_date: endDate.value },
    })
    report.value = data
    lastUpdated.value = new Date().toLocaleTimeString('ru-RU')
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось сформировать отчёт.')
  } finally {
    loading.value = false
  }
}

function downloadPdf() {
  if (!report.value) return

  const content = [
    { text: 'Сводный отчёт о выдаче ГСМ', style: 'title' },
    {
      text: `Период: с ${startDate.value} по ${endDate.value}`,
      style: 'subtitle',
      margin: [0, 0, 0, 12],
    },
    {
      table: {
        widths: ['*', '*', '*'],
        body: [
          [
            { text: 'Итого литров', style: 'tableHeader' },
            { text: 'Итого килограммов', style: 'tableHeader' },
            { text: 'Общая стоимость', style: 'tableHeader' },
          ],
          [
            { text: `${formatNum(report.value.enterprise_totals.total_liters)} л`, bold: true },
            { text: `${formatNum(report.value.enterprise_totals.total_kilograms)} кг`, bold: true },
            { text: `${formatNum(report.value.enterprise_totals.total_cost)} ₽`, bold: true },
          ],
        ],
      },
      layout: 'lightHorizontalLines',
      margin: [0, 0, 0, 16],
    },
  ]

  for (const group of groupedByAutobase.value) {
    content.push({
      text: `Автобаза: ${group.code}`,
      style: 'sectionHeader',
      margin: [0, 8, 0, 6],
    })

    const sheetRows = [
      [
        { text: 'Ведомость', style: 'tableHeader' },
        { text: 'Дата', style: 'tableHeader' },
        { text: 'Авто', style: 'tableHeader', alignment: 'center' },
        { text: 'Отпуск по видам ГСМ', style: 'tableHeader' },
      ],
    ]

    for (const sheet of group.sheets) {
      const fuelText = sheet.fuelRows.length
        ? sheet.fuelRows
            .map(
              (r) =>
                `${r.fuel_type}: ${formatNum(r.total_liters)} л / ${formatNum(r.total_kilograms)} кг — ${formatNum(r.total_cost)} ₽`,
            )
            .join('\n')
        : 'Нет позиций'
      sheetRows.push([
        sheet.number,
        sheet.date,
        { text: String(sheet.car_count), alignment: 'center' },
        fuelText,
      ])
    }

    content.push({
      table: {
        headerRows: 1,
        widths: ['auto', 'auto', 'auto', '*'],
        body: sheetRows,
      },
      layout: 'lightHorizontalLines',
      margin: [0, 0, 0, 8],
    })

    const fuelRows = [
      [
        { text: 'Вид ГСМ', style: 'tableHeader' },
        { text: 'Литры', style: 'tableHeader', alignment: 'right' },
        { text: 'Килограммы', style: 'tableHeader', alignment: 'right' },
        { text: 'Стоимость', style: 'tableHeader', alignment: 'right' },
      ],
    ]

    for (const row of group.fuelByAutobase) {
      fuelRows.push([
        row.fuel_type,
        { text: formatNum(row.total_liters), alignment: 'right' },
        { text: formatNum(row.total_kilograms), alignment: 'right' },
        { text: `${formatNum(row.total_cost)} ₽`, alignment: 'right' },
      ])
    }

    fuelRows.push([
      { text: `Итого по автобазе ${group.code}`, bold: true },
      { text: formatNum(group.totals.total_liters), bold: true, alignment: 'right' },
      { text: formatNum(group.totals.total_kilograms), bold: true, alignment: 'right' },
      { text: `${formatNum(group.totals.total_cost)} ₽`, bold: true, alignment: 'right' },
    ])

    content.push({
      table: {
        headerRows: 1,
        widths: ['*', 'auto', 'auto', 'auto'],
        body: fuelRows,
      },
      layout: 'lightHorizontalLines',
      margin: [0, 0, 0, 14],
    })
  }

  const docDefinition = {
    content,
    defaultStyle: { font: 'Roboto', fontSize: 10 },
    styles: {
      title: { fontSize: 16, bold: true, margin: [0, 0, 0, 4] },
      subtitle: { fontSize: 11, color: '#555555' },
      sectionHeader: { fontSize: 13, bold: true, color: '#1565C0' },
      tableHeader: { bold: true, fillColor: '#EEEEEE' },
    },
  }

  pdfMake
    .createPdf(docDefinition)
    .download(`fuel-report_${startDate.value}_${endDate.value}.pdf`)
}

function printReport() {
  window.print()
}

onMounted(loadReport)
</script>
