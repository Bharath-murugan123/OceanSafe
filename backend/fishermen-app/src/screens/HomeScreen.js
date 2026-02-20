// ─────────────────────────────────────────────
// HOME SCREEN
// Shows overall sea safety status for today.
// Big SAFE / RISKY banner that fishermen can
// understand at a glance before going to sea.
// ─────────────────────────────────────────────

import React, { useState, useEffect } from 'react';
import {
  View, Text, StyleSheet, ScrollView,
  TouchableOpacity, RefreshControl, ActivityIndicator
} from 'react-native';
import { fetchFishermanAlerts, checkServerHealth } from '../api/alerts';

export default function HomeScreen() {
  const [alerts, setAlerts]         = useState([]);
  const [loading, setLoading]       = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [fromCache, setFromCache]   = useState(false);
  const [serverOk, setServerOk]     = useState(true);
  const [lastUpdated, setLastUpdated] = useState('');

  useEffect(() => { loadAlerts(); }, []);

  async function loadAlerts() {
    setLoading(true);
    const health = await checkServerHealth();
    setServerOk(health);

    const result = await fetchFishermanAlerts();
    if (result.success && result.data) {
      setAlerts(result.data.alerts || []);
      setFromCache(result.fromCache);
      setLastUpdated(new Date().toLocaleTimeString());
    }
    setLoading(false);
  }

  async function onRefresh() {
    setRefreshing(true);
    await loadAlerts();
    setRefreshing(false);
  }

  // Calculate overall status from all alerts
  const riskyAlerts = alerts.filter(a => a.severity === 'risky');
  const warningAlerts = alerts.filter(a => a.severity === 'warning');
  const overallSafe = riskyAlerts.length === 0 && warningAlerts.length === 0;

  const bannerColor = overallSafe ? '#0a8a4a' : '#c0392b';
  const bannerText  = overallSafe ? '✅ கடல் பாதுகாப்பானது' : '🚨 அபாயம் உள்ளது';
  const bannerSub   = overallSafe ? 'SEA IS SAFE TODAY' : 'RISK DETECTED - CHECK ALERTS';

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color="#0a3d6b" />
        <Text style={styles.loadingText}>Loading alerts...</Text>
      </View>
    );
  }

  return (
    <ScrollView
      style={styles.container}
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
    >
      {/* Server status bar */}
      {!serverOk && (
        <View style={styles.offlineBanner}>
          <Text style={styles.offlineText}>
            📵 Offline Mode — Showing cached data
          </Text>
        </View>
      )}
      {fromCache && serverOk && (
        <View style={styles.cacheBanner}>
          <Text style={styles.cacheText}>📦 Showing cached alerts</Text>
        </View>
      )}

      {/* Big Safety Banner */}
      <View style={[styles.safetyBanner, { backgroundColor: bannerColor }]}>
        <Text style={styles.bannerTamil}>{bannerText}</Text>
        <Text style={styles.bannerEnglish}>{bannerSub}</Text>
        <Text style={styles.bannerCount}>
          {riskyAlerts.length} risky zone{riskyAlerts.length !== 1 ? 's' : ''} detected
        </Text>
      </View>

      {/* Stats Row */}
      <View style={styles.statsRow}>
        <View style={[styles.statBox, { backgroundColor: '#c0392b' }]}>
          <Text style={styles.statNumber}>{riskyAlerts.length}</Text>
          <Text style={styles.statLabel}>RISKY</Text>
        </View>
        <View style={[styles.statBox, { backgroundColor: '#e67e22' }]}>
          <Text style={styles.statNumber}>{warningAlerts.length}</Text>
          <Text style={styles.statLabel}>WARNING</Text>
        </View>
        <View style={[styles.statBox, { backgroundColor: '#0a8a4a' }]}>
          <Text style={styles.statNumber}>
            {alerts.filter(a => a.severity === 'safe').length}
          </Text>
          <Text style={styles.statLabel}>SAFE</Text>
        </View>
      </View>

      {/* Alert Cards */}
      <Text style={styles.sectionTitle}>Today's Zone Alerts</Text>
      {alerts.length === 0 ? (
        <View style={styles.emptyBox}>
          <Text style={styles.emptyText}>No alerts found.</Text>
          <Text style={styles.emptySubText}>Pull down to refresh</Text>
        </View>
      ) : (
        alerts.map((alert) => (
          <AlertCard key={alert.id} alert={alert} />
        ))
      )}

      <Text style={styles.lastUpdated}>Last updated: {lastUpdated}</Text>
    </ScrollView>
  );
}

function AlertCard({ alert }) {
  const colors = {
    risky:   { bg: '#fdecea', border: '#c0392b', badge: '#c0392b' },
    warning: { bg: '#fef9e7', border: '#e67e22', badge: '#e67e22' },
    safe:    { bg: '#eafaf1', border: '#0a8a4a', badge: '#0a8a4a' },
  };
  const icons = { risky: '🚨', warning: '⚠️', safe: '✅' };
  const c = colors[alert.severity] || colors.safe;

  return (
    <View style={[styles.card, { backgroundColor: c.bg, borderLeftColor: c.border }]}>
      <View style={styles.cardHeader}>
        <Text style={styles.cardIcon}>{icons[alert.severity] || '📍'}</Text>
        <View style={[styles.badge, { backgroundColor: c.badge }]}>
          <Text style={styles.badgeText}>{alert.severity?.toUpperCase()}</Text>
        </View>
        <Text style={styles.cardType}>{alert.type?.toUpperCase()}</Text>
      </View>
      <Text style={styles.cardMessage}>{alert.message}</Text>
      <Text style={styles.cardZone}>Zone ID: {alert.zone_id}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container:      { flex: 1, backgroundColor: '#f0f4f8' },
  center:         { flex: 1, justifyContent: 'center', alignItems: 'center' },
  loadingText:    { marginTop: 10, color: '#0a3d6b', fontSize: 16 },
  offlineBanner:  { backgroundColor: '#7f8c8d', padding: 8, alignItems: 'center' },
  offlineText:    { color: '#fff', fontSize: 13 },
  cacheBanner:    { backgroundColor: '#2980b9', padding: 6, alignItems: 'center' },
  cacheText:      { color: '#fff', fontSize: 12 },
  safetyBanner:   { margin: 16, borderRadius: 16, padding: 28, alignItems: 'center', elevation: 4 },
  bannerTamil:    { fontSize: 26, fontWeight: 'bold', color: '#fff', textAlign: 'center' },
  bannerEnglish:  { fontSize: 18, color: '#fff', marginTop: 6, textAlign: 'center' },
  bannerCount:    { fontSize: 14, color: 'rgba(255,255,255,0.85)', marginTop: 8 },
  statsRow:       { flexDirection: 'row', marginHorizontal: 16, marginBottom: 8, gap: 8 },
  statBox:        { flex: 1, borderRadius: 12, padding: 14, alignItems: 'center', elevation: 2 },
  statNumber:     { fontSize: 28, fontWeight: 'bold', color: '#fff' },
  statLabel:      { fontSize: 11, color: '#fff', marginTop: 2 },
  sectionTitle:   { fontSize: 18, fontWeight: 'bold', color: '#0a3d6b', margin: 16, marginBottom: 8 },
  card:           { marginHorizontal: 16, marginBottom: 10, borderRadius: 12, padding: 14, borderLeftWidth: 5, elevation: 2 },
  cardHeader:     { flexDirection: 'row', alignItems: 'center', marginBottom: 8, gap: 8 },
  cardIcon:       { fontSize: 20 },
  badge:          { paddingHorizontal: 8, paddingVertical: 3, borderRadius: 6 },
  badgeText:      { color: '#fff', fontSize: 11, fontWeight: 'bold' },
  cardType:       { fontSize: 12, color: '#555', marginLeft: 4 },
  cardMessage:    { fontSize: 14, color: '#333', lineHeight: 20 },
  cardZone:       { fontSize: 12, color: '#888', marginTop: 6 },
  emptyBox:       { margin: 16, padding: 30, backgroundColor: '#fff', borderRadius: 12, alignItems: 'center' },
  emptyText:      { fontSize: 16, color: '#555' },
  emptySubText:   { fontSize: 13, color: '#aaa', marginTop: 4 },
  lastUpdated:    { textAlign: 'center', color: '#aaa', fontSize: 12, margin: 16 },
});
