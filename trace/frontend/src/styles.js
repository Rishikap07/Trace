import { COLORS } from './data';

export const styles = {
  container: {
    minHeight: '100vh',
    background: COLORS.bg,
    color: COLORS.text,
    fontFamily: "'Inter', -apple-system, sans-serif",
    padding: '16px',
    boxSizing: 'border-box',
    display: 'flex',
    flexDirection: 'column',
    gap: '20px'
  },
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: '0 8px'
  },
  logoSection: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px'
  },
  logoText: {
    fontSize: '20px',
    fontWeight: 'bold',
    letterSpacing: '-0.5px'
  },
  versionBadge: {
    background: '#1e293b',
    color: '#94a3b8',
    padding: '2px 8px',
    borderRadius: '4px',
    fontSize: '10px',
    fontWeight: 'bold'
  },
  classificationBadge: {
    display: 'flex',
    alignItems: 'center',
    gap: '6px',
    background: 'rgba(255, 193, 7, 0.1)',
    color: COLORS.yellow,
    padding: '4px 10px',
    borderRadius: '20px',
    fontSize: '11px',
    fontWeight: '600'
  },
  statusSection: {
    display: 'flex',
    gap: '20px',
    alignItems: 'center'
  },
  liveIndicator: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    fontSize: '12px',
    fontWeight: '600',
    color: COLORS.success
  },
  refreshButton: {
    background: COLORS.yellow,
    color: '#000',
    border: 'none',
    padding: '8px 16px',
    borderRadius: '6px',
    fontWeight: 'bold',
    cursor: 'pointer',
    fontSize: '13px',
    display: 'flex',
    alignItems: 'center',
    gap: '6px'
  },
  nav: {
    display: 'flex',
    gap: '12px',
    padding: '0 8px',
    alignItems: 'center',
    fontSize: '13px',
    color: COLORS.muted
  },
  navItem: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    cursor: 'pointer',
    padding: '4px 8px',
    borderRadius: '4px',
    transition: 'all 0.2s'
  },
  navActive: {
    color: COLORS.text,
    background: 'rgba(255,255,255,0.05)'
  },
  kpiGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(4, 1fr)',
    gap: '16px'
  },
  kpiCard: {
    background: COLORS.card,
    border: `1px solid ${COLORS.border}`,
    borderRadius: '12px',
    padding: '20px',
    position: 'relative',
    overflow: 'hidden'
  },
  kpiIcon: {
    position: 'absolute',
    top: '20px',
    right: '20px',
    color: COLORS.muted,
    opacity: 0.5
  },
  mainGrid: {
    display: 'grid',
    gridTemplateColumns: '1.2fr 1fr 1fr',
    gap: '16px',
  },
  chartBox: {
    background: COLORS.card,
    border: `1px solid ${COLORS.border}`,
    borderRadius: '12px',
    padding: '20px',
    display: 'flex',
    flexDirection: 'column',
    position: 'relative'
  },
  mlIntelligence: {
    background: COLORS.card,
    border: `1px solid ${COLORS.border}`,
    borderRadius: '12px',
    marginTop: '16px',
    overflow: 'hidden'
  },
  tabHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: '16px 20px',
    borderBottom: `1px solid ${COLORS.border}`
  },
  tabList: {
    display: 'flex',
    gap: '24px',
    padding: '0 20px'
  },
  tab: {
    padding: '12px 0',
    fontSize: '12px',
    fontWeight: '600',
    color: COLORS.muted,
    cursor: 'pointer',
    position: 'relative'
  },
  tabActive: {
    color: COLORS.yellow,
    borderBottom: `2px solid ${COLORS.yellow}`
  },
  historySection: {
    marginTop: '16px'
  },
  historyHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '12px',
    padding: '0 8px'
  },
  buildHistoryList: {
    display: 'flex',
    flexDirection: 'column',
    gap: '8px'
  },
  buildRow: {
    background: 'rgba(17, 24, 39, 0.6)',
    border: `1px solid ${COLORS.border}`,
    borderRadius: '8px',
    padding: '12px 16px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    transition: 'all 0.2s',
    cursor: 'pointer'
  },
  loadingOverlay: {
    position: 'fixed',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    background: COLORS.bg,
    display: 'flex',
    flexDirection: 'column',
    justifyContent: 'center',
    alignItems: 'center',
    zIndex: 9999,
    textAlign: 'center'
  },
  spinner: {
    width: '50px',
    height: '50px',
    border: `4px solid ${COLORS.border}`,
    borderTopColor: COLORS.accent,
    borderRadius: '50%',
    animation: 'spin 1s linear infinite',
    marginBottom: '24px'
  }
};
