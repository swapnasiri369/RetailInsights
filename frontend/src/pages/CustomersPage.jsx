import { useEffect, useState } from 'react';
import { Edit3, MapPin, Plus, Search, Trash2, UsersRound } from 'lucide-react';
import Modal from '../components/Modal';
import { request, queryString } from '../services/api';
import { currency, initials, shortDate } from '../utils/format';

const emptyCustomer = {
  first_name: '', last_name: '', email: '', phone: '', city: '', state: '',
};

export default function CustomersPage({ onToast }) {
  const [customers, setCustomers] = useState([]);
  const [search, setSearch] = useState('');
  const [editing, setEditing] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);

  async function loadCustomers() {
    setLoading(true);
    try {
      const result = await request(`/customers${queryString({ search })}`);
      setCustomers(result.items);
      setError('');
    } catch (failure) {
      setError(failure.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { loadCustomers(); }, [search]);

  async function saveCustomer(event) {
    event.preventDefault();
    setBusy(true);
    setError('');
    const values = Object.fromEntries(new FormData(event.currentTarget).entries());
    try {
      await request(editing?.id ? `/customers/${editing.id}` : '/customers', {
        method: editing?.id ? 'PUT' : 'POST',
        body: JSON.stringify(values),
      });
      setEditing(null);
      onToast(editing?.id ? 'Customer updated.' : 'Customer added.');
      await loadCustomers();
    } catch (failure) {
      setError(failure.message);
    } finally {
      setBusy(false);
    }
  }

  async function deleteCustomer(customer) {
    if (!window.confirm(`Remove ${customer.first_name} ${customer.last_name}? Their sales history will be retained.`)) return;
    try {
      await request(`/customers/${customer.id}`, { method: 'DELETE' });
      onToast('Customer removed.');
      await loadCustomers();
    } catch (failure) {
      setError(failure.message);
    }
  }

  return (
    <div className="page-content">
      <section className="panel table-panel">
        <div className="table-toolbar">
          <div className="search-field">
            <Search size={17} />
            <input aria-label="Search customers" placeholder="Search name, email or city…" value={search}
              onChange={(event) => setSearch(event.target.value)} />
          </div>
          <div className="toolbar-actions">
            <span className="customer-count"><UsersRound size={16} /> {customers.length} customers</span>
            <button className="button button-primary" onClick={() => { setError(''); setEditing({ ...emptyCustomer }); }}>
              <Plus size={17} /> Add customer
            </button>
          </div>
        </div>
        {error && !editing && <div className="inline-error">{error}</div>}
        <div className="table-scroll">
          <table>
            <thead><tr><th>Customer</th><th>Location</th><th>Orders</th><th>Lifetime spend</th><th>Joined</th><th /></tr></thead>
            <tbody>
              {customers.map((customer) => (
                <tr key={customer.id}>
                  <td>
                    <div className="customer-cell">
                      <span className="avatar">{initials(`${customer.first_name} ${customer.last_name}`)}</span>
                      <span><strong>{customer.first_name} {customer.last_name}</strong><small>{customer.email}</small></span>
                    </div>
                  </td>
                  <td><span className="location-cell"><MapPin size={14} />{[customer.city, customer.state].filter(Boolean).join(', ') || '—'}</span></td>
                  <td>{customer.orders}</td>
                  <td><strong className="spend-cell">{currency(customer.spend)}</strong></td>
                  <td className="muted-cell">{shortDate(customer.joined_at)}</td>
                  <td><div className="row-actions">
                    <button className="icon-button" aria-label={`Edit ${customer.first_name} ${customer.last_name}`}
                      onClick={() => { setError(''); setEditing(customer); }}><Edit3 size={16} /></button>
                    <button className="icon-button danger-icon" aria-label={`Delete ${customer.first_name} ${customer.last_name}`}
                      onClick={() => deleteCustomer(customer)}><Trash2 size={16} /></button>
                  </div></td>
                </tr>
              ))}
              {!loading && !customers.length && <tr><td colSpan="6"><div className="empty-state">No customers match your search.</div></td></tr>}
              {loading && !customers.length && <tr><td colSpan="6"><div className="table-loading"><span className="spinner" /> Loading customers…</div></td></tr>}
            </tbody>
          </table>
        </div>
        <div className="table-footer">{customers.length} {customers.length === 1 ? 'customer' : 'customers'}</div>
      </section>

      {editing && (
        <Modal title={editing.id ? 'Edit customer' : 'Add a customer'}
          description="Customer profiles help you understand and serve your community."
          onClose={() => setEditing(null)}>
          <form className="form-layout" onSubmit={saveCustomer}>
            {error && <div className="form-error">{error}</div>}
            <div className="form-row">
              <label>First name<input name="first_name" required maxLength="80" defaultValue={editing.first_name} /></label>
              <label>Last name<input name="last_name" required maxLength="80" defaultValue={editing.last_name} /></label>
            </div>
            <label>Email address<input name="email" type="email" required maxLength="200" defaultValue={editing.email} /></label>
            <label>Phone number<input name="phone" type="tel" maxLength="40" defaultValue={editing.phone} /></label>
            <div className="form-row">
              <label>City<input name="city" maxLength="100" defaultValue={editing.city} /></label>
              <label>State / region<input name="state" maxLength="100" defaultValue={editing.state} /></label>
            </div>
            <div className="modal-actions">
              <button className="button button-secondary" type="button" onClick={() => setEditing(null)}>Cancel</button>
              <button className="button button-primary" disabled={busy}>{busy ? 'Saving…' : editing.id ? 'Save changes' : 'Add customer'}</button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}
