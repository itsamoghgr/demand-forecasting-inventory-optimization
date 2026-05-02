import React from 'react';
import {
  TrendingUp,
  Package,
  ShieldAlert,
  DollarSign,
  Store,
} from 'lucide-react';
import { formatNumber, formatCurrency } from '../utils/dataLoader';

const KPI_ITEMS = [
  {
    key: 'total_forecast_demand',
    label: 'Forecast Demand (28d)',
    icon: TrendingUp,
    color: 'cyan',
    format: (v) => formatNumber(v),
    sub: 'Total units predicted',
  },
  {
    key: 'num_products',
    label: 'Product-Store Series',
    icon: Package,
    color: 'purple',
    format: (v) => formatNumber(v),
    sub: (kpi) => `Across ${kpi?.num_stores || 0} stores`,
  },
  {
    key: 'avg_safety_stock',
    label: 'Avg Safety Stock',
    icon: ShieldAlert,
    color: 'emerald',
    format: (v) => formatNumber(v, 1) + ' units',
    sub: '95% service level',
  },
  {
    key: 'high_risk_count',
    label: 'High Risk Items',
    icon: ShieldAlert,
    color: 'rose',
    format: (v) => formatNumber(v),
    sub: (kpi) => `of ${kpi?.num_products || 0} total`,
  },
  {
    key: 'total_annual_cost',
    label: 'Est. Annual Cost',
    icon: DollarSign,
    color: 'amber',
    format: (v) => formatCurrency(v),
    sub: 'Ordering + holding',
  },
];

export default function KPICards({ kpi }) {
  if (!kpi) return null;

  return (
    <div className="kpi-grid">
      {KPI_ITEMS.map(({ key, label, icon: Icon, color, format, sub }, i) => (
        <div
          key={key}
          id={`kpi-${key}`}
          className={`glass-card kpi-card ${color} animate-in`}
          style={{ animationDelay: `${i * 0.06}s` }}
        >
          <div className={`kpi-icon ${color}`}>
            <Icon size={20} />
          </div>
          <div className="kpi-label">{label}</div>
          <div className={`kpi-value ${color}`}>
            {format(kpi[key])}
          </div>
          <div className="kpi-sub">
            {typeof sub === 'function' ? sub(kpi) : sub}
          </div>
        </div>
      ))}
    </div>
  );
}
