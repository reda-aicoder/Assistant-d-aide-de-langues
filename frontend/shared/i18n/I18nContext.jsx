import { createContext, useContext, useEffect, useState } from 'react'
import { languages, translate } from "@shared/i18n/message.js";

const I18nContext = createContext(null)

export function I18nProvider({ children }) {
  const [locale, setLocale] = useState(() => {
    const saved = localStorage.getItem('ui-language')
    return languages.includes(saved) ? saved : 'fr'
  })

  useEffect(() => {
    localStorage.setItem('ui-language', locale)
    document.documentElement.lang = locale
    document.documentElement.dir = locale === 'ar' ? 'rtl' : 'ltr'
  }, [locale])

  const t = (key, variables) => translate(locale, key, variables)

  return (
    <I18nContext.Provider value={{ locale, setLocale, t }}>
      {children}
    </I18nContext.Provider>
  )
}

export function useI18n() {
  const context = useContext(I18nContext)
  if (!context) throw new Error('useI18n must be inside I18nProvider')
  return context
}

export function LanguageSelector() {
  const { locale, setLocale, t } = useI18n()

  return (
    <label className="flex items-center gap-3 text-sm">
      <span className="sr-only">{t('language')}</span>
      <select
        aria-label={t('language')}
        className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-slate-700 transition-colors hover:border-[#203B63] hover:bg-[#203B63] hover:text-white focus:border-[#203B63] focus:ring-2 focus:ring-[#203B63]/20"
        onChange={(event) => setLocale(event.target.value)}
        value={locale}
      >
        <option value="ar">{t('langAr')}</option>
        <option value="fr">{t('langFr')}</option>
        <option value="en">{t('langEn')}</option>
      </select>
    </label>
  )
}