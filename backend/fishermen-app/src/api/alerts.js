// ─────────────────────────────────────────────
// ALERTS API
// Fetches real alerts from the FastAPI backend.
// Falls back to cached data if no internet.
// ─────────────────────────────────────────────

import AsyncStorage from '@react-native-async-storage/async-storage';
import { API_BASE_URL, ENDPOINTS } from './config';

const CACHE_KEY = 'oceansafe_last_alerts';
const CACHE_EXPIRY_MS = 6 * 60 * 60 * 1000; // 6 hours

export async function fetchFishermanAlerts(zoneId = null) {
  try {
    let url = API_BASE_URL + ENDPOINTS.fishermanAlerts;
    if (zoneId) url += `?zone_id=${zoneId}`;

    const response = await fetch(url, { timeout: 8000 });
    if (!response.ok) throw new Error('Server error');

    const data = await response.json();

    // Save to cache for offline use
    await AsyncStorage.setItem(CACHE_KEY, JSON.stringify({
      data,
      timestamp: Date.now()
    }));

    return { success: true, data, fromCache: false };
  } catch (error) {
    // Try to load from cache
    const cached = await loadFromCache();
    if (cached) {
      return { success: true, data: cached.data, fromCache: true };
    }
    return { success: false, error: error.message, data: null };
  }
}

export async function fetchSpeciesAdvisories() {
  try {
    const url = API_BASE_URL + ENDPOINTS.speciesActive;
    const response = await fetch(url, { timeout: 8000 });
    if (!response.ok) throw new Error('Server error');
    const data = await response.json();
    return { success: true, data };
  } catch (error) {
    return { success: false, error: error.message, data: null };
  }
}

export async function fetchPredictions() {
  try {
    const url = API_BASE_URL + ENDPOINTS.predictions;
    const response = await fetch(url, { timeout: 8000 });
    if (!response.ok) throw new Error('Server error');
    const data = await response.json();
    return { success: true, data };
  } catch (error) {
    return { success: false, error: error.message, data: null };
  }
}

export async function checkServerHealth() {
  try {
    const url = API_BASE_URL + ENDPOINTS.health;
    const response = await fetch(url, { timeout: 5000 });
    return response.ok;
  } catch {
    return false;
  }
}

async function loadFromCache() {
  try {
    const raw = await AsyncStorage.getItem(CACHE_KEY);
    if (!raw) return null;
    const cached = JSON.parse(raw);
    const age = Date.now() - cached.timestamp;
    if (age > CACHE_EXPIRY_MS) return null;
    return cached;
  } catch {
    return null;
  }
}
