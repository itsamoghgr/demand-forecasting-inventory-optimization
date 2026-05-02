import React from 'react';
import { getUniqueValues } from '../utils/dataLoader';

export default function FilterPanel({ data, filters, onChange }) {
  if (!data || data.length === 0) return null;

  const stores = getUniqueValues(data, 'store_id');
  const depts = getUniqueValues(data, 'dept_id');
  const cats = getUniqueValues(data, 'cat_id');

  return (
    <div className="filter-panel" id="filter-panel">
      <select
        id="filter-store"
        className="filter-select"
        value={filters.store || ''}
        onChange={(e) => onChange({ ...filters, store: e.target.value })}
      >
        <option value="">All Stores</option>
        {stores.map((s) => (
          <option key={s} value={s}>{s}</option>
        ))}
      </select>

      <select
        id="filter-dept"
        className="filter-select"
        value={filters.dept || ''}
        onChange={(e) => onChange({ ...filters, dept: e.target.value })}
      >
        <option value="">All Departments</option>
        {depts.map((d) => (
          <option key={d} value={d}>{d}</option>
        ))}
      </select>

      <select
        id="filter-cat"
        className="filter-select"
        value={filters.cat || ''}
        onChange={(e) => onChange({ ...filters, cat: e.target.value })}
      >
        <option value="">All Categories</option>
        {cats.map((c) => (
          <option key={c} value={c}>{c}</option>
        ))}
      </select>
    </div>
  );
}
