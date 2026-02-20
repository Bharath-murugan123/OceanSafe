// ─────────────────────────────────────────────
// ZONES SCREEN
// Shows all 10 Tamil Nadu coastal zones
// with their individual SAFE / RISKY status
// from ML predictions.
// ─────────────────────────────────────────────

import React, { useState, useEffect } from 'react';
import {
  View, Text, StyleSheet, FlatList,
  RefreshControl, ActivityIndicator, TouchableOpacity
} from 'react-native';
import { fetchPredictions } from '../api/alerts';

export default function ZonesScreen() {
  const [predictions, setPredictions] = useState([]);
  const [loading, setLoading]         = useState(true);
  const [refreshing, setRefreshing]   = useState(false);

  useEffect(() => { loadPredictions(); }, []);

  async function loadPredictions() {
    setLoading(true);
    const result = await fetchPredictions();
    if (result.success && result.data) {
      setPredictions(result.data.predictions || []);
    }
    setLoading(false);
  }

  async function onRefresh() {
    setRefreshing(true);
    await loadPredictions();
    setRefreshing(false);
  }

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color="#0a3d6b" />
        <Text style={styles.loadingText}>Loading zone data...</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>🗺️ Coastal Zone Status</Text>
        <Text style={styles.headerSub}>ML Predictions — All 10 Zones</Text>
      </View>

      {predictions.length === 0 ? (
        <View style={styles.emptyBox}>
          <Text style={styles.emptyText}>No predictions yet.</Text>
          <Text style={styles.emptySubText}>
            Run the ML pipeline first:{'\n'}python ml/pollution_model.py
          </Text>
        </View>
      ) : (
        <FlatList
          data={predictions}
          keyExtractor={(item) => String(item.zone_id)}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
          contentContainerStyle={{ padding: 12 }}
          renderItem={({ item }) => <ZoneCard prediction={item} />}
        />
      )}
    </View>
  );
}

function ZoneCard({ prediction }) {
  const isRisky = prediction.risk_level === 'risky';
  const riskPercent = Math.round((prediction.risk_score || 0) * 100);

  return (
    <View style={[styles.card, { borderLeftColor: isRisky ? '#c0392b' : '#0a8a4a' }]}>
      <View style={styles.cardTop}>
        <View style={{ flex: 1 }}>
          <Text style={styles.zoneName}>{prediction.zone_name}</Text>
          <Text style={styles.district}>{prediction.district}</Text>
        </View>
        <View style={[styles.badge, { backgroundColor: isRisky ? '#c0392b' : '#0a8a4a' }]}>
          <Text style={styles.badgeText}>
            {isRisky ? '🚨 RISKY' : '✅ SAFE'}
          </Text>
        </View>
      </View>

      {/* Risk score bar */}
      <View style={styles.barContainer}>
        <View style={styles.barBackground}>
          <View style={[
            styles.barFill,
            {
              width: `${riskPercent}%`,
              backgroundColor: isRisky ? '#c0392b' : '#0a8a4a'
            }
          ]} />
        </View>
        <Text style={styles.barLabel}>Risk: {riskPercent}%</Text>
      </View>

      <Text style={styles.predictedAt}>
        Updated: {prediction.predicted_at
          ? new Date(prediction.predicted_at).toLocaleString()
          : 'Not yet predicted'}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container:    { flex: 1, backgroundColor: '#f0f4f8' },
  center:       { flex: 1, justifyContent: 'center', alignItems: 'center' },
  loadingText:  { marginTop: 10, color: '#0a3d6b', fontSize: 16 },
  header:       { backgroundColor: '#0a3d6b', padding: 20, paddingTop: 40 },
  headerTitle:  { fontSize: 22, fontWeight: 'bold', color: '#fff' },
  headerSub:    { fontSize: 13, color: 'rgba(255,255,255,0.7)', marginTop: 4 },
  card:         { backgroundColor: '#fff', borderRadius: 12, padding: 14, marginBottom: 10, borderLeftWidth: 5, elevation: 2 },
  cardTop:      { flexDirection: 'row', alignItems: 'center', marginBottom: 10 },
  zoneName:     { fontSize: 16, fontWeight: 'bold', color: '#1a1a2e' },
  district:     { fontSize: 13, color: '#666', marginTop: 2 },
  badge:        { paddingHorizontal: 10, paddingVertical: 5, borderRadius: 8 },
  badgeText:    { color: '#fff', fontWeight: 'bold', fontSize: 13 },
  barContainer: { flexDirection: 'row', alignItems: 'center', gap: 10 },
  barBackground:{ flex: 1, height: 8, backgroundColor: '#eee', borderRadius: 4, overflow: 'hidden' },
  barFill:      { height: '100%', borderRadius: 4 },
  barLabel:     { fontSize: 12, color: '#555', width: 65 },
  predictedAt:  { fontSize: 11, color: '#aaa', marginTop: 8 },
  emptyBox:     { margin: 20, padding: 30, backgroundColor: '#fff', borderRadius: 12, alignItems: 'center' },
  emptyText:    { fontSize: 16, color: '#555' },
  emptySubText: { fontSize: 13, color: '#aaa', marginTop: 8, textAlign: 'center', lineHeight: 20 },
});
