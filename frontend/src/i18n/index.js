import { createI18n } from 'vue-i18n'
import en from './en.json'
import sw from './sw.json'

const STORED = typeof localStorage !== 'undefined' ? localStorage.getItem('hy_lang') : null
const browser = typeof navigator !== 'undefined' ? (navigator.language || 'en').slice(0, 2) : 'en'
const initial = STORED || (browser === 'sw' ? 'sw' : 'en')

export default createI18n({
  legacy: false,
  globalInjection: true,
  locale: initial,
  fallbackLocale: 'en',
  messages: { en, sw },
})
