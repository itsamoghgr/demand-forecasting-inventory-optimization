import React, { useMemo } from 'react';
import { formatNumber } from '../utils/dataLoader';

// Color scale: low demand → cool blue, high demand → hot rose
function getHeatColor(value, min, max) {
  if (max === min) return 'rgba(6, 182, 212, 0.3)';
  const ratio = (value - min) / (max - min);

  // Gradient: deep blue → cyan → yellow → orange → rose
  if (ratio < 0.25) {
    const t = ratio / 0.25;
    return `rgba(${Math.round(6 + t * 0)}, ${Math.round(78 + t * 104)}, ${Math.round(150 + t * 62)}, ${0.4 + ratio * 0.6})`;
  } else if (ratio < 0.5) {
    const t = (ratio - 0.25) / 0.25;
    return `rgba(${Math.round(6 + t * 239)}, ${Math.round(182 - t * 24)}, ${Math.round(212 - t * 201)}, ${0.55 + ratio * 0.4})`;
  } else if (ratio < 0.75) {
    const t = (ratio - 0.5) / 0.25;
    return `rgba(${Math.round(245 - t * 1)}, ${Math.round(158 - t * 95)}, ${Math.round(11 + t * 83)}, ${0.65 + ratio * 0.3})`;
  } else {
    const t = (ratio - 0.75) / 0.25;
    return `rgba(${Math.round(244 - t * 30)}, ${Math.round(63 - t * 30)}, ${Math.round(94 + t * 0)}, ${0.8 + ratio * 0.2})`;
  }
}

export default function HeatmapChart({ heatmap }) {
  const { stores, depts, matrix, min, max } = useMemo(() => {
    if (!heatmap?.length) return { stores: [], depts: [], matrix: {}, min: 0, max: 0 };

    const stores = [...new Set(heatmap.map(h => h.store_id))].sort();
    const depts = [...new Set(heatmap.map(h => h.dept_id))].sort();

    const matrix = {};
    let min = Infinity, max = -Infinity;
    heatmap.forEach(h => {
      const key = `${h.store_id}__${h.dept_id}`;
      matrix[key] = h;
      if (h.total_demand < min) min = h.total_demand;
      if (h.total_demand > max) max = h.total_demand;
    });

    return { stores, depts, matrix, min, max };
  }, [heatmap]);

  if (!stores.length) {
    return (
      <div className="empty-state">
        <p>No heatmap data available. Run the pipeline first.</p>
      </div>
    );
  }

  return (
    <div className="glass-card animate-in">
      <div className="card-header">
        <h3>Demand Heatmap — Store × Department</h3>
        <span style={{ fontSize: '0.75rem', color: 'var(--text-tertiary)' }}>
          Darker = higher forecasted demand
        </span>
      </div>
      <div className="card-body">
        <div style={{ overflowX: 'auto' }}>
          <div
            className="heatmap-grid"
            style={{
              gridTemplateColumns: `100px repeat(${depts.length}, 1fr)`,
              gridTemplateRows: `auto repeat(${stores.length}, 1fr)`,
              minWidth: depts.length * 100 + 100,
            }}
          >
            {/* Header: empty corner + dept labels */}
            <div className="heatmap-axis-label" />
            {depts.map(d => (
              <div key={d} className="heatmap-axis-label" style={{ fontWeight: 600 }}>
                {d}
              </div>
            ))}

            {/* Rows: store label + cells */}
            {stores.map(store => (
              <React.Fragment key={store}>
                <div className="heatmap-axis-label" style={{ textAlign: 'right', paddingRight: 12, fontWeight: 600 }}>
                  {store}
                </div>
                {depts.map(dept => {
                  const cell = matrix[`${store}__${dept}`];
                  const value = cell?.total_demand || 0;
                  const bg = getHeatColor(value, min, max);

                  return (
                    <div
                      key={`${store}-${dept}`}
                      className="heatmap-cell"
                      style={{ backgroundColor: bg }}
                      title={`${store} / ${dept}: ${formatNumber(value)} units`}
                    >
                      {formatNumber(value)}
                      <span className="cell-label">
                        {cell?.product_count || 0} items
                      </span>
                    </div>
                  );
                })}
              </React.Fragment>
            ))}
          </div>
        </div>

        {/* Color legend */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: 20, justifyContent: 'center' }}>
          <span style={{ fontSize: '0.72rem', color: 'var(--text-tertiary)' }}>Low</span>
          <div style={{
            width: 200,
            height: 12,
            borderRadius: 6,
            background: 'linear-gradient(to right, rgba(6,78,150,0.4), rgba(6,182,212,0.6), rgba(245,158,11,0.7), rgba(244,63,94,0.9))',
          }} />
          <span style={{ fontSize: '0.72rem', color: 'var(--text-tertiary)' }}>High</span>
        </div>
      </div>
    </div>
  );
}
