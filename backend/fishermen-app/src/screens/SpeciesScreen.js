// ─────────────────────────────────────────────
// SPECIES SCREEN
// Shows protected marine species advisories.
// Warns fishermen about turtle/dugong/shark
// migration seasons to avoid legal trouble.
// ─────────────────────────────────────────────

import React, { useState, useEffect } from 'react';
import {
  View, Text, StyleSheet, ScrollView,
  RefreshControl, ActivityIndicator
} from 'react-native';
import { fetchSpeciesAdvisories } from '../api/alerts';

const SPECIES_ICONS = {
  'Olive Ridley Sea Turtle': '🐢',
  'Dugong (Sea Cow)': '🐬',
  'Whale Shark': '🦈',
};

export default function SpeciesScreen() {
  const [advisories, setAdvisories] = useState([]);
  const [currentMonth, setCurrentMonth] = useState('');
  const [loading, setLoading]           = useState(true);
  const [refreshing, setRefreshing]     = useState(false);

  useEffect(() => { loadAdvisories(); }, []);

  async function loadAdvisories() {
    setLoading(true);
    const result = await fetchSpeciesAdvisories();
    if (result.success && result.data) {
      setAdvisories(result.data.active_advisories || []);
      setCurrentMonth(result.data.current_month || '');
    }
    setLoading(false);
  }

  async function onRefresh() {
    setRefreshing(true);
    await loadAdvisories();
    setRefreshing(false);
  }

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color="#0a3d6b" />
        <Text style={styles.loadingText}>Loading advisories...</Text>
      </View>
    );
  }

  return (
    <ScrollView
      style={styles.container}
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
    >
      <View style={styles.header}>
        <Text style={styles.headerTitle}>🐢 Species Advisories</Text>
        <Text style={styles.headerSub}>Current Month: {currentMonth}</Text>
      </View>

      <View style={styles.infoBox}>
        <Text style={styles.infoText}>
          ⚖️ Catching protected species is illegal under the Wildlife Protection Act.
          Always check before going to sea!
        </Text>
      </View>

      {advisories.length === 0 ? (
        <View style={styles.safeBox}>
          <Text style={styles.safeIcon}>✅</Text>
          <Text style={styles.safeTitle}>No Active Advisories</Text>
          <Text style={styles.safeText}>
            No protected species migrations active this month.
            Safe to fish in all zones!
          </Text>
        </View>
      ) : (
        <>
          <Text style={styles.sectionTitle}>
            ⚠️ {advisories.length} Active Warning{advisories.length > 1 ? 's' : ''} This Month
          </Text>
          {advisories.map((item, index) => (
            <SpeciesCard key={index} advisory={item} />
          ))}
        </>
      )}

      <View style={styles.tipBox}>
        <Text style={styles.tipTitle}>📋 What to do if you accidentally catch one:</Text>
        <Text style={styles.tipText}>1. Release it back into the sea immediately</Text>
        <Text style={styles.tipText}>2. Do not harm or keep the animal</Text>
        <Text style={styles.tipText}>3. Report to Coast Guard: 1554</Text>
        <Text style={styles.tipText}>4. Report to Forest Department if on shore</Text>
      </View>
    </ScrollView>
  );
}

function SpeciesCard({ advisory }) {
  const icon = SPECIES_ICONS[advisory.species_name] || '🐠';

  return (
    <View style={styles.card}>
      <View style={styles.cardHeader}>
        <Text style={styles.speciesIcon}>{icon}</Text>
        <View style={{ flex: 1 }}>
          <Text style={styles.speciesName}>{advisory.species_name}</Text>
          <Text style={styles.season}>🗓️ Season: {advisory.season}</Text>
        </View>
        <View style={styles.activeBadge}>
          <Text style={styles.activeBadgeText}>ACTIVE</Text>
        </View>
      </View>
      <View style={styles.divider} />
      <Text style={styles.message}>{advisory.message}</Text>
      <Text style={styles.zones}>📍 Affected Zones: {advisory.zone_ids}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container:       { flex: 1, backgroundColor: '#f0f4f8' },
  center:          { flex: 1, justifyContent: 'center', alignItems: 'center' },
  loadingText:     { marginTop: 10, color: '#0a3d6b', fontSize: 16 },
  header:          { backgroundColor: '#0a3d6b', padding: 20, paddingTop: 40 },
  headerTitle:     { fontSize: 22, fontWeight: 'bold', color: '#fff' },
  headerSub:       { fontSize: 13, color: 'rgba(255,255,255,0.7)', marginTop: 4 },
  infoBox:         { margin: 16, backgroundColor: '#eaf4fb', borderRadius: 10, padding: 14, borderLeftWidth: 4, borderLeftColor: '#2980b9' },
  infoText:        { fontSize: 13, color: '#2c3e50', lineHeight: 20 },
  safeBox:         { margin: 20, backgroundColor: '#eafaf1', borderRadius: 16, padding: 30, alignItems: 'center' },
  safeIcon:        { fontSize: 48, marginBottom: 10 },
  safeTitle:       { fontSize: 20, fontWeight: 'bold', color: '#0a8a4a' },
  safeText:        { fontSize: 14, color: '#555', textAlign: 'center', marginTop: 8, lineHeight: 20 },
  sectionTitle:    { fontSize: 16, fontWeight: 'bold', color: '#c0392b', marginHorizontal: 16, marginBottom: 8 },
  card:            { backgroundColor: '#fff', margin: 12, marginTop: 0, borderRadius: 14, padding: 16, elevation: 3, borderTopWidth: 4, borderTopColor: '#e67e22' },
  cardHeader:      { flexDirection: 'row', alignItems: 'center', marginBottom: 12, gap: 10 },
  speciesIcon:     { fontSize: 36 },
  speciesName:     { fontSize: 16, fontWeight: 'bold', color: '#1a1a2e' },
  season:          { fontSize: 13, color: '#e67e22', marginTop: 2 },
  activeBadge:     { backgroundColor: '#e67e22', paddingHorizontal: 8, paddingVertical: 4, borderRadius: 6 },
  activeBadgeText: { color: '#fff', fontSize: 11, fontWeight: 'bold' },
  divider:         { height: 1, backgroundColor: '#eee', marginBottom: 12 },
  message:         { fontSize: 13, color: '#444', lineHeight: 20 },
  zones:           { fontSize: 12, color: '#888', marginTop: 8 },
  tipBox:          { margin: 16, backgroundColor: '#fff', borderRadius: 12, padding: 16, elevation: 2 },
  tipTitle:        { fontSize: 14, fontWeight: 'bold', color: '#0a3d6b', marginBottom: 10 },
  tipText:         { fontSize: 13, color: '#444', marginBottom: 6, lineHeight: 20 },
});
