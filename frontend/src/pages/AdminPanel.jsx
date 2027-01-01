import { useCallback, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import api, { download } from '../api/api'
import { inCentimeters } from '../doorSizes'
import { isPlainColor, swatchUrl } from '../webAssets'
import './AdminPanel.css'

const PAGE_SIZE = 20
const STATUSES = { pending: 'Pending', approved: 'Approved', rejected: 'Rejected', cancelled: 'Cancelled' }
const reasonOf = (error) => error.response?.data?.detail || 'Please try again.'

// Loads something from the API again whenever its address changes. reload() loads it once more.
function useLoaded(address) {
  const [result, setResult] = useState({})
  const [count, setCount] = useState(0)
  useEffect(() => {
    let current = true // an answer that comes too late is ignored
    api.get(address)
      .then(({ data }) => current && setResult({ address, data }))
      .catch((error) => current && setResult({ address, error: `Could not load this list. ${reasonOf(error)}` }))
    return () => { current = false }
  }, [address, count])
  const reload = useCallback(() => setCount((number) => number + 1), [])
  return { ...(result.address === address ? result : {}), reload }
}

// A list that comes in pages of 20
function usePages(address) {
  const [page, setPage] = useState(1)
  const list = useLoaded(`${address}${address.includes('?') ? '&' : '?'}skip=${(page - 1) * PAGE_SIZE}&limit=${PAGE_SIZE}`)
  const pages = Math.max(1, Math.ceil((list.data?.total || 0) / PAGE_SIZE))
  useEffect(() => { if (list.data && page > pages) setPage(pages) }, [list.data, page, pages]) // the last entry of a page is gone
  return { ...list, items: list.data?.items, page, pages, setPage }
}

function Pages({ page, pages, setPage }) {
  if (pages < 2) return null
  return (
    <div className="admin-pages">
      <button className="btn-secondary" disabled={page === 1} onClick={() => setPage(page - 1)}>Previous</button>
      <span>Page {page} of {pages}</span>
      <button className="btn-secondary" disabled={page === pages} onClick={() => setPage(page + 1)}>Next</button>
    </div>
  )
}

function Message({ error }) {
  return <p className={error ? 'admin-error' : 'admin-note'} role={error ? 'alert' : 'status'}>{error || 'Loading...'}</p>
}

function StatusModal({ request, answer, onClose, onDone }) {
  const [comment, setComment] = useState('')
  const [error, setError] = useState('')
  const [sending, setSending] = useState(false)
  const approve = answer === 'approved'

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSending(true)
    try {
      await api.patch(`/api/admin/projects/${request.id}/status`, { status: answer, comment: comment.trim() || null })
      onDone()
    } catch (err) {
      setError(reasonOf(err))
      setSending(false)
    }
  }

  return (
    <div className="modal-overlay">
      <form className="modal-content" onSubmit={handleSubmit}>
        <h3>{approve ? 'Approve Request' : 'Reject Request'}</h3>
        <p>Are you sure you want to <strong>{approve ? 'approve' : 'reject'}</strong> request #{request.id}? This answer is final, and the customer gets it by email.</p>
        <label htmlFor="answer-comment">{approve ? 'Comment for the customer (optional)' : 'Reason for the customer'}</label>
        <textarea
          id="answer-comment"
          className="modal-textarea"
          rows="4"
          maxLength="2000"
          placeholder={approve ? 'e.g., We start production on Monday.' : 'e.g., This design is sold out.'}
          value={comment}
          onChange={(e) => setComment(e.target.value)}
        />
        {error && <Message error={error} />}
        <div className="modal-actions">
          <button type="button" onClick={onClose} className="btn-secondary">Cancel</button>
          <button type="submit" disabled={sending || (!approve && !comment.trim())} className={`btn-primary ${approve ? '' : 'btn-danger'}`}>
            Confirm {approve ? 'Approval' : 'Rejection'}
          </button>
        </div>
      </form>
    </div>
  )
}

function RequestRow({ request, onAnswer }) {
  const handleDownload = async () => {
    try {
      await download(`/api/export/${request.id}/pdf`, `work_order_${request.id}.pdf`)
    } catch {
      alert('Failed to download the PDF. Please try again.')
    }
  }

  return (
    <tr>
      <td className="cell-id">
        <strong>#{request.id}</strong><br />
        <span className={`status-badge status-${request.status}`}>{STATUSES[request.status] || request.status}</span>
        <small>{new Date(request.created_at).toLocaleDateString()}</small>
      </td>
      <td className="cell-info">
        <strong>{request.name}</strong>
        <small>User: {request.user_email}</small>
      </td>
      <td>
        <div>{request.company_name}</div>
        <div>{request.client_full_name}</div>
        <div>{request.client_phone}</div>
      </td>
      <td>
        <strong>{request.door_design_name || 'No design'}</strong>
        <div>Door: {request.door_color_name || 'None'}</div>
        <div>Frame: {request.frame_color_name || 'None'}</div>
      </td>
      <td>
        <div className="qty-highlight">Qty: {request.quantity}</div>
        <div>{[request.door_width, request.door_height, request.door_thickness].map(inCentimeters).join(' × ')}</div>
        <div>Frame depth: {inCentimeters(request.frame_thickness)}</div>
      </td>
      <td>
        {request.delivery_method === 'delivery' ? 'Delivery' : 'Pickup'}
        {request.delivery_method === 'delivery' && <div className="address-text">{request.delivery_address}</div>}
      </td>
      <td>
        <div className="row-actions">
          {request.status === 'pending' && (
            <>
              <button onClick={() => onAnswer(request, 'approved')} className="btn-small" title="Approve Request">Approve</button>
              <button onClick={() => onAnswer(request, 'rejected')} className="btn-small btn-danger" title="Reject Request">Reject</button>
            </>
          )}
          <button onClick={handleDownload} className="btn-secondary" title="Download PDF">PDF</button>
        </div>
        {request.rejection_reason && <small className="answer-comment">{request.rejection_reason}</small>}
      </td>
    </tr>
  )
}

function RequestList({ status }) {
  const list = usePages(`/api/admin/projects?status=${status}`)
  const [question, setQuestion] = useState(null) // the request that is being answered

  if (!list.items) return <Message error={list.error} />
  if (!list.items.length) return <p className="admin-note">No {STATUSES[status].toLowerCase()} requests.</p>
  return (
    <>
      <div className="admin-table-container">
        <table className="custom-projects-table">
          <thead>
            <tr><th>Request</th><th>Name</th><th>Client</th><th>Door</th><th>Size</th><th>Delivery</th><th>Actions</th></tr>
          </thead>
          <tbody>
            {list.items.map((request) => (
              <RequestRow key={request.id} request={request} onAnswer={(request, answer) => setQuestion({ request, answer })} />
            ))}
          </tbody>
        </table>
      </div>
      <Pages {...list} />
      {question && <StatusModal {...question} onClose={() => setQuestion(null)} onDone={() => { setQuestion(null); list.reload() }} />}
    </>
  )
}

function Requests() {
  const [status, setStatus] = useState('pending')
  return (
    <>
      <div className="admin-tabs status-tabs" role="group" aria-label="Status">
        {Object.entries(STATUSES).map(([value, name]) => (
          <button key={value} className={status === value ? 'active' : ''} aria-pressed={status === value} onClick={() => setStatus(value)}>{name}</button>
        ))}
      </div>
      <RequestList key={status} status={status} />
    </>
  )
}

function Statistics() {
  const { data: stats, error } = useLoaded('/api/admin/stats')
  if (!stats) return <Message error={error} />
  return (
    <div className="stats-grid">
      <div className="stat-card"><h3>Total Users</h3><p className="stat-value">{stats.total_users}</p></div>
      <div className="stat-card"><h3>Active Users</h3><p className="stat-value">{stats.active_users}</p></div>
      <div className="stat-card"><h3>Total Requests</h3><p className="stat-value">{stats.total_projects}</p></div>
      <div className="stat-card"><h3>Colors</h3><p className="stat-value">{stats.total_woods}</p></div>
      <div className="stat-card"><h3>Door Designs</h3><p className="stat-value">{stats.total_door_designs}</p></div>
      <div className="stat-card"><h3>Frame Designs</h3><p className="stat-value">{stats.total_frame_designs}</p></div>
      <div className="stat-card"><h3>3D Models</h3><p className="stat-value">{stats.total_models}</p></div>
    </div>
  )
}

function Users() {
  const list = usePages('/api/admin/users')

  const change = async (action) => {
    try {
      await action()
      list.reload()
    } catch (error) {
      alert(reasonOf(error))
    }
  }
  const handleDelete = (id) => {
    if (confirm('Are you sure you want to delete this user?')) change(() => api.delete(`/api/admin/users/${id}`))
  }

  if (!list.items) return <Message error={list.error} />
  return (
    <>
      <div className="admin-table-container">
        <table className="admin-table">
          <thead>
            <tr><th>ID</th><th>Name</th><th>Email</th><th>Phone</th><th>Status</th><th>Admin</th><th>Created</th><th>Actions</th></tr>
          </thead>
          <tbody>
            {list.items.map((u) => (
              <tr key={u.id}>
                <td>{u.id}</td><td>{u.full_name}</td><td>{u.email}</td><td>{u.phone_number || '-'}</td>
                <td><span className={u.is_active ? 'status-active' : 'status-inactive'}>{u.is_active ? 'Active' : 'Inactive'}</span></td>
                <td>{u.is_admin ? 'Yes' : 'No'}</td><td>{new Date(u.created_at).toLocaleDateString()}</td>
                <td>
                  {!u.is_admin && (
                    <div className="row-actions">
                      <button onClick={() => change(() => api.patch(`/api/admin/users/${u.id}/toggle-active`))} className="btn-small">{u.is_active ? 'Deactivate' : 'Activate'}</button>
                      <button onClick={() => handleDelete(u.id)} className="btn-small btn-danger">Delete</button>
                    </div>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <Pages {...list} />
    </>
  )
}

function WoodCreateForm({ onSuccess }) {
  const [name, setName] = useState('')
  const [textureUrl, setTextureUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const isHexColor = (str) => /^#[0-9A-F]{6}$/i.test(str.trim())

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await api.post('/api/woods/', { name, texture_url: textureUrl })
      setName('')
      setTextureUrl('')
      onSuccess()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to add the color')
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      {error && <div style={{ color: 'red', padding: '0.5rem', background: '#ffe0e0', borderRadius: '4px' }}>{error}</div>}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
        <label htmlFor="color-name">Color Name:</label>
        <input id="color-name" maxLength="100" type="text" value={name} onChange={(e) => setName(e.target.value)} required style={{ padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }} />
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
        <label htmlFor="color-value">Color code, for example #5D4037, or the address of a photo in /design/colors/:</label>
        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
          <input id="color-value" type="text" value={textureUrl} onChange={(e) => setTextureUrl(e.target.value)} required style={{ flex: 1, padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }} />
          {isHexColor(textureUrl) && (
            <div style={{ width: '50px', height: '50px', backgroundColor: textureUrl, border: '2px solid #ddd', borderRadius: '4px', flexShrink: 0 }} />
          )}
        </div>
      </div>
      <button type="submit" disabled={loading} className="btn-primary" style={{ alignSelf: 'flex-start' }}>{loading ? 'Creating...' : 'Add Color'}</button>
    </form>
  )
}

function Colors() {
  const { data: woods, error, reload } = useLoaded('/api/woods/')

  const handleDelete = async (id) => {
    if (!confirm('Are you sure you want to delete this color?')) return
    try {
      await api.delete(`/api/woods/${id}`)
      reload()
    } catch (err) {
      alert(reasonOf(err))
    }
  }

  return (
    <div className="woods-admin">
      <div style={{ marginBottom: '2rem', background: 'white', padding: '1.5rem', borderRadius: '8px', boxShadow: '0 2px 4px rgba(0,0,0,0.1)' }}>
        <h3 style={{ marginTop: 0 }}>Add New Color</h3>
        <WoodCreateForm onSuccess={reload} />
      </div>
      <h3>Existing Colors</h3>
      {!woods && <Message error={error} />}
      <div className="woods-grid">
        {woods?.map((wood) => (
          <div key={wood.id} className="wood-admin-card">
            {isPlainColor(wood.texture_url) ? (
              <div style={{ width: '100%', height: '120px', backgroundColor: wood.texture_url, border: '2px solid #ddd', borderRadius: '4px', marginBottom: '0.5rem' }} />
            ) : (
              <img src={swatchUrl(wood.texture_url)} alt={wood.name} onError={(e) => { e.target.style.display = 'none' }} />
            )}
            <h4>{wood.name}</h4>
            <small style={{ color: '#666', display: 'block', marginBottom: '0.5rem', overflowWrap: 'anywhere' }}>{wood.texture_url}</small>
            <button onClick={() => handleDelete(wood.id)} className="btn-small btn-danger">Delete</button>
          </div>
        ))}
      </div>
    </div>
  )
}

const TABS = { Requests, Statistics, Users, Colors }

function AdminPanel() {
  const [tab, setTab] = useState('Requests')
  const navigate = useNavigate()
  const logout = useAuthStore((state) => state.logout)
  const Tab = TABS[tab]

  return (
    <div className="admin-panel">
      <header className="admin-header">
        <h1>Admin Panel</h1>
        <div className="header-actions">
          <button onClick={() => navigate('/dashboard')} className="btn-secondary">Back to Dashboard</button>
          <button onClick={logout} className="btn-secondary">Logout</button>
        </div>
      </header>

      <div className="admin-tabs main-tabs">
        {Object.keys(TABS).map((name) => (
          <button key={name} className={tab === name ? 'active' : ''} onClick={() => setTab(name)}>{name}</button>
        ))}
      </div>

      <Tab />
    </div>
  )
}

export default AdminPanel
