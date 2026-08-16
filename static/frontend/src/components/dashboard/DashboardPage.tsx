/**
 * Dashboard Page Component
 * Usage analytics charts and real-time quota meter
 */

import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  RefreshCw,
  BarChart3,
  Loader2,
  AlertTriangle,
  Activity,
  Gauge,
  Trash2,
  Layers,
  Clock,
  Zap,
  CheckCircle2,
  XCircle,
  Cpu,
} from 'lucide-react';
import { useI18n } from '@/contexts';
import {
  clearUsageData,
  fetchQuotaStatus,
  fetchRecentRequests,
  fetchUsageByModel,
  fetchUsageSummary,
  fetchUsageTimeline,
} from '@/api/client';
import type { QuotaStatus, RecentRequest, UsageTimeline } from '@/types';
import styles from './DashboardPage.module.css';

const TIMELINE_HOURS = 24;
const BUCKET_MINUTES = 60;
const DAYS = 7;

function formatNumber(value: number): string {
  return value.toLocaleString('en-US');
}

function formatTokens(value: number): string {
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(2)}M`;
  if (value >= 1_000) return `${(value / 1_000).toFixed(1)}K`;
  return formatNumber(value);
}

function formatDateTime(timestamp: number): string {
  const date = new Date(timestamp * 1000);
  return date.toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

function QuotaBar({
  used,
  limit,
  softLimit,
  label,
}: {
  used: number;
  limit: number;
  softLimit: number;
  label: string;
}) {
  const percent = limit > 0 ? Math.min((used / limit) * 100, 100) : 0;
  const softPercent = limit > 0 ? Math.min((softLimit / limit) * 100, 100) : 0;
  const warn = percent >= 90;

  return (
    <div className={styles.quotaRow}>
      <div className={styles.quotaLabelRow}>
        <span className={styles.quotaLabel}>{label}</span>
        <span className={styles.quotaValue}>
          {formatTokens(used)} / {formatTokens(limit)} tokens ({percent.toFixed(1)}%)
        </span>
      </div>
      <div className={styles.quotaBar} role="progressbar" aria-valuenow={percent} aria-valuemin={0} aria-valuemax={100}>
        <div
          className={`${styles.quotaFill} ${warn ? styles.quotaWarn : ''}`}
          style={{ width: `${percent}%` }}
        />
        {softLimit > 0 && (
          <div className={styles.quotaSoftMarker} style={{ left: `${softPercent}%` }} title={`Soft limit: ${formatTokens(softLimit)}`} />
        )}
      </div>
    </div>
  );
}

function TimelineChart({ timeline }: { timeline: UsageTimeline }) {
  const max = Math.max(...timeline.buckets.map((b) => b.requests), 1);
  return (
    <div className={styles.timelineChart}>
      {timeline.buckets.map((bucket, index) => {
        const height = Math.max((bucket.requests / max) * 100, bucket.requests > 0 ? 4 : 0);
        const time = new Date();
        time.setHours(time.getHours() - (timeline.buckets.length - 1 - index));
        return (
          <div
            key={bucket.bucket_index}
            className={styles.timelineBar}
            title={`${time.toLocaleTimeString('en-US', { hour: '2-digit' })} - ${bucket.requests} ${bucket.requests === 1 ? 'request' : 'requests'}`}
          >
            <div className={styles.timelineFill} style={{ height: `${height}%` }} />
            {index % 4 === 0 && (
              <span className={styles.timelineLabel}>
                {time.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })}
              </span>
            )}
          </div>
        );
      })}
    </div>
  );
}

function KpiCard({
  icon: Icon,
  label,
  value,
  tone = 'default',
}: {
  icon: typeof Activity;
  label: string;
  value: string;
  tone?: 'default' | 'success' | 'error' | 'accent';
}) {
  return (
    <div className={`${styles.kpiCard} ${styles[`kpiTone${tone.charAt(0).toUpperCase()}${tone.slice(1)}`]}`}>
      <div className={styles.kpiIcon}>
        <Icon size={22} aria-hidden="true" />
      </div>
      <div className={styles.kpiText}>
        <span className={styles.kpiLabel}>{label}</span>
        <span className={styles.kpiValue}>{value}</span>
      </div>
    </div>
  );
}

export function DashboardPage() {
  const { t } = useI18n();
  const [clearing, setClearing] = useState(false);
  const [clearMessage, setClearMessage] = useState<{
    type: 'success' | 'error';
    text: string;
  } | null>(null);

  const summaryQuery = useQuery({
    queryKey: ['usage-summary', TIMELINE_HOURS],
    queryFn: () => fetchUsageSummary(TIMELINE_HOURS),
    refetchInterval: 30_000,
  });

  const modelsQuery = useQuery({
    queryKey: ['usage-models', DAYS],
    queryFn: () => fetchUsageByModel(DAYS),
    refetchInterval: 60_000,
  });

  const timelineQuery = useQuery({
    queryKey: ['usage-timeline', TIMELINE_HOURS, BUCKET_MINUTES],
    queryFn: () => fetchUsageTimeline(TIMELINE_HOURS, BUCKET_MINUTES),
    refetchInterval: 30_000,
  });

  const recentQuery = useQuery({
    queryKey: ['usage-recent'],
    queryFn: () => fetchRecentRequests(20),
    refetchInterval: 30_000,
  });

  const quotaQuery = useQuery({
    queryKey: ['quota-status'],
    queryFn: fetchQuotaStatus,
    refetchInterval: 15_000,
  });

  const loading =
    summaryQuery.isLoading ||
    modelsQuery.isLoading ||
    timelineQuery.isLoading ||
    quotaQuery.isLoading;

  const failed =
    summaryQuery.isError ||
    modelsQuery.isError ||
    timelineQuery.isError ||
    quotaQuery.isError;

  const refreshAll = () => {
    summaryQuery.refetch();
    modelsQuery.refetch();
    timelineQuery.refetch();
    recentQuery.refetch();
    quotaQuery.refetch();
  };

  const handleClear = async () => {
    if (!window.confirm(t.dashboard.clearUsageConfirm)) return;
    setClearing(true);
    setClearMessage(null);
    try {
      await clearUsageData();
      setClearMessage({ type: 'success', text: t.dashboard.clearSuccess });
      refreshAll();
    } catch {
      setClearMessage({ type: 'error', text: t.dashboard.clearFailed });
    } finally {
      setClearing(false);
    }
  };

  const quota = quotaQuery.data as QuotaStatus | undefined;
  const recent = recentQuery.data?.recent as RecentRequest[] | undefined;
  const summary = summaryQuery.data;
  const successRate =
    summary && summary.total_requests > 0
      ? ((summary.total_requests - summary.errors) / summary.total_requests) * 100
      : 0;

  return (
    <div className={styles.dashboardPage}>
      <div className={styles.pageHeader}>
        <div className={styles.pageTitle}>
          <BarChart3 size={20} aria-hidden="true" />
          <span>{t.dashboard.title}</span>
        </div>
        <div className={styles.headerActions}>
          <button className={styles.refreshButton} onClick={refreshAll} aria-label={t.dashboard.refresh}>
            <RefreshCw size={16} aria-hidden="true" />
          </button>
          <button
            className={styles.clearButton}
            onClick={handleClear}
            disabled={clearing}
            aria-label={t.dashboard.clearUsage}
          >
            {clearing ? <Loader2 size={14} className={styles.spinning} /> : <Trash2 size={14} />}
            {t.dashboard.clearUsage}
          </button>
        </div>
      </div>

      {clearMessage && (
        <div className={`${styles.message} ${styles[clearMessage.type]}`}>{clearMessage.text}</div>
      )}

      {loading && (
        <div className={styles.loading}>
          <Loader2 size={18} className={styles.spinning} />
          {t.dashboard.loading}
        </div>
      )}

      {failed && !loading && (
        <div className={`${styles.message} ${styles.error}`}>
          <AlertTriangle size={16} />
          {t.dashboard.failed}
        </div>
      )}

      {!loading && !failed && (
        <>
          {/* KPI Cards */}
          <section className={styles.kpiGrid}>
            <KpiCard
              icon={Activity}
              label={t.dashboard.totalRequests}
              value={summary ? formatNumber(summary.total_requests) : '-'}
              tone="accent"
            />
            <KpiCard
              icon={Zap}
              label={t.dashboard.totalTokens}
              value={summary ? formatTokens(summary.total_tokens) : '-'}
            />
            <KpiCard
              icon={Cpu}
              label={t.dashboard.streamingRequests}
              value={summary ? formatNumber(summary.streaming_requests) : '-'}
            />
            <KpiCard
              icon={CheckCircle2}
              label={t.dashboard.successRate}
              value={summary ? `${successRate.toFixed(1)}%` : '-'}
              tone="success"
            />
            <KpiCard
              icon={XCircle}
              label={t.dashboard.errorRate}
              value={summary ? `${(summary.error_rate * 100).toFixed(1)}%` : '-'}
              tone="error"
            />
            <KpiCard
              icon={Gauge}
              label={t.dashboard.activeProfile}
              value={quota?.active_profile ?? '-'}
            />
          </section>

          {/* Quota Meter + Overview Row */}
          <div className={styles.panelRow}>
            <section className={styles.section}>
              <div className={styles.sectionTitle}>
                <Gauge size={18} aria-hidden="true" />
                {t.dashboard.quotaStatus}
              </div>

              {quota && (
                <>
                  <div className={styles.quotaChips}>
                    {quota.active_profile && (
                      <span className={styles.chip}>
                        <Layers size={12} aria-hidden="true" />
                        {t.dashboard.activeProfile}: {quota.active_profile}
                      </span>
                    )}
                    <span className={styles.chip}>
                      <Clock size={12} aria-hidden="true" />
                      {t.dashboard.profileCount}: {quota.profile_count}
                    </span>
                    {quota.quota_exceeded && (
                      <span className={`${styles.chip} ${styles.chipError}`}>
                        <AlertTriangle size={12} aria-hidden="true" />
                        {t.dashboard.quotaExceeded}
                      </span>
                    )}
                    {quota.needs_rotation && (
                      <span className={`${styles.chip} ${styles.chipWarn}`}>
                        <RefreshCw size={12} aria-hidden="true" />
                        {t.dashboard.rotationPending}
                      </span>
                    )}
                  </div>

                  {quota.models.length > 0 ? (
                    <div className={styles.quotaList}>
                      {quota.models.map((model) => (
                        <QuotaBar
                          key={model.model}
                          label={model.model}
                          used={model.used_tokens}
                          limit={model.limit_tokens}
                          softLimit={quota.soft_limit_tokens}
                        />
                      ))}
                    </div>
                  ) : (
                    <div className={styles.emptyState}>{t.dashboard.noQuotaData}</div>
                  )}
                </>
              )}
            </section>

            {/* Models Breakdown */}
            <section className={styles.section}>
              <div className={styles.sectionTitle}>
                <BarChart3 size={18} aria-hidden="true" />
                {t.dashboard.modelsBreakdown}
                <span className={styles.sectionDesc}>{t.dashboard.last7d}</span>
              </div>
              {modelsQuery.data && modelsQuery.data.models.length > 0 ? (
                <div className={styles.modelTable}>
                  {modelsQuery.data.models.map((model) => {
                    const max = Math.max(
                      ...modelsQuery.data!.models.map((m) => m.total_tokens),
                      1
                    );
                    const width = (model.total_tokens / max) * 100;
                    return (
                      <div key={model.model} className={styles.modelRow}>
                        <span className={styles.modelName} title={model.model}>
                          {model.model}
                        </span>
                        <div className={styles.modelBarTrack}>
                          <div className={styles.modelBarFill} style={{ width: `${width}%` }} />
                        </div>
                        <span className={styles.modelTokens}>
                          {formatTokens(model.total_tokens)} {t.dashboard.tokens}
                          <span className={styles.modelReqCount}>
                            {formatNumber(model.requests)} {t.dashboard.requests}
                          </span>
                        </span>
                      </div>
                    );
                  })}
                </div>
              ) : (
                <div className={styles.emptyState}>{t.dashboard.noModelData}</div>
              )}
            </section>
          </div>

          {/* Timeline */}
          <section className={styles.section}>
            <div className={styles.sectionTitle}>
              <Zap size={18} aria-hidden="true" />
              {t.dashboard.requestsTimeline}
              <span className={styles.sectionDesc}>{t.dashboard.last24h}</span>
            </div>
            {timelineQuery.data && timelineQuery.data.buckets.some((b) => b.requests > 0) ? (
              <TimelineChart timeline={timelineQuery.data} />
            ) : (
              <div className={styles.emptyState}>{t.dashboard.noTimelineData}</div>
            )}
          </section>

          {/* Recent Requests */}
          <section className={styles.section}>
            <div className={styles.sectionTitle}>{t.dashboard.recentRequests}</div>
            {recent && recent.length > 0 ? (
              <div className={styles.recentTable}>
                <div className={styles.recentHeader}>
                  <span>{t.dashboard.time}</span>
                  <span>{t.dashboard.model}</span>
                  <span>{t.dashboard.tokens}</span>
                  <span>{t.dashboard.latency}</span>
                  <span>{t.dashboard.status}</span>
                </div>
                {recent.map((req) => (
                  <div key={req.id} className={styles.recentRow}>
                    <span className={styles.recentTime}>{formatDateTime(req.timestamp)}</span>
                    <span className={styles.recentModel} title={req.model ?? undefined}>
                      {req.model ?? '-'}
                    </span>
                    <span>{formatNumber(req.total_tokens)}</span>
                    <span>{req.latency_ms != null ? `${req.latency_ms}ms` : '-'}</span>
                    <span className={req.status === 'success' ? styles.statusOk : styles.statusErr}>
                      {req.status}
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <div className={styles.emptyState}>{t.dashboard.noRecentData}</div>
            )}
          </section>
        </>
      )}
    </div>
  );
}
