import { useEffect, useState } from 'react';
import {
  Area, AreaChart, Bar, BarChart, CartesianGrid, Cell, Pie, PieChart,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts';
import { ArrowUpRight, BadgeDollarSign, ShoppingBag, Users, Wallet } from 'lucide-react';
import { request, queryString } from '../services/api';
import { compactCurrency, currency, initials, preciseCurrency, shortDate } from '../utils/format';
import StatCard from '../components/StatCard';

const COLORS = ['#16a795', '#5468d4', '#f1a345', '#d979a5', '#8291a8'];

export default function DashboardPage({ range }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError('');
    request(`/dashboard${queryString(range)}`)
      .then((result) => { if (active) setData(result); })
      .catch((failure) => { if (active) setError(failure.message); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [range]);

  if (loading && !data) return <div className="loading-panel"><span className="spinner" /> Loading your retail overview…</div>;
  if (error && !data) return <div className="error-panel"><strong>Couldn’t load dashboard</strong><span>{error}</span></div>;
  if (!data) return null;

  const { summary, sales_trend: trend, top_products: topProducts, categories, recent_sales: recentSales } = data;
  const trendData = trend.map((point) => ({
    ...point,
    label: new Intl.DateTimeFormat('en-US', { month: 'short', day: 'numeric' })
      .format(new Date(`${point.day}T12:00:00`)),
  }));

  return (
    <div className="page-content">
      {error && <div className="inline-error">{error}</div>}
      <section className="stats-grid">
        <StatCard label="Total revenue" value={currency(summary.revenue)}
          change={summary.changes.revenue} note="vs. previous period" icon={BadgeDollarSign} />
        <StatCard label="Gross profit" value={currency(summary.profit)}
          change={summary.changes.profit} note="vs. previous period" icon={Wallet} tone="blue" />
        <StatCard label="Orders" value={summary.orders.toLocaleString()}
          change={summary.changes.orders} note={`${summary.average_order_value ? currency(summary.average_order_value) : '$0'} average order`}
          icon={ShoppingBag} tone="orange" />
        <StatCard label="Customers" value={summary.customers.toLocaleString()}
          note={`${summary.new_customers} joined in this period`} icon={Users} tone="purple" />
      </section>

      <section className="chart-grid">
        <article className="panel chart-panel trend-panel">
          <div className="panel-heading">
            <div>
              <h2>Sales performance</h2>
              <p>Revenue and profit over time</p>
            </div>
            <span className="legend-inline"><i className="legend-dot revenue-dot" /> Revenue <i className="legend-dot profit-dot" /> Profit</span>
          </div>
          <div className="chart-wrap">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trendData} margin={{ top: 12, right: 12, left: 0, bottom: 0 }}>
                <defs>
                  <linearGradient id="revenueFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#16a795" stopOpacity={0.2} />
                    <stop offset="95%" stopColor="#16a795" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="profitFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#596dd6" stopOpacity={0.14} />
                    <stop offset="95%" stopColor="#596dd6" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="#edf0f4" vertical={false} />
                <XAxis dataKey="label" axisLine={false} tickLine={false} tick={{ fill: '#8993a3', fontSize: 11 }}
                  interval={Math.max(Math.floor(trendData.length / 7), 0)} />
                <YAxis axisLine={false} tickLine={false} tick={{ fill: '#8993a3', fontSize: 11 }}
                  tickFormatter={compactCurrency} width={58} />
                <Tooltip formatter={(value, name) => [preciseCurrency(value), name === 'revenue' ? 'Revenue' : 'Profit']}
                  labelStyle={{ color: '#242d3d', fontWeight: 700 }} contentStyle={{ border: '1px solid #e8ebf0', borderRadius: 10 }} />
                <Area type="monotone" dataKey="revenue" stroke="#16a795" strokeWidth={2.5} fill="url(#revenueFill)" />
                <Area type="monotone" dataKey="profit" stroke="#596dd6" strokeWidth={2} fill="url(#profitFill)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </article>

        <article className="panel chart-panel category-panel">
          <div className="panel-heading">
            <div><h2>Revenue by category</h2><p>Category contribution</p></div>
          </div>
          {categories.length ? (
            <>
              <div className="donut-wrap">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={categories} dataKey="value" nameKey="name" innerRadius={65} outerRadius={91}
                      paddingAngle={4} stroke="none">
                      {categories.map((entry, index) => <Cell key={entry.name} fill={COLORS[index % COLORS.length]} />)}
                    </Pie>
                    <Tooltip formatter={(value) => preciseCurrency(value)} />
                  </PieChart>
                </ResponsiveContainer>
                <div className="donut-center"><strong>{categories.length}</strong><span>categories</span></div>
              </div>
              <div className="category-legend">
                {categories.slice(0, 4).map((item, index) => (
                  <div className="category-legend-row" key={item.name}>
                    <span><i className="legend-dot" style={{ background: COLORS[index % COLORS.length] }} />{item.name}</span>
                    <strong>{currency(item.value)}</strong>
                  </div>
                ))}
              </div>
            </>
          ) : <div className="empty-state compact-empty">No sales in this period yet.</div>}
        </article>
      </section>

      <section className="detail-grid">
        <article className="panel">
          <div className="panel-heading">
            <div><h2>Top products</h2><p>Best performers in the selected period</p></div>
            <span className="panel-chip"><ArrowUpRight size={14} /> By revenue</span>
          </div>
          {topProducts.length ? (
            <div className="bar-chart-wrap">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={topProducts} layout="vertical" margin={{ top: 2, right: 14, left: 8, bottom: 2 }}>
                  <CartesianGrid stroke="#edf0f4" horizontal={false} />
                  <XAxis type="number" axisLine={false} tickLine={false} tick={{ fill: '#8993a3', fontSize: 11 }}
                    tickFormatter={compactCurrency} />
                  <YAxis type="category" dataKey="name" axisLine={false} tickLine={false}
                    tick={{ fill: '#626d7e', fontSize: 11 }} width={132} />
                  <Tooltip formatter={(value) => [preciseCurrency(value), 'Revenue']} />
                  <Bar dataKey="revenue" fill="#16a795" radius={[0, 5, 5, 0]} barSize={16} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : <div className="empty-state compact-empty">No product sales in this period yet.</div>}
        </article>

        <article className="panel recent-panel">
          <div className="panel-heading">
            <div><h2>Recent orders</h2><p>Latest activity across your store</p></div>
          </div>
          <div className="recent-list">
            {recentSales.map((sale) => (
              <div className="recent-row" key={sale.id}>
                <span className="avatar avatar-small">{initials(sale.customer_name || 'Guest')}</span>
                <div className="recent-customer">
                  <strong>{sale.customer_name || 'Guest checkout'}</strong>
                  <span>Order #{sale.id} · {shortDate(sale.order_date)}</span>
                </div>
                <div className="recent-total">
                  <strong>{currency(sale.total)}</strong>
                  <span className={`status-pill status-${sale.status}`}>{sale.status}</span>
                </div>
              </div>
            ))}
            {!recentSales.length && <div className="empty-state compact-empty">No orders recorded yet.</div>}
          </div>
        </article>
      </section>
    </div>
  );
}
