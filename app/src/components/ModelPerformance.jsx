import React, { useState, useMemo } from 'react';
import {
  BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ResponsiveContainer,
  ScatterChart, Scatter,
} from 'recharts';
import { formatNumber } from '../utils/dataLoader';

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="custom-tooltip">
      <div className="label">{label}</div>
      {payload.map((p, i) => (
        <div key={i} className="item">
          <span className="name" style={{ color: p.color }}>{p.name}</span>
          <span className="value" style={{ color: p.color }}>{formatNumber(p.value, 4)}</span>
        </div>
      ))}
    </div>
  );
}

export default function ModelPerformance({ modelMetrics, storeMetrics, deptMetrics, featureImportance }) {
  const [tab, setTab] = useState('overview');

  // Prepare feature importance (top 15)
  const topFeatures = useMemo(() => {
    if (!featureImportance?.length) return [];
    return [...featureImportance]
      .sort((a, b) => b.importance - a.importance)
      .slice(0, 15)
      .reverse(); // Reversed for horizontal bar chart
  }, [featureImportance]);

  // Store metrics for chart
  const storeChartData = useMemo(() => {
    if (!storeMetrics?.length) return [];
    // Pivot: one row per store, columns for lgb_rmse, xgb_rmse
    const stores = [...new Set(storeMetrics.map(s => s.store_id))].sort();
    return stores.map(store => {
      const lgb = storeMetrics.find(s => s.store_id === store && s.model === 'lightgbm');
      const xgb = storeMetrics.find(s => s.store_id === store && s.model === 'xgboost');
      return {
        store,
        'LightGBM RMSE': lgb?.rmse || 0,
        'XGBoost RMSE': xgb?.rmse || 0,
        'LightGBM MAE': lgb?.mae || 0,
        'XGBoost MAE': xgb?.mae || 0,
      };
    });
  }, [storeMetrics]);

  // Dept metrics for chart
  const deptChartData = useMemo(() => {
    if (!deptMetrics?.length) return [];
    const depts = [...new Set(deptMetrics.map(d => d.dept_id))].sort();
    return depts.map(dept => {
      const lgb = deptMetrics.find(d => d.dept_id === dept && d.model === 'lightgbm');
      const xgb = deptMetrics.find(d => d.dept_id === dept && d.model === 'xgboost');
      return {
        dept,
        'LightGBM RMSE': lgb?.rmse || 0,
        'XGBoost RMSE': xgb?.rmse || 0,
      };
    });
  }, [deptMetrics]);

  return (
    <div>
      {/* Overall Metrics */}
      {modelMetrics && (
        <div className="metrics-cards">
          {Object.entries(modelMetrics).map(([name, m]) => (
            <React.Fragment key={name}>
              <div className="glass-card metric-card animate-in">
                <div className="metric-label">{name} RMSE</div>
                <div className="metric-value">{formatNumber(m.overall_rmse, 4)}</div>
              </div>
              <div className="glass-card metric-card animate-in">
                <div className="metric-label">{name} MAE</div>
                <div className="metric-value" style={{ color: 'var(--accent-purple)' }}>
                  {formatNumber(m.overall_mae, 4)}
                </div>
              </div>
            </React.Fragment>
          ))}
        </div>
      )}

      {/* Tab navigation */}
      <div className="tab-nav">
        <button className={`tab-btn ${tab === 'overview' ? 'active' : ''}`} onClick={() => setTab('overview')}>
          By Store
        </button>
        <button className={`tab-btn ${tab === 'dept' ? 'active' : ''}`} onClick={() => setTab('dept')}>
          By Department
        </button>
        <button className={`tab-btn ${tab === 'features' ? 'active' : ''}`} onClick={() => setTab('features')}>
          Feature Importance
        </button>
      </div>

      <div className="charts-grid">
        {tab === 'overview' && storeChartData.length > 0 && (
          <div className="glass-card animate-in">
            <div className="card-header"><h3>RMSE by Store</h3></div>
            <div className="card-body">
              <div className="chart-container">
                <ResponsiveContainer>
                  <BarChart data={storeChartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.08)" />
                    <XAxis dataKey="store" stroke="#64748b" fontSize={11} />
                    <YAxis stroke="#64748b" fontSize={11} />
                    <Tooltip content={<CustomTooltip />} />
                    <Legend />
                    <Bar dataKey="LightGBM RMSE" fill="#06b6d4" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="XGBoost RMSE" fill="#a855f7" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        )}

        {tab === 'overview' && storeChartData.length > 0 && (
          <div className="glass-card animate-in">
            <div className="card-header"><h3>MAE by Store</h3></div>
            <div className="card-body">
              <div className="chart-container">
                <ResponsiveContainer>
                  <BarChart data={storeChartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.08)" />
                    <XAxis dataKey="store" stroke="#64748b" fontSize={11} />
                    <YAxis stroke="#64748b" fontSize={11} />
                    <Tooltip content={<CustomTooltip />} />
                    <Legend />
                    <Bar dataKey="LightGBM MAE" fill="#10b981" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="XGBoost MAE" fill="#f59e0b" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        )}

        {tab === 'dept' && deptChartData.length > 0 && (
          <div className="glass-card animate-in" style={{ gridColumn: '1 / -1' }}>
            <div className="card-header"><h3>RMSE by Department</h3></div>
            <div className="card-body">
              <div className="chart-container">
                <ResponsiveContainer>
                  <BarChart data={deptChartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.08)" />
                    <XAxis dataKey="dept" stroke="#64748b" fontSize={11} />
                    <YAxis stroke="#64748b" fontSize={11} />
                    <Tooltip content={<CustomTooltip />} />
                    <Legend />
                    <Bar dataKey="LightGBM RMSE" fill="#06b6d4" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="XGBoost RMSE" fill="#a855f7" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        )}

        {tab === 'features' && topFeatures.length > 0 && (
          <div className="glass-card animate-in" style={{ gridColumn: '1 / -1' }}>
            <div className="card-header"><h3>Top 15 Feature Importance (LightGBM)</h3></div>
            <div className="card-body">
              <div className="chart-container" style={{ height: 500 }}>
                <ResponsiveContainer>
                  <BarChart data={topFeatures} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.08)" />
                    <XAxis type="number" stroke="#64748b" fontSize={11} />
                    <YAxis
                      type="category"
                      dataKey="feature"
                      stroke="#64748b"
                      fontSize={11}
                      width={140}
                    />
                    <Tooltip content={<CustomTooltip />} />
                    <Bar
                      dataKey="importance"
                      name="Importance"
                      fill="#06b6d4"
                      radius={[0, 4, 4, 0]}
                    />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Empty states */}
      {!modelMetrics && !storeMetrics?.length && (
        <div className="glass-card">
          <div className="empty-state">
            <p>No model metrics available. Run the pipeline to generate performance data.</p>
          </div>
        </div>
      )}
    </div>
  );
}
