import { useCallback, useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import api, { download, errorText } from '../api/api'
import DoorPicture from '../components/DoorPicture'
import Modal from '../components/Modal'
import Page from '../components/Page'
import { dateOf, inCentimeters, nameOf, sizeOf } from '../format'
import { ask, tell } from '../messages'
import { isPlainColor, swatchUrl } from '../webAssets'
import './AdminPanel.css'

const PAGE_SIZE = 20
const STATUSES = ['pending', 'approved', 'rejected', 'cancelled']

// Loads something from the API again whenever its address changes. reload() loads it once more.
function useLoaded(address) {
  const [result, setResult] = useState({})
  const [count, setCount] = useState(0)
  useEffect(() => {
    let current = true // an answer that comes too late is ignored
    api.get(address)
      .then(({ data }) => current && setResult({ address, data }))
      .catch((error) => current && setResult({ address, error: errorText(error) }))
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
  const { t } = useTranslation()
  if (pages < 2) return null
  return (
    <div className="admin-pages">
      <button type="button" className="button second small" disabled={page === 1} onClick={() => setPage(page - 1)}>{t('admin.previous')}</button>
      <span>{t('admin.page', { page, pages })}</span>
      <button type="button" className="button second small" disabled={page === pages} onClick={() => setPage(page + 1)}>{t('admin.next')}</button>
    </div>
  )
}

function Waiting({ error }) {
  const { t } = useTranslation()
  return error ? <div className="message wrong" role="alert">{error}</div> : <p className="empty" role="status">{t('app.loading')}</p>
}

// On a phone every row becomes a card, and each cell shows the title of its column
function Cell({ title, children }) {
  return <td data-title={title}><div>{children}</div></td>
}

function AnswerForm({ request, answer, onClose, onDone }) {
  const [comment, setComment] = useState('')
  const [error, setError] = useState('')
  const [sending, setSending] = useState(false)
  const { t } = useTranslation()
  const approve = answer === 'approved'

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSending(true)
    try {
      await api.patch(`/api/admin/projects/${request.id}/status`, { status: answer, comment: comment.trim() || null })
      onDone()
    } catch (err) {
      setError(errorText(err))
      setSending(false)
    }
  }

  return (
    <Modal title={t(approve ? 'admin.approveTitle' : 'admin.rejectTitle', { number: request.id })} onClose={onClose}>
      <p>{t('admin.final')}</p>
      <form onSubmit={handleSubmit}>
        <div className="field">
          <label htmlFor="answer-comment">{t(approve ? 'admin.comment' : 'admin.reason')}</label>
          <textarea id="answer-comment" rows="4" maxLength="2000" value={comment} onChange={(e) => setComment(e.target.value)} />
        </div>
        {error && <div className="message wrong" role="alert">{error}</div>}
        <div className="modal-actions">
          <button type="button" className="button second" onClick={onClose}>{t('app.cancel')}</button>
          <button type="submit" className={`button ${approve ? '' : 'danger'}`} disabled={sending || (!approve && !comment.trim())}>
            {t(approve ? 'admin.approve' : 'admin.reject')}
          </button>
        </div>
      </form>
    </Modal>
  )
}

// The name of a color, with the code of a plain one
function Color({ color, address }) {
  if (!address) return '-'
  return <>{nameOf(color) || address.split('/').pop()}{isPlainColor(address) && <bdi dir="ltr"> {address}</bdi>}</>
}

function RequestRow({ request, onAnswer }) {
  const { t } = useTranslation()
  const handleDownload = () => download(`/api/export/${request.id}/pdf`, `work_order_${request.id}.pdf`)
    .catch(() => tell(t('app.pdfFailed'), { wrong: true }))

  return (
    <tr>
      <Cell title={t('admin.request')}>
        <strong>{request.name}</strong>
        <small><bdi dir="ltr">#{request.id}</bdi>, {dateOf(request.created_at)}</small>
        <span className={`badge ${request.status}`}>{t(`status.${request.status}`)}</span>
      </Cell>
      <Cell title={t('admin.client')}>
        <strong>{request.company_name}</strong>
        <div>{request.client_full_name}</div>
        <bdi dir="ltr">{request.client_phone}</bdi>
        <small><bdi dir="ltr">{request.user_email}</bdi></small>
      </Cell>
      <Cell title={t('admin.door')}>
        <div className="admin-door">
          <DoorPicture request={request} />
          <div>
            <strong>{nameOf(request.door_design) || '-'}</strong>
            <div>{t('admin.doorColor', { color: '' })}<Color color={request.door_color} address={request.door_color_url} /></div>
            <div>{t('admin.frameColor', { color: '' })}<Color color={request.frame_color} address={request.frame_color_url} /></div>
          </div>
        </div>
      </Cell>
      <Cell title={t('admin.size')}>
        <strong>{t('admin.quantity', { number: request.quantity })}</strong>
        <div>{sizeOf(request)}</div>
        <div>{t('admin.frameDepth', { size: inCentimeters(request.frame_thickness) })}</div>
      </Cell>
      <Cell title={t('admin.delivery')}>
        {t(request.delivery_method === 'delivery' ? 'admin.deliver' : 'admin.pickup')}
        {request.delivery_method === 'delivery' && <small>{request.delivery_address}</small>}
      </Cell>
      <Cell title={t('admin.actions')}>
        <div className="admin-actions">
          {request.status === 'pending' && (
            <>
              <button type="button" className="button small" onClick={() => onAnswer(request, 'approved')}>{t('admin.approve')}</button>
              <button type="button" className="button second small danger" onClick={() => onAnswer(request, 'rejected')}>{t('admin.reject')}</button>
            </>
          )}
          <button type="button" className="button second small" aria-label={t('dashboard.pdf')} onClick={handleDownload}>PDF</button>
        </div>
        {request.rejection_reason && <small><bdi>{request.rejection_reason}</bdi></small>}
      </Cell>
    </tr>
  )
}

function RequestList({ status }) {
  const list = usePages(`/api/admin/projects?status=${status}`)
  const [question, setQuestion] = useState(null) // the request that is being answered
  const { t } = useTranslation()

  if (!list.items) return <Waiting error={list.error} />
  if (!list.items.length) return <p className="card empty">{t('admin.none')}</p>
  return (
    <>
      <div className="card admin-table">
        <table>
          <thead>
            <tr>{['request', 'client', 'door', 'size', 'delivery', 'actions'].map((name) => <th key={name}>{t(`admin.${name}`)}</th>)}</tr>
          </thead>
          <tbody>
            {list.items.map((request) => (
              <RequestRow key={request.id} request={request} onAnswer={(request, answer) => setQuestion({ request, answer })} />
            ))}
          </tbody>
        </table>
      </div>
      <Pages {...list} />
      {question && <AnswerForm {...question} onClose={() => setQuestion(null)} onDone={() => { setQuestion(null); list.reload() }} />}
    </>
  )
}

function Requests() {
  const [status, setStatus] = useState('pending')
  const { t } = useTranslation()
  return (
    <>
      <div className="admin-statuses" role="group" aria-label={t('admin.status')}>
        {STATUSES.map((value) => (
          <button key={value} type="button" className="button second small" aria-pressed={status === value} onClick={() => setStatus(value)}>{t(`status.${value}`)}</button>
        ))}
      </div>
      <RequestList key={status} status={status} />
    </>
  )
}

const NUMBERS = {
  totalRequests: 'total_projects', totalUsers: 'total_users', activeUsers: 'active_users', doorDesigns: 'total_door_designs',
  Colors: 'total_woods', frameDesigns: 'total_frame_designs', models: 'total_models',
}

function Statistics() {
  const { data: stats, error } = useLoaded('/api/admin/stats')
  const { t } = useTranslation()
  if (!stats) return <Waiting error={error} />
  return (
    <dl className="card admin-numbers">
      {Object.entries(NUMBERS).map(([title, key]) => <div key={key}><dt>{t(`admin.${title}`)}</dt><dd>{stats[key]}</dd></div>)}
    </dl>
  )
}

function Users() {
  const list = usePages('/api/admin/users')
  const { t } = useTranslation()

  const change = async (action) => {
    try {
      await action()
      list.reload()
    } catch (error) {
      tell(errorText(error), { wrong: true })
    }
  }
  const handleDelete = async (user) => {
    const question = { title: t('admin.deleteUser'), text: t('admin.deleteUserQuestion', { name: user.full_name }), yes: t('admin.delete') }
    if (await ask(question)) change(() => api.delete(`/api/admin/users/${user.id}`))
  }

  if (!list.items) return <Waiting error={list.error} />
  return (
    <>
      <div className="card admin-table">
        <table>
          <thead>
            <tr>{['name', 'email', 'phone', 'created', 'status', 'actions'].map((name) => <th key={name}>{t(`admin.${name}`)}</th>)}</tr>
          </thead>
          <tbody>
            {list.items.map((user) => (
              <tr key={user.id}>
                <Cell title={t('admin.name')}><strong>{user.full_name}</strong></Cell>
                <Cell title={t('admin.email')}><bdi dir="ltr">{user.email}</bdi></Cell>
                <Cell title={t('admin.phone')}><bdi dir="ltr">{user.phone_number || '-'}</bdi></Cell>
                <Cell title={t('admin.created')}>{dateOf(user.created_at)}</Cell>
                <Cell title={t('admin.status')}>
                  <span className={`badge ${user.is_active ? 'active' : ''}`}>{t(user.is_active ? 'admin.active' : 'admin.inactive')}</span>
                  {user.is_admin && <span className="badge">{t('admin.isAdmin')}</span>}
                </Cell>
                <Cell title={t('admin.actions')}>
                  {user.is_admin ? '-' : (
                    <div className="admin-actions">
                      <button type="button" className="button second small" onClick={() => change(() => api.patch(`/api/admin/users/${user.id}/toggle-active`))}>{t(user.is_active ? 'admin.deactivate' : 'admin.activate')}</button>
                      <button type="button" className="button second small danger" onClick={() => handleDelete(user)}>{t('admin.delete')}</button>
                    </div>
                  )}
                </Cell>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <Pages {...list} />
    </>
  )
}

const NEW_COLOR = { name: '', name_ar: '', name_fa: '', texture_url: '' }

function ColorForm({ onDone }) {
  const [color, setColor] = useState(NEW_COLOR)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const { t } = useTranslation()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await api.post('/api/woods/', color)
      setColor(NEW_COLOR)
      onDone()
    } catch (err) {
      setError(errorText(err))
    } finally {
      setLoading(false)
    }
  }

  const field = (name, label, options) => (
    <div className="field">
      <label htmlFor={`color-${name}`}>{label}</label>
      <input id={`color-${name}`} type="text" value={color[name]} onChange={(e) => setColor({ ...color, [name]: e.target.value })} {...options} />
    </div>
  )

  return (
    <form className="card color-form" onSubmit={handleSubmit}>
      <div className="color-names">
        {field('name', t('admin.colorName'), { required: true, maxLength: 100, dir: 'ltr' })}
        {field('name_ar', t('admin.colorNameAr'), { maxLength: 100, dir: 'rtl' })}
        {field('name_fa', t('admin.colorNameFa'), { maxLength: 100, dir: 'rtl' })}
      </div>
      <div className="color-code">
        {field('texture_url', t('admin.colorCode'), { required: true, dir: 'ltr' })}
        {/^#[0-9A-F]{6}$/i.test(color.texture_url.trim()) && <i style={{ backgroundColor: color.texture_url.trim() }} />}
      </div>
      {error && <div className="message wrong" role="alert">{error}</div>}
      <button type="submit" className="button" disabled={loading}>{t('admin.addColor')}</button>
      <small>{t('admin.colorHint')}</small>
    </form>
  )
}

function Colors() {
  const { data: woods, error, reload } = useLoaded('/api/woods/')
  const { t } = useTranslation()

  const handleDelete = async (wood) => {
    const question = { title: t('admin.deleteColor'), text: t('admin.deleteColorQuestion', { name: nameOf(wood) }), yes: t('admin.delete') }
    if (!await ask(question)) return
    try {
      await api.delete(`/api/woods/${wood.id}`)
      reload()
    } catch (err) {
      tell(errorText(err), { wrong: true })
    }
  }

  return (
    <>
      <ColorForm onDone={reload} />
      <h2 className="admin-subtitle">{t('admin.currentColors')}</h2>
      {!woods && <Waiting error={error} />}
      <div className="color-grid">
        {woods?.map((wood) => (
          <article key={wood.id} className="card color-card">
            {isPlainColor(wood.texture_url)
              ? <i style={{ backgroundColor: wood.texture_url }} />
              : <i style={{ backgroundImage: `url("${swatchUrl(wood.texture_url)}")` }} />}
            <h3>{nameOf(wood)}</h3>
            <small><bdi dir="ltr">{wood.texture_url.split('/').pop()}</bdi></small>
            <button type="button" className="button second small danger" onClick={() => handleDelete(wood)}>{t('admin.delete')}</button>
          </article>
        ))}
      </div>
    </>
  )
}

const TABS = { Requests, Statistics, Users, Colors }

function AdminPanel() {
  const [tab, setTab] = useState('Requests')
  const { t } = useTranslation()
  const Tab = TABS[tab]

  return (
    <Page>
      <div className="page-title"><h1>{t('admin.title')}</h1></div>
      <div className="tabs">
        {Object.keys(TABS).map((name) => (
          <button key={name} type="button" aria-pressed={tab === name} onClick={() => setTab(name)}>{t(`admin.${name}`)}</button>
        ))}
      </div>
      <Tab />
    </Page>
  )
}

export default AdminPanel
