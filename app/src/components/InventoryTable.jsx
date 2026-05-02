import React, { useMemo, useState } from 'react';
import { Download, ChevronUp, ChevronDown } from 'lucide-react';
import FilterPanel from './FilterPanel';
import { formatNumber, formatCurrency, formatPercent } from '../utils/dataLoader';

const COLUMNS = [
  { key: 'item_id', label: 'Item', sortable: true },
  { key: 'store_id', label: 'Store', sortable: true },
  { key: 'dept_id', label: 'Dept', sortable: true },
  { key: 'avg_daily_demand', label: 'Avg Demand/Day', sortable: true, format: (v) => formatNumber(v, 2) },
  { key: 'safety_stock', label: 'Safety Stock', sortable: true, format: (v) => formatNumber(v, 1) },
  { key: 'reorder_point', label: 'Reorder Point', sortable: true, format: (v) => formatNumber(v, 1) },
  { key: 'eoq', label: 'EOQ', sortable: true, format: (v) => formatNumber(v, 0) },
  { key: 'stockout_risk', label: 'Stockout Risk', sortable: true, format: (v) => formatPercent(v) },
  { key: 'risk_category', label: 'Risk', sortable: true, format: null },
  { key: 'total_annual_cost', label: 'Annual Cost', sortable: true, format: (v) => formatCurrency(v) },
];

const PAGE_SIZE = 25;

export default function InventoryTable({ inventory }) {
  const [filters, setFilters] = useState({ store: '', dept: '', cat: '' });
  const [sortKey, setSortKey] = useState('stockout_risk');
  const [sortAsc, setSortAsc] = useState(false);
  const [page, setPage] = useState(0);

  const filtered = useMemo(() => {
    let data = inventory || [];
    if (filters.store) data = data.filter(d => d.store_id === filters.store);
    if (filters.dept) data = data.filter(d => d.dept_id === filters.dept);
    if (filters.cat) data = data.filter(d => d.cat_id === filters.cat);
    return data;
  }, [inventory, filters]);

  const sorted = useMemo(() => {
    const data = [...filtered];
    data.sort((a, b) => {
      const va = a[sortKey];
      const vb = b[sortKey];
      if (va == null) return 1;
      if (vb == null) return -1;
      if (typeof va === 'string') return sortAsc ? va.localeCompare(vb) : vb.localeCompare(va);
      return sortAsc ? va - vb : vb - va;
    });
    return data;
  }, [filtered, sortKey, sortAsc]);

  const totalPages = Math.ceil(sorted.length / PAGE_SIZE);
  const pageData = sorted.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE);

  const handleSort = (key) => {
    if (sortKey === key) {
      setSortAsc(!sortAsc);
    } else {
      setSortKey(key);
      setSortAsc(false);
    }
    setPage(0);
  };

  const handleExport = () => {
    const headers = COLUMNS.map(c => c.label).join(',');
    const rows = sorted.map(row =>
      COLUMNS.map(c => row[c.key] ?? '').join(',')
    ).join('\n');
    const blob = new Blob([headers + '\n' + rows], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'inventory_recommendations.csv';
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: 12 }}>
        <FilterPanel data={inventory} filters={filters} onChange={(f) => { setFilters(f); setPage(0); }} />
        <button id="export-csv-btn" className="btn btn-primary" onClick={handleExport}>
          <Download size={16} />
          Export CSV
        </button>
      </div>

      <div className="glass-card animate-in">
        <div className="card-body" style={{ padding: '0' }}>
          <div className="data-table-wrapper" style={{ maxHeight: '70vh', overflow: 'auto' }}>
            <table className="data-table" id="inventory-table">
              <thead>
                <tr>
                  {COLUMNS.map(col => (
                    <th
                      key={col.key}
                      className={sortKey === col.key ? 'sorted' : ''}
                      onClick={() => col.sortable && handleSort(col.key)}
                    >
                      <span style={{ display: 'inline-flex', alignItems: 'center', gap: 4 }}>
                        {col.label}
                        {sortKey === col.key && (sortAsc ? <ChevronUp size={12} /> : <ChevronDown size={12} />)}
                      </span>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {pageData.map((row, i) => (
                  <tr key={row.id || i}>
                    {COLUMNS.map(col => (
                      <td key={col.key}>
                        {col.key === 'risk_category' ? (
                          <span className={`badge ${(row[col.key] || '').toLowerCase()}`}>
                            {row[col.key]}
                          </span>
                        ) : col.format ? (
                          col.format(row[col.key])
                        ) : (
                          row[col.key]
                        )}
                      </td>
                    ))}
                  </tr>
                ))}
                {pageData.length === 0 && (
                  <tr>
                    <td colSpan={COLUMNS.length} style={{ textAlign: 'center', padding: 40, color: 'var(--text-tertiary)' }}>
                      No data matches your filters
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {totalPages > 1 && (
        <div className="pagination">
          <button onClick={() => setPage(0)} disabled={page === 0}>First</button>
          <button onClick={() => setPage(p => p - 1)} disabled={page === 0}>Prev</button>
          <span>Page {page + 1} of {totalPages} · {sorted.length} rows</span>
          <button onClick={() => setPage(p => p + 1)} disabled={page >= totalPages - 1}>Next</button>
          <button onClick={() => setPage(totalPages - 1)} disabled={page >= totalPages - 1}>Last</button>
        </div>
      )}
    </div>
  );
}
