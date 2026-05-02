import React from 'react';
import {
  LayoutDashboard,
  LineChart,
  Table2,
  Grid3x3,
  BarChart3,
} from 'lucide-react';

const NAV_ITEMS = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard },
  { id: 'forecast', label: 'Forecast Explorer', icon: LineChart },
  { id: 'inventory', label: 'Inventory Table', icon: Table2 },
  { id: 'heatmap', label: 'Demand Heatmap', icon: Grid3x3 },
  { id: 'performance', label: 'Model Performance', icon: BarChart3 },
];

export default function Sidebar({ activeView, onNavigate }) {
  return (
    <aside className="sidebar" id="sidebar-nav">
      <div className="sidebar-brand">
        <h2>Demand Forecast</h2>
        <span>Inventory Optimizer</span>
      </div>

      <nav className="sidebar-nav">
        {NAV_ITEMS.map(({ id, label, icon: Icon }) => (
          <div
            key={id}
            id={`nav-${id}`}
            className={`nav-item ${activeView === id ? 'active' : ''}`}
            onClick={() => onNavigate(id)}
            role="button"
            tabIndex={0}
            onKeyDown={(e) => e.key === 'Enter' && onNavigate(id)}
          >
            <Icon />
            <span>{label}</span>
          </div>
        ))}
      </nav>

      <div className="sidebar-footer">
        M5 Walmart Dataset · LightGBM
      </div>
    </aside>
  );
}
