import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import api, { download, errorText } from '../api/api'
import DoorPicture from '../components/DoorPicture'
import Page from '../components/Page'
import { dateOf, nameOf, sizeOf } from '../format'
import { ask, tell } from '../messages'
import './Dashboard.css'

const MOST_REQUESTS = 10

function RequestCard({ request, reload }) {
  const navigate = useNavigate()
  const { t } = useTranslation()
  const pending = request.status === 'pending'

  const change = async (action) => {
    try {
      await action()
      reload()
    } catch (error) {
      tell(errorText(error), { wrong: true })
    }
  }

  const handleCancel = async () => {
    const question = { title: t('dashboard.cancel'), text: t('dashboard.cancelQuestion'), yes: t('dashboard.cancel'), no: t('dashboard.keep') }
    if (await ask(question)) change(() => api.patch(`/api/projects/${request.id}/cancel`))
  }

  const handleDelete = async () => {
    const text = { pending: 'deletePending', approved: 'deleteApproved' }[request.status] || 'deleteQuestion'
    const question = { title: t('dashboard.deleteTitle'), text: t(`dashboard.${text}`), yes: t('dashboard.delete'), no: t('dashboard.keep') }
    if (await ask(question)) change(() => api.delete(`/api/projects/${request.id}`))
  }

  const handleDownload = () => download(`/api/export/${request.id}/pdf`, `work_order_${request.id}.pdf`)
    .catch(() => tell(t('app.pdfFailed'), { wrong: true }))

  const details = [
    [t('request.design'), nameOf(request.door_design)],
    [t('request.doorColor'), nameOf(request.door_color)],
    [t('request.frameColor'), nameOf(request.frame_color)],
    [t('request.size'), sizeOf(request)],
    [t('request.quantity'), request.quantity],
    [t('request.company'), request.company_name],
    [t('request.contact'), request.client_full_name],
  ]

  return (
    <article className="card request-card">
      <div className="request-door"><DoorPicture request={request} /></div>
      <div className="request-text">
        <header>
          <h2>{request.name}</h2>
          <span className={`badge ${request.status}`}>{t(`status.${request.status}`)}</span>
        </header>
        <p className="request-date">{t('dashboard.sent', { date: dateOf(request.created_at) })}</p>
        <dl>
          {details.filter(([, value]) => value).map(([label, value]) => (
            <div key={label}><dt>{label}</dt><dd>{value}</dd></div>
          ))}
        </dl>
        {request.rejection_reason && (
          <div className={`message ${request.status === 'rejected' ? 'wrong' : ''}`}>
            <strong>{t(request.status === 'rejected' ? 'dashboard.reason' : 'dashboard.comment')}</strong> <bdi>{request.rejection_reason}</bdi>
          </div>
        )}
        <footer>
          {pending && <button type="button" className="button small" onClick={() => navigate(`/designer?project=${request.id}`)}>{t('dashboard.edit')}</button>}
          <button type="button" className="button second small" onClick={handleDownload}>{t('dashboard.pdf')}</button>
          {pending && <button type="button" className="button second small" onClick={handleCancel}>{t('dashboard.cancel')}</button>}
          <button type="button" className="button second small danger" onClick={handleDelete}>{t('dashboard.delete')}</button>
        </footer>
      </div>
    </article>
  )
}

function Dashboard() {
  const [requests, setRequests] = useState(null)
  const [error, setError] = useState('')
  const navigate = useNavigate()
  const { t } = useTranslation()

  const load = async () => {
    setError('')
    try {
      const { data } = await api.get('/api/projects/')
      setRequests(data.sort((a, b) => new Date(b.created_at) - new Date(a.created_at)))
    } catch (err) {
      setError(errorText(err))
    }
  }
  useEffect(() => { load() }, [])

  const handleNew = () => {
    if (requests?.length >= MOST_REQUESTS) tell(t('dashboard.full', { most: MOST_REQUESTS }), { wrong: true })
    else navigate('/designer')
  }

  return (
    <Page>
      <div className="page-title">
        <div>
          <h1>{t('dashboard.title')}</h1>
          {requests?.length > 0 && <p>{t('dashboard.count', { number: requests.length, most: MOST_REQUESTS })}</p>}
        </div>
        {requests?.length > 0 && <button type="button" className="button" onClick={handleNew}>{t('dashboard.new')}</button>}
      </div>
      {error && <div className="message wrong" role="alert">{error}</div>}
      {!requests && !error && <p className="empty" role="status">{t('app.loading')}</p>}
      {requests?.length === 0 && (
        <div className="card empty">
          <h2>{t('dashboard.empty')}</h2>
          <p>{t('dashboard.emptyText')}</p>
          <button type="button" className="button" onClick={handleNew}>{t('dashboard.first')}</button>
        </div>
      )}
      <div className="request-list">
        {requests?.map((request) => <RequestCard key={request.id} request={request} reload={load} />)}
      </div>
    </Page>
  )
}

export default Dashboard
