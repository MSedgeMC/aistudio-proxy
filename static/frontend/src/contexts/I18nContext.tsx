/**
 * Internationalization (i18n) Context
 */

import { createContext, useContext, type ReactNode } from 'react';
import { en } from '@/i18n/en';

export type Language = 'en';

// Use a looser type for the language file
type TranslationStrings = {
  common: {
    loading: string;
    save: string;
    cancel: string;
    delete: string;
    add: string;
    refresh: string;
    close: string;
    confirm: string;
    error: string;
    success: string;
    unknown: string;
    connected: string;
    disconnected: string;
    enabled: string;
    disabled: string;
    none: string;
    retry: string;
    test: string;
    activate: string;
    activated: string;
    remove: string;
  };
  layout: {
    appTitle: string;
    navigation: string;
    chat: string;
    settings: string;
    dashboard: string;
    modelSettings: string;
    logs: string;
    hideSettingsPanel: string;
    showSettingsPanel: string;
    hideLogsPanel: string;
    showLogsPanel: string;
    switchToLight: string;
    switchToDark: string;
  };
  chat: {
    startConversation: string;
    startDescription: string;
    placeholder: string;
    clearChat: string;
    stopGenerating: string;
    sendMessage: string;
    editMessage: string;
    regenerate: string;
    resend: string;
    thinking: string;
    thinkingProcess: string;
    thinkingInterrupted: string;
    totalTime: string;
    pausedResume: string;
    connecting: string;
    thinkingStatus: string;
    generating: string;
    regenerating: string;
    generatingReply: string;
    unknownError: string;
  };
  settingsPanel: {
    modelSelection: string;
    currentModel: string;
    refreshModelList: string;
    thinkingSettings: string;
    thinkingLevel: string;
    thinkingMode: string;
    alwaysOnThinking: string;
    enableThinking: string;
    limitBudget: string;
    limitBudgetDesc: string;
    thinkingBudget: string;
    noThinkingSupport: string;
    supportsLevels: string;
    unspecified: string;
    generationParams: string;
    temperature: string;
    maxTokens: string;
    topP: string;
    tools: string;
    googleSearch: string;
    googleSearchDesc: string;
    googleSearchUnsupported: string;
    systemPrompt: string;
    systemPromptPlaceholder: string;
  };
  settingsPage: {
    title: string;
    loading: string;
    port: string;
    status: string;
    uptime: string;
    apiKeys: string;
    apiKeysDesc: string;
    noApiKeys: string;
    enterNewKey: string;
    keyAdded: string;
    keyDeleted: string;
    addFailed: string;
    deleteFailed: string;
    confirmDelete: string;
    proxySettings: string;
    proxyDesc: string;
    enableBrowserProxy: string;
    enableBrowserProxyDesc: string;
    proxyAddress: string;
    testConnection: string;
    saveConfig: string;
    authManagement: string;
    authDesc: string;
    currentAuth: string;
    availableAuthFiles: string;
    noAuthFiles: string;
    activateAuth: string;
    removeAuth: string;
    portConfig: string;
    portDesc: string;
    restartWarning: string;
    fastapiPort: string;
    camoufoxPort: string;
    streamProxy: string;
    streamProxyPort: string;
    portRangeError: string;
  };
  logs: {
    waitingForLogs: string;
    connectingToServer: string;
    pauseStream: string;
    resumeStream: string;
    downloadLogs: string;
    clearLogs: string;
    pausedMessage: string;
  };
  dashboard: {
    title: string;
    usageOverview: string;
    totalRequests: string;
    totalTokens: string;
    streamingRequests: string;
    errorRate: string;
    successRate: string;
    quotaStatus: string;
    quotaStatusDesc: string;
    softLimit: string;
    hardLimit: string;
    quotaExceeded: string;
    rotationPending: string;
    activeProfile: string;
    profileUsage: string;
    profileCount: string;
    noQuotaData: string;
    modelsBreakdown: string;
    noModelData: string;
    requestsTimeline: string;
    noTimelineData: string;
    recentRequests: string;
    noRecentData: string;
    clearUsage: string;
    clearUsageConfirm: string;
    clearSuccess: string;
    clearFailed: string;
    loading: string;
    failed: string;
    tokens: string;
    requests: string;
    refresh: string;
    last24h: string;
    last7d: string;
    model: string;
    status: string;
    time: string;
    latency: string;
  };
  errors: {
    componentFailed: string;
    unknownError: string;
  };
  api: {
    requestFailed: string;
    networkError: string;
    cannotReadStream: string;
  };
};

interface I18nContextType {
  language: Language;
  setLanguage: (lang: Language) => void;
  t: TranslationStrings;
}

const I18nContext = createContext<I18nContextType | undefined>(undefined);

const translations: Record<Language, TranslationStrings> = {
  en: en as TranslationStrings,
};

export function I18nProvider({ children }: { children: ReactNode }) {
  const language: Language = 'en';

  const setLanguage = (_lang: Language) => {
    // English only
  };

  const value: I18nContextType = {
    language,
    setLanguage,
    t: translations[language],
  };

  return (
    <I18nContext.Provider value={value}>
      {children}
    </I18nContext.Provider>
  );
}

export function useI18n(): I18nContextType {
  const context = useContext(I18nContext);
  if (context === undefined) {
    throw new Error('useI18n must be used within an I18nProvider');
  }
  return context;
}
