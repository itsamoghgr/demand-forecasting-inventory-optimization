import React, { useMemo, useState } from 'react';
import {
  LineChart, Line, AreaChart, Area,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ResponsiveContainer,
} from 'recharts';
import FilterPanel from './FilterPanel';
import { getUniqueValues, formatNumber } from '../utils/dataLoader';

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="custom-tooltip">
      <div className="label">{label}</div>
      {payload.map((p, i) => (
        <div key={i} className="item">
          <span className="name" style={{ color: p.color }}>{p.name}</span>
          <span className="value" style={{ color: p.color }}>{formatNumber(p.value, 1)}</span>
        </div>
      ))}
    </div>
  );
}

export default function ForecastChart({ forecasts, historicalWeekly, inventory }) {
  const [filters, setFilters] = useState({ store: '', dept: '', cat: '' });
  const [selectedSeries, setSelectedSeries] = useState('');

  // Get series list after filtering
  const filteredInventory = useMemo(() => {
    let data = inventory || [];
    if (filters.store) data = data.filter(d => d.store_id === filters.store);
    if (filters.dept) data = data.filter(d => d.dept_id === filters.dept);
    if (filters.cat) data = data.filter(d => d.cat_id === filters.cat);
    return data;
  }, [inventory, filters]);

  const seriesList = useMemo(() =>
    getUniqueValues(filteredInventory, 'id').slice(0, 100),
    [filteredInventory]
  );

  // Auto-select first series
  const activeSeriesId = selectedSeries || seriesList[0] || '';

  // Prepare forecast chart data for selected series
  const forecastData = useMemo(() => {
    if (!activeSeriesId || !forecasts?.length) return [];
    return forecasts
      .filter(f => f.id === activeSeriesId)
      .map(f => ({
        date: f.date?.slice(0, 10) || f.d,
        predicted: f.predicted_demand,
        lower: f.lower_bound,
        upper: f.upper_bound,
      }))
      .sort((a, b) => a.date.localeCompare(b.date));
  }, [forecasts, activeSeriesId]);

  // Prepare historical data for selected series
  const historicalData = useMemo(() => {
    if (!activeSeriesId || !historicalWeekly?.length) return [];
    return historicalWeekly
      .filter(h => h.id === activeSeriesId)
      .map(h => ({
        date: h.week,
        actual: h.avg_sales,
      }))
      .sort((a, b) => a.date.localeCompare(b.date))
      .slice(-52); // Last year of weekly data
  }, [historicalWeekly, activeSeriesId]);

  // Aggregate view: total demand per day across filtered series
  const aggregateData = useMemo(() => {
    if (!forecasts?.length) return [];
    let data = forecasts;
    if (filters.store) data = data.filter(d => d.store_id === filters.store);
    if (filters.dept) data = data.filter(d => d.dept_id === filters.dept);
    if (filters.cat) data = data.filter(d => d.cat_id === filters.cat);

    const byDate = {};
    data.forEach(f => {
      const d = f.date?.slice(0, 10) || f.d;
      if (!byDate[d]) byDate[d] = { date: d, total: 0, count: 0 };
      byDate[d].total += f.predicted_demand || 0;
      byDate[d].count += 1;
    });

    return Object.values(byDate).sort((a, b) => a.date.localeCompare(b.date));
  }, [forecasts, filters]);

  const seriesInfo = filteredInventory.find(s => s.id === activeSeriesId);

  return (
    <div>
      <FilterPanel data={inventory} filters={filters} onChange={setFilters} />

      <div className="charts-grid">
        {/* Aggregate Forecast */}
        <div className="glass-card animate-in">
          <div className="card-header">
            <h3>Aggregate Demand Forecast (28 Days)</h3>
          </div>
          <div className="card-body">
            <div className="chart-container">
              <ResponsiveContainer>
                <AreaChart data={aggregateData}>
                  <defs>
                    <linearGradient id="gradCyan" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#06b6d4" stopOpacity={0.3} />
                      <stop offset="100%" stopColor="#06b6d4" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.08)" />
                  <XAxis
                    dataKey="date"
                    stroke="#64748b"
                    fontSize={11}
                    tickFormatter={(v) => v?.slice(5)}
                  />
                  <YAxis stroke="#64748b" fontSize={11} />
                  <Tooltip content={<CustomTooltip />} />
                  <Area
                    type="monotone"
                    dataKey="total"
                    name="Total Demand"
                    stroke="#06b6d4"
                    fill="url(#gradCyan)"
                    strokeWidth={2}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Individual Series Forecast */}
        <div className="glass-card animate-in">
          <div className="card-header">
            <h3>Series Detail</h3>
            <select
              id="series-select"
              className="filter-select"
              value={activeSeriesId}
              onChange={(e) => setSelectedSeries(e.target.value)}
              style={{ minWidth: 200, fontSize: '0.78rem' }}
            >
              {seriesList.map(s => (
                <option key={s} value={s}>{s.replace('_evaluation', '')}</option>
              ))}
            </select>
          </div>
          <div className="card-body">
            {seriesInfo && (
              <div style={{ display: 'flex', gap: 16, marginBottom: 12, flexWrap: 'wrap' }}>
                <span className="badge low">Safety: {formatNumber(seriesInfo.safety_stock, 1)}</span>
                <span className="badge medium">ROP: {formatNumber(seriesInfo.reorder_point, 1)}</span>
                <span className={`badge ${seriesInfo.risk_category?.toLowerCase() || 'low'}`}>
                  Risk: {seriesInfo.risk_category}
                </span>
              </div>
            )}
            <div className="chart-container">
              <ResponsiveContainer>
                <LineChart data={[...historicalData.map(h => ({ ...h, predicted: null, lower: null, upper: null })), ...forecastData.map(f => ({ ...f, actual: null }))]}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.08)" />
                  <XAxis
                    dataKey="date"
                    stroke="#64748b"
                    fontSize={11}
                    tickFormatter={(v) => v?.slice(5, 10)}
                  />
                  <YAxis stroke="#64748b" fontSize={11} />
                  <Tooltip content={<CustomTooltip />} />
                  <Legend />
                  <Line
                    type="monotone"
                    dataKey="actual"
                    name="Historical (Wk Avg)"
                    stroke="#64748b"
                    strokeWidth={1.5}
                    dot={false}
                    connectNulls={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="predicted"
                    name="Forecast"
                    stroke="#06b6d4"
                    strokeWidth={2}
                    strokeDasharray="6 3"
                    dot={false}
                    connectNulls={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="upper"
                    name="Upper Bound"
                    stroke="#a855f7"
                    strokeWidth={1}
                    strokeDasharray="3 3"
                    dot={false}
                    connectNulls={false}
                  />
                  <Line
                    type="monotone"
                    dataKey="lower"
                    name="Lower Bound"
                    stroke="#a855f7"
                    strokeWidth={1}
                    strokeDasharray="3 3"
                    dot={false}
                    connectNulls={false}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
