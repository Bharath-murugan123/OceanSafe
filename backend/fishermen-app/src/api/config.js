// ─────────────────────────────────────────────
// API CONFIGURATION
// Change this IP address if running on a real phone!
// For emulator: use 10.0.2.2
// For real phone: use your computer's WiFi IP address
//   (find it by typing "ipconfig" in Windows terminal)
// ─────────────────────────────────────────────

export const API_BASE_URL = 'http://10.0.2.2:8000';
// export const API_BASE_URL = 'http://192.168.1.5:8000'; // ← real phone example

export const ENDPOINTS = {
  fishermanAlerts: '/alerts/fishermen',
  speciesActive:   '/species/active',
  pollutionZones:  '/pollution/zones',
  predictions:     '/pollution/predictions',
  health:          '/health',
};
