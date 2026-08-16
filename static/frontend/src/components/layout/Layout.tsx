/**
 * Layout Component
 * Console-style application layout with sidebar navigation
 */

import { useState } from 'react';
import {
  Moon,
  Sun,
  Layers,
  Settings,
  BarChart3,
  ScrollText,
} from 'lucide-react';
import { useTheme, useI18n } from '@/contexts';
import { ErrorBoundary } from '@/components/common/ErrorBoundary';
import { SettingsPage } from '@/components/settings/SettingsPage';
import { DashboardPage } from '@/components/dashboard/DashboardPage';
import { LogViewer } from '@/components/logs/LogViewer';
import styles from './Layout.module.css';

type MainView = 'dashboard' | 'settings' | 'logs';

const NAV_ITEMS: { key: MainView; labelKey: 'dashboard' | 'settings' | 'logs'; icon: typeof BarChart3 }[] = [
  { key: 'dashboard', labelKey: 'dashboard', icon: BarChart3 },
  { key: 'settings', labelKey: 'settings', icon: Settings },
  { key: 'logs', labelKey: 'logs', icon: ScrollText },
];

export function Layout() {
  const { theme, toggleTheme } = useTheme();
  const { t } = useI18n();
  const [mainView, setMainView] = useState<MainView>('dashboard');

  const pageTitle = t.layout[NAV_ITEMS.find((item) => item.key === mainView)!.labelKey];

  return (
    <div className={styles.layout}>
      {/* Left Sidebar - Navigation */}
      <nav className={styles.sidebar} role="navigation" aria-label={t.layout.navigation}>
        <div className={styles.sidebarBrand}>
          <Layers className={styles.logoIcon} size={22} aria-hidden="true" />
          <span className={styles.logoText}>{t.layout.appTitle}</span>
        </div>
        <div className={styles.sidebarNav}>
          {NAV_ITEMS.map(({ key, labelKey, icon: Icon }) => (
            <button
              key={key}
              className={`${styles.navItem} ${mainView === key ? styles.navActive : ''}`}
              onClick={() => setMainView(key)}
              aria-current={mainView === key ? 'page' : undefined}
            >
              <Icon size={18} aria-hidden="true" />
              <span>{t.layout[labelKey]}</span>
            </button>
          ))}
        </div>
      </nav>

      {/* Main Content */}
      <main className={styles.main} role="main">
        {/* Header */}
        <header className={styles.header} role="banner">
          <div className={styles.headerLeft}>
            <span className={styles.pageTitle}>{pageTitle}</span>
          </div>
          <div className={styles.headerRight}>
            <button
              className={styles.toggleButton}
              onClick={toggleTheme}
              aria-label={theme === 'dark' ? t.layout.switchToLight : t.layout.switchToDark}
            >
              {theme === 'dark' ? <Sun size={20} aria-hidden="true" /> : <Moon size={20} aria-hidden="true" />}
            </button>
          </div>
        </header>

        {/* Content Area */}
        <div className={styles.content}>
          {mainView === 'dashboard' ? (
            <div className={styles.pageArea}>
              <ErrorBoundary name={t.layout.dashboard}>
                <DashboardPage />
              </ErrorBoundary>
            </div>
          ) : mainView === 'settings' ? (
            <div className={styles.pageArea}>
              <ErrorBoundary name={t.layout.settings}>
                <SettingsPage />
              </ErrorBoundary>
            </div>
          ) : (
            <div className={styles.pageArea}>
              <ErrorBoundary name={t.layout.logs}>
                <LogViewer />
              </ErrorBoundary>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
