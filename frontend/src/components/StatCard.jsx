import { ArrowDownRight, ArrowUpRight } from 'lucide-react';

export default function StatCard({ label, value, change, note, icon: Icon, tone = 'teal' }) {
  const positive = Number(change) >= 0;
  return (
    <article className="stat-card">
      <div className="stat-card-top">
        <span className={`stat-icon ${tone}`}><Icon size={19} strokeWidth={2} /></span>
        <span className="stat-label">{label}</span>
        {change !== undefined && (
          <span className={`trend ${positive ? 'trend-up' : 'trend-down'}`}>
            {positive ? <ArrowUpRight size={14} /> : <ArrowDownRight size={14} />}
            {Math.abs(Number(change)).toFixed(1)}%
          </span>
        )}
      </div>
      <div className="stat-value">{value}</div>
      <div className="stat-note">{note}</div>
    </article>
  );
}
