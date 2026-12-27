import { lazy, Suspense, useEffect, useMemo, useState } from 'react';
import {
  BarChart3, Bell, CalendarDays, ChevronDown, LayoutDashboard, Menu,
  Package, Search, ShoppingCart, UsersRound, X,
} from 'lucide-react';
import { dateDaysAgo, localDate } from './utils/format';
import { request } from './services/api';

const DashboardPage = lazy(() => import('./pages/DashboardPage'));
const ProductsPage = lazy(() => import('./pages/ProductsPage'));
const CustomersPage = lazy(() => import('./pages/CustomersPage'));
const SalesPage = lazy(() => import('./pages/SalesPage'));

const NAVIGATION = [
  { id: 'dashboard', label: 'Overview', icon: LayoutDashboard },
  { id: 'products', label: 'Products', icon: Package },
  { id: 'customers', label: 'Customers', icon: UsersRound },
  { id: 'sales', label: 'Sales', icon: ShoppingCart },
];

const PAGE_INFO = {
  dashboard: { title: 'Store overview', subtitle: 'Here’s what’s happening with your store today.' },
  products: { title: 'Products', subtitle: 'Manage your catalog, pricing and stock levels.' },
  customers: { title: 'Customers', subtitle: 'Get to know the people behind your business.' },
  sales: { title: 'Sales & orders', subtitle: 'Track transactions and export date-wise reports.' },
};

export default function App() {
  const [activePage, setActivePage] = useState('dashboard');
  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const [startDate, setStartDate] = useState(dateDaysAgo(29));
  const [endDate, setEndDate] = useState(localDate());
  const [toast, setToast] = useState('');
  const [apiStatus, setApiStatus] = useState('checking');
  const range = useMemo(() => ({ start_date: startDate, end_date: endDate }), [startDate, endDate]);
  const currentPage = PAGE_INFO[activePage];

  useEffect(() => {
    let active = true;
    const checkApi = () => request('/health')
      .then(() => { if (active) setApiStatus('connected'); })
      .catch(() => { if (active) setApiStatus('offline'); });
    checkApi();
    const timer = window.setInterval(checkApi, 30000);
    return () => { active = false; window.clearInterval(timer); };
  }, []);

  function notify(message) {
    setToast(message);
    window.clearTimeout(notify.timeout);
    notify.timeout = window.setTimeout(() => setToast(''), 3200);
  }

  function selectPage(page) {
    setActivePage(page);
    setMobileNavOpen(false);
  }

  return (
    <div className="app-shell">
      {mobileNavOpen && <button className="mobile-scrim" aria-label="Close menu" onClick={() => setMobileNavOpen(false)} />}
      <aside className={`sidebar${mobileNavOpen ? ' sidebar-open' : ''}`}>
        <div className="brand">
          <span className="brand-mark"><BarChart3 size={22} strokeWidth={2.5} /></span>
          <span className="brand-copy"><strong>retail<span>insights</span></strong><small>RETAIL ANALYTICS</small></span>
          <button className="sidebar-close icon-button" aria-label="Close menu" onClick={() => setMobileNavOpen(false)}><X size={19} /></button>
        </div>
        <div className="workspace-switcher">
          <span className="workspace-avatar">N</span>
          <span><strong>Northstar Goods</strong><small>Retail workspace</small></span>
          <ChevronDown size={15} />
        </div>
        <span className="nav-caption">WORKSPACE</span>
        <nav className="side-nav" aria-label="Main navigation">
          {NAVIGATION.map(({ id, label, icon: Icon }) => (
            <button key={id} className={`nav-item${activePage === id ? ' nav-item-active' : ''}`}
              onClick={() => selectPage(id)}>
              <Icon size={18} strokeWidth={1.9} />
              <span>{label}</span>
              {id === 'sales' && <span className="nav-count nav-count-live"><i />Live</span>}
            </button>
          ))}
        </nav>
        <div className="sidebar-spacer" />
        <div className="sidebar-note">
          <div className="note-icon"><BarChart3 size={17} /></div>
          <strong>Your store at a glance</strong>
          <p>Make confident decisions with your latest sales and customer insights.</p>
          <button onClick={() => selectPage('dashboard')}>Explore insights <span>→</span></button>
        </div>
        <div className="profile-card">
          <span className="profile-avatar">AJ</span>
          <span className="profile-copy"><strong>Alex Johnson</strong><small>Store administrator</small></span>
          <button className="icon-button profile-menu" aria-label="Account options"><ChevronDown size={16} /></button>
        </div>
      </aside>

      <main className="main-shell">
        <header className="topbar">
          <div className="topbar-title">
            <button className="mobile-menu icon-button" aria-label="Open menu" onClick={() => setMobileNavOpen(true)}><Menu size={21} /></button>
            <div>
              <div className="breadcrumbs"><span>Workspace</span><span className="breadcrumb-slash">/</span><strong>{currentPage.title}</strong></div>
              <h1>{currentPage.title}</h1>
              <p>{currentPage.subtitle}</p>
            </div>
          </div>
          <div className="topbar-actions">
            {(activePage === 'dashboard' || activePage === 'sales') && (
              <div className="date-range">
                <CalendarDays size={16} />
                <input aria-label="Start date" type="date" value={startDate} max={endDate}
                  onChange={(event) => setStartDate(event.target.value)} />
                <span>to</span>
                <input aria-label="End date" type="date" value={endDate} min={startDate} max={localDate()}
                  onChange={(event) => setEndDate(event.target.value)} />
              </div>
            )}
            <button className="header-icon-button" aria-label="Search" onClick={() => document.querySelector('input[aria-label^="Search"]')?.focus()}><Search size={18} /></button>
            <button className="header-icon-button notification-button" aria-label="Notifications"><Bell size={18} /><i /></button>
            <span className="header-avatar">AJ</span>
          </div>
        </header>

        <div className="page-heading-row">
          <div className="eyebrow"><span className="live-indicator" /> STORE PERFORMANCE <span className="eyebrow-divider">·</span> LAST UPDATED JUST NOW</div>
          <div className={`connection-state connection-${apiStatus}`}>
            <span /> {apiStatus === 'connected' ? 'Connected' : apiStatus === 'offline' ? 'API offline' : 'Connecting'}
          </div>
        </div>

        <Suspense fallback={<div className="loading-panel"><span className="spinner" /> Loading workspace…</div>}>
          {activePage === 'dashboard' && <DashboardPage range={range} />}
          {activePage === 'products' && <ProductsPage onToast={notify} />}
          {activePage === 'customers' && <CustomersPage onToast={notify} />}
          {activePage === 'sales' && <SalesPage range={range} onToast={notify} />}
        </Suspense>
      </main>
      {toast && <div className="toast-message" role="status">{toast}</div>}
    </div>
  );
}
