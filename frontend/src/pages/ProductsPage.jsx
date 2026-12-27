import { useEffect, useState } from 'react';
import { Edit3, Package, Plus, Search, Trash2 } from 'lucide-react';
import Modal from '../components/Modal';
import { request, queryString } from '../services/api';
import { currency, preciseCurrency } from '../utils/format';

const emptyProduct = {
  sku: '', name: '', category: '', description: '', price: '', cost: '', stock: 0, reorder_level: 10,
};

export default function ProductsPage({ onToast }) {
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('');
  const [editing, setEditing] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);

  async function loadProducts() {
    setLoading(true);
    try {
      const result = await request(`/products${queryString({ search, category })}`);
      setProducts(result.items);
      setCategories(result.categories);
      setError('');
    } catch (failure) {
      setError(failure.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { loadProducts(); }, [search, category]);

  async function saveProduct(event) {
    event.preventDefault();
    setBusy(true);
    setError('');
    const form = new FormData(event.currentTarget);
    const values = Object.fromEntries(form.entries());
    values.price = Number(values.price);
    values.cost = Number(values.cost);
    values.stock = Number(values.stock);
    values.reorder_level = Number(values.reorder_level);
    try {
      await request(editing?.id ? `/products/${editing.id}` : '/products', {
        method: editing?.id ? 'PUT' : 'POST',
        body: JSON.stringify(values),
      });
      setEditing(null);
      onToast(editing?.id ? 'Product updated.' : 'Product added.');
      await loadProducts();
    } catch (failure) {
      setError(failure.message);
    } finally {
      setBusy(false);
    }
  }

  async function deleteProduct(product) {
    if (!window.confirm(`Delete ${product.name}? Existing sales will keep their historical item details.`)) return;
    try {
      await request(`/products/${product.id}`, { method: 'DELETE' });
      onToast('Product deleted.');
      await loadProducts();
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
            <input aria-label="Search products" placeholder="Search products or SKU…" value={search}
              onChange={(event) => setSearch(event.target.value)} />
          </div>
          <div className="toolbar-actions">
            <select aria-label="Filter by category" className="select-control" value={category}
              onChange={(event) => setCategory(event.target.value)}>
              <option value="">All categories</option>
              {categories.map((item) => <option key={item} value={item}>{item}</option>)}
            </select>
            <button className="button button-primary" onClick={() => { setError(''); setEditing({ ...emptyProduct }); }}>
              <Plus size={17} /> Add product
            </button>
          </div>
        </div>
        {error && !editing && <div className="inline-error">{error}</div>}
        <div className="table-scroll">
          <table>
            <thead><tr><th>Product</th><th>Category</th><th>Price</th><th>Cost</th><th>Stock</th><th>Units sold</th><th /></tr></thead>
            <tbody>
              {products.map((product) => (
                <tr key={product.id}>
                  <td>
                    <div className="product-cell">
                      <span className="product-symbol"><Package size={18} /></span>
                      <span><strong>{product.name}</strong><small>{product.sku}</small></span>
                    </div>
                  </td>
                  <td><span className="category-tag">{product.category}</span></td>
                  <td>{preciseCurrency(product.price)}</td>
                  <td className="muted-cell">{preciseCurrency(product.cost)}</td>
                  <td><span className={product.stock <= product.reorder_level ? 'stock-low' : ''}>{product.stock}</span></td>
                  <td>{product.units_sold}</td>
                  <td>
                    <div className="row-actions">
                      <button className="icon-button" aria-label={`Edit ${product.name}`}
                        onClick={() => { setError(''); setEditing(product); }}><Edit3 size={16} /></button>
                      <button className="icon-button danger-icon" aria-label={`Delete ${product.name}`}
                        onClick={() => deleteProduct(product)}><Trash2 size={16} /></button>
                    </div>
                  </td>
                </tr>
              ))}
              {!loading && !products.length && <tr><td colSpan="7"><div className="empty-state">No products match your search.</div></td></tr>}
              {loading && !products.length && <tr><td colSpan="7"><div className="table-loading"><span className="spinner" /> Loading products…</div></td></tr>}
            </tbody>
          </table>
        </div>
        <div className="table-footer">{products.length} {products.length === 1 ? 'product' : 'products'}</div>
      </section>

      {editing && (
        <Modal title={editing.id ? 'Edit product' : 'Add a product'}
          description="Keep your product catalog and inventory up to date."
          onClose={() => setEditing(null)}>
          <form className="form-layout" onSubmit={saveProduct}>
            {error && <div className="form-error">{error}</div>}
            <label>Product name<input name="name" required maxLength="120" defaultValue={editing.name} placeholder="e.g. Ceramic pour-over set" /></label>
            <div className="form-row">
              <label>SKU<input name="sku" required maxLength="60" defaultValue={editing.sku} placeholder="SKU-1001" /></label>
              <label>Category<input name="category" required maxLength="80" defaultValue={editing.category} placeholder="Home & Living" /></label>
            </div>
            <label>Description<textarea name="description" rows="2" maxLength="1000" defaultValue={editing.description} /></label>
            <div className="form-row form-row-three">
              <label>Price<input name="price" type="number" min="0" step="0.01" required defaultValue={editing.price} /></label>
              <label>Cost<input name="cost" type="number" min="0" step="0.01" required defaultValue={editing.cost} /></label>
              <label>Stock<input name="stock" type="number" min="0" step="1" required defaultValue={editing.stock} /></label>
            </div>
            <label>Low stock threshold<input name="reorder_level" type="number" min="0" step="1" required defaultValue={editing.reorder_level} /></label>
            <div className="modal-actions">
              <button className="button button-secondary" type="button" onClick={() => setEditing(null)}>Cancel</button>
              <button className="button button-primary" disabled={busy}>{busy ? 'Saving…' : editing.id ? 'Save changes' : 'Add product'}</button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}
