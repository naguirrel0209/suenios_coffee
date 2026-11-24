import React, {createContext, useContext, useEffect, useMemo, useState} from 'react';

const LanguageContext = createContext(null);

export function LanguageProvider({children}) {
  const [language, setLanguage] = useState(() => {
    if (typeof window === 'undefined') return 'es';
    try {return localStorage.getItem('suenos-language') === 'en' ? 'en' : 'es';}
    catch {return 'es';}
  });
  useEffect(() => {
    document.documentElement.lang = language;
    try {localStorage.setItem('suenos-language', language);} catch { /* Storage can be disabled. */ }
  }, [language]);
  const value = useMemo(() => ({language, setLanguage, t: (es, en) => language === 'es' ? es : en}), [language]);
  return <LanguageContext.Provider value={value}>{children}</LanguageContext.Provider>;
}

export function useI18n() {return useContext(LanguageContext);}
