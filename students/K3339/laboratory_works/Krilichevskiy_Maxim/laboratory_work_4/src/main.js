import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'
import '@mdi/font/css/materialdesignicons.css'
import 'vuetify/styles'

import App from './App.vue'
import router from './router'

const vuetify = createVuetify({
  components,
  directives,
  theme: {
    defaultTheme: 'light',
    themes: {
      light: {
        colors: {
          primary: '#1565C0',
          secondary: '#455A64',
          accent: '#00897B',
          error: '#C62828',
          success: '#2E7D32',
          warning: '#EF6C00',
        },
      },
    },
  },
})

createApp(App).use(router).use(vuetify).mount('#app')
