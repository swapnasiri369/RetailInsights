import { useEffect, useMemo, useState } from 'react';
import { Download, Plus, Search, ShoppingBag } from 'lucide-react';
import Modal from '../components/Modal';
import { request, queryString } from '../services/api';
import { currency, localDate, preciseCurrency, shortDate } from '../utils/format';

export default function SalesPage({ range, onToast }) {
  const [sales, setSales] = useState([]);
  const [products, setProducts] = useState([]);
  const [customers, setCustomers] = useState([]);
  const [search, setSearch] = useState('');
  const [status, setStatus] = useState('all');
  const [showForm, setShowForm] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  async function loadSales() {
    setLoading(true);
    try {
      const result = await request(`/sales${queryString({
        ...range, status, search,
      })}`);
      setSales(result.items);
      setError('');
    } catch (failure) {
      setError(failure.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { loadSales(); }, [range, status, search]);
  useEffect(() => {
    Promise.all([request('/products'), request('/customers')])
      .then(([productData, customerData]) => {
        setProducts(productData.items);
        setCustomers(customerData.items);
      })
      .catch((failure) => setError(failure.message));
  }, []);

  const totals = useMemo(() => sales.reduce((result, sale) => ({
    revenue: result.revenue + (sale.status === 'cancelled' ? 0 : Number(sale.total)),
    orders: result.orders + (sale.status === 'cancelled' ? 0 : 1),
  }), { revenue: 0, orders: 0 }), [sales]);

  async function createSale(event, items) {
    event.preventDefault();
    setSaving(true);
    setError('');
    const form = new FormData(event.currentTarget);
    try {
      await request('/sales', {
        method: 'POST',
        body: JSON.stringify({
          customer_id: form.get('customer_id') ? Number(form.get('customer_id')) : null,
          order_date: form.get('order_date'),
          items: items.map((item) => ({ product_id: item.product_id, quantity: item.quantity })),
        }),
      });
      setShowForm(false);
      onToast('Sale recorded and inventory updated.');
      await loadSales();
    } catch (failure) {
      setError(failure.message);
    } finally {
      setSaving(false);
    }
  }

  async function updateStatus(sale, nextStatus) {
    try {
      await request(`/sales/${sale.id}`, {
        method: 'PATCH',
        body: JSON.stringify({ status: nextStatus }),
      });
      onToast(`Order #${sale.id} marked ${nextStatus}.`);
      await loadSales();
    } catch (failure) {
      setError(failure.message);
    }
  }

  function exportReport() {
    const headers = ['Order', 'Date', 'Customer', 'Status', 'Units', 'Revenue', 'Profit'];
    const records = sales.map((sale) => [
      sale.id, sale.order_date, sale.customer_name || 'Guest checkout',
      sale.status, sale.units, Number(sale.total).toFixed(2), Number(sale.profit).toFixed(2),
    ]);
    const csv = [headers, ...records]
      .map((row) => row.map((value) => `"${String(value).replaceAll('"', '""')}"`).join(','))
      .join('\r\n');
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = `retailinsights-sales-${range.start_date}-${range.end_date}.csv`;
    link.click();
    URL.revokeObjectURL(url);
    onToast('Sales report exported.');
  }

  return (
    <div className="page-content">
      <section className="sales-summary-row">
        <article className="sales-summary-card">
          <span className="sales-summary-icon"><ShoppingBag size={18} /></span>
          <div><small>Matching orders</small><strong>{totals.orders.toLocaleString()}</strong></div>
        </article>
        <article className="sales-summary-card">
          <span className="sales-summary-icon sales-summary-icon-blue"><Download size={18} /></span>
          <div><small>Net sales shown</small><strong>{currency(totals.revenue)}</strong></div>
        </article>
        <div className="sales-summary-caption">Cancelled orders are excluded from totals.</div>
      </section>

      <section className="panel table-panel">
        <div className="table-toolbar">
          <div className="search-field">
            <Search size={17} />
            <input aria-label="Search sales" placeholder="Search order or customer…" value={search}
              onChange={(event) => setSearch(event.target.value)} />
          </div>
          <div className="toolbar-actions">
            <select aria-label="Filter sales status" className="select-control" value={status}
              onChange={(event) => setStatus(event.target.value)}>
              <option value="all">All statuses</option>
              <option value="completed">Completed</option>
              <option value="pending">Pending</option>
              <option value="cancelled">Cancelled</option>
            </select>
            <button className="button button-secondary" onClick={exportReport}><Download size={16} /> Export CSV</button>
            <button className="button button-primary" onClick={() => { setError(''); setShowForm(true); }}>
              <Plus size={17} /> Record sale
            </button>
          </div>
        </div>
        {error && !showForm && <div className="inline-error">{error}</div>}
        <div className="table-scroll">
          <table>
            <thead><tr><th>Order</th><th>Customer</th><th>Date</th><th>Items</th><th>Total</th><th>Profit</th><th>Status</th></tr></thead>
            <tbody>
              {sales.map((sale) => (
                <tr key={sale.id}>
                  <td><strong className="order-id">#{sale.id}</strong></td>
                  <td><span className="sales-customer">{sale.customer_name || 'Guest checkout'}</span>
                    {sale.customer_email && <small className="table-subtext">{sale.customer_email}</small>}</td>
                  <td className="muted-cell">{shortDate(sale.order_date)}</td>
                  <td>{sale.units} units</td>
                  <td><strong>{preciseCurrency(sale.total)}</strong></td>
                  <td className="muted-cell">{preciseCurrency(sale.profit)}</td>
                  <td>
                    <select aria-label={`Update order ${sale.id} status`}
                      className={`status-select status-${sale.status}`} value={sale.status}
                      onChange={(event) => updateStatus(sale, event.target.value)}>
                      <option value="completed" disabled={sale.status === 'cancelled'}>Completed</option>
                      <option value="pending" disabled={sale.status === 'cancelled'}>Pending</option>
                      <option value="cancelled">Cancelled</option>
                    </select>
                  </td>
                </tr>
              ))}
              {!loading && !sales.length && <tr><td colSpan="7"><div className="empty-state">No sales found for this period.</div></td></tr>}
              {loading && !sales.length && <tr><td colSpan="7"><div className="table-loading"><span className="spinner" /> Loading sales…</div></td></tr>}
            </tbody>
          </table>
        </div>
        <div className="table-footer">Showing {sales.length} {sales.length === 1 ? 'order' : 'orders'} · {shortDate(range.start_date)} – {shortDate(range.end_date)}</div>
      </section>

      {showForm && (
        <SaleComposer customers={customers} products={products} saving={saving} error={error}
          onClose={() => setShowForm(false)} onSubmit={createSale} />
      )}
    </div>
  );
}

function SaleComposer({ customers, products, saving, error, onClose, onSubmit }) {
  const [items, setItems] = useState([]);
  const [selectedProduct, setSelectedProduct] = useState('');
  const [quantity, setQuantity] = useState(1);
  const [localError, setLocalError] = useState('');
  const total = items.reduce((sum, item) => sum + item.price * item.quantity, 0);
  const stock = products.find((product) => product.id === Number(selectedProduct))?.stock || 0;

  function addItem() {
    const product = products.find((entry) => entry.id === Number(selectedProduct));
    const count = Number(quantity);
    if (!product) return setLocalError('Choose a product to add.');
    if (!Number.isInteger(count) || count < 1) return setLocalError('Quantity must be at least one.');
    const current = items.find((item) => item.product_id === product.id)?.quantity || 0;
    if (current + count > product.stock) return setLocalError(`Only ${product.stock} units are available.`);
    setItems((existing) => {
      const found = existing.find((item) => item.product_id === product.id);
      if (found) return existing.map((item) => item.product_id === product.id
        ? { ...item, quantity: item.quantity + count } : item);
      return [...existing, {
        product_id: product.id, name: product.name, price: product.price,
        stock: product.stock, quantity: count,
      }];
    });
    setLocalError('');
    setQuantity(1);
  }

  return (
    <Modal title="Record a sale" description="Add purchased items to record revenue and update inventory."
      onClose={onClose} wide>
      <form className="form-layout" onSubmit={(event) => onSubmit(event, items)}>
        {(error || localError) && <div className="form-error">{localError || error}</div>}
        <div className="form-row">
          <label>Customer
            <select name="customer_id" defaultValue="">
              <option value="">Guest checkout</option>
              {customers.map((customer) => <option key={customer.id} value={customer.id}>
                {customer.first_name} {customer.last_name} · {customer.email}
              </option>)}
            </select>
          </label>
          <label>Order date<input name="order_date" type="date" required defaultValue={localDate()} /></label>
        </div>
        <div className="sale-item-adder">
          <label>Product
            <select value={selectedProduct} onChange={(event) => setSelectedProduct(event.target.value)}>
              <option value="">Select a product</option>
              {products.map((product) => <option key={product.id} value={product.id} disabled={product.stock < 1}>
                {product.name} · {currency(product.price)} · {product.stock} in stock
              </option>)}
            </select>
          </label>
          <label className="quantity-field">Qty<input type="number" min="1" max={stock || undefined}
            value={quantity} onChange={(event) => setQuantity(event.target.value)} /></label>
          <button className="button button-secondary add-line-button" type="button" onClick={addItem}>Add item</button>
        </div>
        {!!items.length && (
          <div className="sale-cart">
            {items.map((item) => (
              <div className="sale-cart-row" key={item.product_id}>
                <span>{item.name}<small>{preciseCurrency(item.price)} each</small></span>
                <strong>{item.quantity} × {preciseCurrency(item.price)}</strong>
                <strong>{preciseCurrency(item.quantity * item.price)}</strong>
                <button type="button" className="text-button" onClick={() => setItems((current) => current.filter((line) => line.product_id !== item.product_id))}>Remove</button>
              </div>
            ))}
            <div className="sale-cart-total"><span>Sale total</span><strong>{preciseCurrency(total)}</strong></div>
          </div>
        )}
        {!items.length && <div className="cart-empty">Add at least one product to this sale.</div>}
        <div className="modal-actions">
          <button className="button button-secondary" type="button" onClick={onClose}>Cancel</button>
          <button className="button button-primary" disabled={saving || !items.length}>{saving ? 'Recording…' : 'Record sale'}</button>
        </div>
      </form>
    </Modal>
  );
}
