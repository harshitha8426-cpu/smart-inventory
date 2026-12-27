import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import './App.css'

type User = { id: number; name: string; email: string; role: string }
type Product = { id: number; sku: string; name: string; price: number | string; reorder_point: number; reorder_quantity: number; unit: string }
type Supplier = { id: number; name: string; email: string | null; phone: string | null; active: boolean }
type PurchaseOrder = { id: number; reference: string; supplier_id: number; status: string; items: unknown[] }

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

function App() {
  const [token, setToken] = useState(localStorage.getItem('stockflow_token') || '')
  const [user, setUser] = useState<User | null>(null)
  const [page, setPage] = useState('dashboard')
  const [email, setEmail] = useState('admin@example.com')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')

  async function api(path: string, options: RequestInit = {}) {
    const response = await fetch(`${API}${path}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...options.headers,
      },
    })
    if (!response.ok) {
      const body = await response.json().catch(() => ({ detail: 'Request failed' }))
      throw new Error(body.detail || 'Request failed')
    }
    return response.json()
  }

  useEffect(() => {
    if (!token) return
    api('/auth/me').then(setUser).catch(() => {
      localStorage.removeItem('stockflow_token')
      setToken('')
    })
  }, [token])

  async function handleLogin(event: FormEvent) {
    event.preventDefault()
    setError('')
    try {
      const response = await fetch(`${API}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      })
      const body = await response.json()
      if (!response.ok) throw new Error(body.detail || 'Login failed')
      localStorage.setItem('stockflow_token', body.access_token)
      setToken(body.access_token)
      setUser(body.user)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Login failed')
    }
  }

  function logout() {
    localStorage.removeItem('stockflow_token')
    setToken('')
    setUser(null)
  }

  if (!token) {
    return (
      <main className="login-page">
        <section className="login-card">
          <div className="brand-mark">SF</div>
          <h1>StockFlow</h1>
          <p>Inventory & supply chain management</p>
          <form onSubmit={handleLogin}>
            <label>Email
              <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
            </label>
            <label>Password
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
            </label>
            {error && <div className="alert error">{error}</div>}
            <button className="primary" type="submit">Sign in</button>
          </form>
        </section>
      </main>
    )
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><span className="brand-mark small">SF</span><strong>StockFlow</strong></div>
        <nav>
          {[
            ['dashboard', 'Dashboard'],
            ['products', 'Products'],
            ['suppliers', 'Suppliers'],
            ['orders', 'Purchase Orders'],
            ['audit', 'Audit History'],
          ].map(([id, label]) => (
            <button key={id} className={page === id ? 'active' : ''} onClick={() => setPage(id)}>
              {label}
            </button>
          ))}
        </nav>
        <button className="logout" onClick={logout}>Sign out</button>
      </aside>
      <main className="main">
        <header className="topbar">
          <div>
            <span className="eyebrow">Workspace</span>
            <h1>{page === 'dashboard' ? 'Overview' : page === 'orders' ? 'Purchase orders' : page[0].toUpperCase() + page.slice(1)}</h1>
          </div>
          <div className="profile"><span>{user?.name?.charAt(0) || 'A'}</span><div><strong>{user?.name}</strong><small>{user?.role}</small></div></div>
        </header>
        {page === 'dashboard' && <Dashboard api={api} />}
        {page === 'products' && <Products api={api} />}
        {page === 'suppliers' && <Suppliers api={api} />}
        {page === 'orders' && <Orders api={api} />}
        {page === 'audit' && <Audit api={api} />}
      </main>
    </div>
  )
}

type ApiFn = (path: string, options?: RequestInit) => Promise<any>

function Dashboard({ api }: { api: ApiFn }) {
  const [data, setData] = useState<any>(null)
  const [error, setError] = useState('')
  useEffect(() => {
    api('/reports/dashboard').then(setData).catch((e: Error) => setError(e.message))
  }, [])
  if (error) return <div className="alert error">{error}</div>
  if (!data) return <div className="loading">Loading dashboard...</div>
  return (
    <div>
      <div className="stat-grid">
        <Stat title="Active products" value={data.products} detail="Catalog items" />
        <Stat title="Suppliers" value={data.suppliers} detail="Active relationships" />
        <Stat title="Open purchase orders" value={data.open_orders} detail="Awaiting processing" />
        <Stat title="Stock value" value={`$${Number(data.stock_value).toLocaleString()}`} detail="Current valuation" />
      </div>
      <section className="panel">
        <div className="panel-head"><div><span className="eyebrow">Inventory health</span><h2>Low stock alerts</h2></div></div>
        {data.low_stock.length === 0 ? (
          <div className="empty-state"><strong>Inventory looks healthy</strong><p>No products are below their reorder point.</p></div>
        ) : (
          <div className="table-wrap"><table><thead><tr><th>SKU</th><th>Product</th><th>Available</th><th>Reorder point</th><th>Status</th></tr></thead>
            <tbody>{data.low_stock.map((item: any) => <tr key={item.id}><td>{item.sku}</td><td><strong>{item.name}</strong></td><td>{item.quantity}</td><td>{item.reorder_point}</td><td><span className="badge warning">Reorder</span></td></tr>)}</tbody>
          </table></div>
        )}
      </section>
    </div>
  )
}

function Stat({ title, value, detail }: { title: string; value: string | number; detail: string }) {
  return <section className="stat-card"><span>{title}</span><strong>{value}</strong><small>{detail}</small></section>
}

function Products({ api }: { api: ApiFn }) {
  const [items, setItems] = useState<Product[]>([])
  const [show, setShow] = useState(false)
  const [error, setError] = useState('')
  const load = () => api('/products').then(setItems).catch((e: Error) => setError(e.message))
  useEffect(() => { load() }, [])
  async function create(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    try {
      await api('/products', { method: 'POST', body: JSON.stringify({
        sku: form.get('sku'), name: form.get('name'), price: form.get('price'),
        reorder_point: Number(form.get('reorder_point')), reorder_quantity: Number(form.get('reorder_quantity')), unit: 'unit',
      }) })
      setShow(false); setError(''); load()
    } catch (e) { setError(e instanceof Error ? e.message : 'Failed') }
  }
  return (
    <section className="panel">
      <div className="panel-head"><div><span className="eyebrow">Catalog</span><h2>Products</h2></div><button className="primary" onClick={() => setShow(true)}>Add product</button></div>
      {error && <div className="alert error">{error}</div>}
      {show && <form className="inline-form" onSubmit={create}><input name="sku" placeholder="SKU" required /><input name="name" placeholder="Product name" required /><input name="price" type="number" min="0" step="0.01" placeholder="Unit price" required /><input name="reorder_point" type="number" min="0" placeholder="Reorder point" required /><input name="reorder_quantity" type="number" min="0" placeholder="Reorder quantity" required /><button className="primary">Save</button><button type="button" onClick={() => setShow(false)}>Cancel</button></form>}
      <div className="table-wrap"><table><thead><tr><th>SKU</th><th>Name</th><th>Price</th><th>Reorder point</th><th>Quantity</th></tr></thead><tbody>{items.map(item => <tr key={item.id}><td>{item.sku}</td><td><strong>{item.name}</strong></td><td>${Number(item.price).toFixed(2)}</td><td>{item.reorder_point}</td><td>{item.reorder_quantity}</td></tr>)}</tbody></table></div>
      {items.length === 0 && <div className="empty-state"><strong>No products yet</strong><p>Add the first item to your inventory catalog.</p></div>}
    </section>
  )
}

function Suppliers({ api }: { api: ApiFn }) {
  const [items, setItems] = useState<Supplier[]>([])
  const [show, setShow] = useState(false)
  const [error, setError] = useState('')
  const load = () => api('/suppliers').then(setItems).catch((e: Error) => setError(e.message))
  useEffect(() => { load() }, [])
  async function create(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    try {
      await api('/suppliers', { method: 'POST', body: JSON.stringify({ name: form.get('name'), email: form.get('email'), phone: form.get('phone') }) })
      setShow(false); load()
    } catch (e) { setError(e instanceof Error ? e.message : 'Failed') }
  }
  return <section className="panel"><div className="panel-head"><div><span className="eyebrow">Directory</span><h2>Suppliers</h2></div><button className="primary" onClick={() => setShow(true)}>Add supplier</button></div>
    {error && <div className="alert error">{error}</div>}
    {show && <form className="inline-form" onSubmit={create}><input name="name" placeholder="Supplier name" required /><input name="email" type="email" placeholder="Email" /><input name="phone" placeholder="Phone" /><button className="primary">Save</button><button type="button" onClick={() => setShow(false)}>Cancel</button></form>}
    <div className="table-wrap"><table><thead><tr><th>Name</th><th>Email</th><th>Phone</th><th>Status</th></tr></thead><tbody>{items.map(item => <tr key={item.id}><td><strong>{item.name}</strong></td><td>{item.email || '-'}</td><td>{item.phone || '-'}</td><td><span className="badge success">Active</span></td></tr>)}</tbody></table></div>
  </section>
}

function Orders({ api }: { api: ApiFn }) {
  const [items, setItems] = useState<PurchaseOrder[]>([])
  const [suppliers, setSuppliers] = useState<Supplier[]>([])
  const [products, setProducts] = useState<Product[]>([])
  const [show, setShow] = useState(false)
  const [error, setError] = useState('')
  const load = () => api('/purchase-orders').then(setItems).catch((e: Error) => setError(e.message))
  useEffect(() => { load(); api('/suppliers').then(setSuppliers); api('/products').then(setProducts) }, [])
  async function create(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    try {
      await api('/purchase-orders', { method: 'POST', body: JSON.stringify({
        supplier_id: Number(form.get('supplier')),
        items: [{ product_id: Number(form.get('product')), quantity: Number(form.get('quantity')), unit_cost: Number(form.get('unit_cost')) }],
      }) })
      setShow(false); load()
    } catch (e) { setError(e instanceof Error ? e.message : 'Failed') }
  }
  async function action(order: PurchaseOrder, next: 'submit' | 'approve' | 'receive') {
    try { await api(`/purchase-orders/${order.id}/${next}`, { method: 'POST' }); load() } catch (e) { setError(e instanceof Error ? e.message : 'Failed') }
  }
  return <section className="panel"><div className="panel-head"><div><span className="eyebrow">Procurement</span><h2>Purchase orders</h2></div><button className="primary" onClick={() => setShow(true)}>Create order</button></div>
    {error && <div className="alert error">{error}</div>}
    {show && <form className="inline-form" onSubmit={create}><select name="supplier" required><option value="">Supplier</option>{suppliers.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}</select><select name="product" required><option value="">Product</option>{products.map(p => <option key={p.id} value={p.id}>{p.name}</option>)}</select><input name="quantity" type="number" min="1" placeholder="Quantity" required /><input name="unit_cost" type="number" min="0" step="0.01" placeholder="Unit cost" required /><button className="primary">Create draft</button><button type="button" onClick={() => setShow(false)}>Cancel</button></form>}
    <div className="table-wrap"><table><thead><tr><th>Reference</th><th>Supplier</th><th>Status</th><th>Items</th><th>Action</th></tr></thead><tbody>{items.map(order => <tr key={order.id}><td><strong>{order.reference}</strong></td><td>{suppliers.find(s => s.id === order.supplier_id)?.name || order.supplier_id}</td><td><span className={`badge ${order.status === 'received' ? 'success' : 'neutral'}`}>{order.status.replace('_', ' ')}</span></td><td>{order.items.length}</td><td>{order.status === 'draft' ? <button onClick={() => action(order, 'submit')}>Submit</button> : order.status === 'submitted' ? <button onClick={() => action(order, 'approve')}>Approve</button> : ['approved', 'partially_received'].includes(order.status) ? <button onClick={() => action(order, 'receive')}>Receive</button> : '-'}</td></tr>)}</tbody></table></div>
  </section>
}

function Audit({ api }: { api: ApiFn }) {
  const [items, setItems] = useState<any[]>([])
  const [error, setError] = useState('')
  useEffect(() => { api('/audit').then(setItems).catch((e: Error) => setError(e.message)) }, [])
  return <section className="panel"><div className="panel-head"><div><span className="eyebrow">Governance</span><h2>Audit history</h2></div></div>{error && <div className="alert error">{error}</div>}<div className="table-wrap"><table><thead><tr><th>Time</th><th>Action</th><th>Entity</th><th>Details</th></tr></thead><tbody>{items.map(item => <tr key={item.id}><td>{new Date(item.created_at).toLocaleString()}</td><td><span className="badge neutral">{item.action}</span></td><td>{item.entity_type} #{item.entity_id}</td><td>{item.details}</td></tr>)}</tbody></table></div></section>
}

export default App
