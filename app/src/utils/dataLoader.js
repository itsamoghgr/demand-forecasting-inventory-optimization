/**
 * Data loading utilities for the dashboard.
 * Fetches JSON files exported by the Python pipeline from /data/*.json
 */

const BASE_PATH = '/data';

async function fetchJSON(filename) {
  try {
    const response = await fetch(`${BASE_PATH}/${filename}`);
    if (!response.ok) throw new Error(`Failed to load ${filename}: ${response.status}`);
    return await response.json();
  } catch (err) {
    console.warn(`Could not load ${filename}:`, err.message);
    return null;
  }
}

export async function loadAllData() {
  const [kpi, inventory, forecasts, heatmap, modelMetrics, storeMetrics, deptMetrics, lgbImportance, historicalWeekly] =
    await Promise.all([
      fetchJSON('kpi.json'),
      fetchJSON('inventory.json'),
      fetchJSON('forecasts.json'),
      fetchJSON('heatmap.json'),
      fetchJSON('model_metrics.json'),
      fetchJSON('store_metrics.json'),
      fetchJSON('dept_metrics.json'),
      fetchJSON('lgb_feature_importance.json'),
      fetchJSON('historical_weekly.json'),
    ]);

  return {
    kpi,
    inventory: inventory || [],
    forecasts: forecasts || [],
    heatmap: heatmap || [],
    modelMetrics,
    storeMetrics: storeMetrics || [],
    deptMetrics: deptMetrics || [],
    featureImportance: lgbImportance || [],
    historicalWeekly: historicalWeekly || [],
  };
}

export function getUniqueValues(data, key) {
  return [...new Set(data.map(d => d[key]).filter(Boolean))].sort();
}

export function formatNumber(num, decimals = 0) {
  if (num == null || isNaN(num)) return '—';
  if (Math.abs(num) >= 1_000_000) return (num / 1_000_000).toFixed(1) + 'M';
  if (Math.abs(num) >= 1_000) return (num / 1_000).toFixed(1) + 'K';
  return Number(num).toFixed(decimals).toLocaleString();
}

export function formatCurrency(num) {
  if (num == null || isNaN(num)) return '—';
  return '$' + formatNumber(num);
}

export function formatPercent(num) {
  if (num == null || isNaN(num)) return '—';
  return (num * 100).toFixed(1) + '%';
}
