import React, { useState, useEffect } from 'react';
import Sidebar from './components/Sidebar';
import KPICards from './components/KPICards';
import ForecastChart from './components/ForecastChart';
import InventoryTable from './components/InventoryTable';
import HeatmapChart from './components/HeatmapChart';
import ModelPerformance from './components/ModelPerformance';
import { loadAllData } from './utils/dataLoader';

export default function App() {
  const [view, setView] = useState('overview');
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadAllData()
      .then(d => {
        setData(d);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  const renderView = () => {
    if (loading) {
      return (
        <div className="loading-container">
          <div className="loading-spinner" />
          <div className="loading-text">Loading pipeline data…</div>
        </div>
      );
    }

    if (error) {
      return (
        <div className="glass-card" style={{ padding: 40, textAlign: 'center' }}>
          <p style={{ color: 'var(--accent-rose)', marginBottom: 12 }}>Error loading data</p>
          <p style={{ color: 'var(--text-tertiary)', fontSize: '0.85rem' }}>{error}</p>
          <p style={{ color: 'var(--text-tertiary)', fontSize: '0.85rem', marginTop: 12 }}>
            Make sure you've run <code style={{ color: 'var(--accent-cyan)' }}>python run_pipeline.py</code> first.
          </p>
        </div>
      );
    }

    switch (view) {
      case 'overview':
        return (
          <>
            <KPICards kpi={data.kpi} />
            <ForecastChart
              forecasts={data.forecasts}
              historicalWeekly={data.historicalWeekly}
              inventory={data.inventory}
            />
          </>
        );

      case 'forecast':
        return (
          <ForecastChart
            forecasts={data.forecasts}
            historicalWeekly={data.historicalWeekly}
            inventory={data.inventory}
          />
        );

      case 'inventory':
        return <InventoryTable inventory={data.inventory} />;

      case 'heatmap':
        return <HeatmapChart heatmap={data.heatmap} />;

      case 'performance':
        return (
          <ModelPerformance
            modelMetrics={data.modelMetrics}
            storeMetrics={data.storeMetrics}
            deptMetrics={data.deptMetrics}
            featureImportance={data.featureImportance}
          />
        );

      default:
        return null;
    }
  };

  const VIEW_TITLES = {
    overview: { title: 'Dashboard Overview', desc: 'Key performance indicators and demand outlook' },
    forecast: { title: 'Forecast Explorer', desc: 'Interactive demand forecasts with historical context' },
    inventory: { title: 'Inventory Recommendations', desc: 'Safety stock, reorder points, and EOQ per product-store' },
    heatmap: { title: 'Demand Heatmap', desc: 'Visualize demand intensity across stores and departments' },
    performance: { title: 'Model Performance', desc: 'Accuracy metrics, feature importance, and model comparison' },
  };

  const { title, desc } = VIEW_TITLES[view] || {};

  return (
    <div className="app-layout">
      <Sidebar activeView={view} onNavigate={setView} />

      <main className="main-content">
        <div className="page-header">
          <h1>{title}</h1>
          <p>{desc}</p>
        </div>

        {renderView()}
      </main>
    </div>
  );
}
