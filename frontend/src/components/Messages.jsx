import { useEffect } from 'react'
import { useTranslation } from 'react-i18next'
import { useMessages } from '../messages'
import Icon from './Icon'
import Modal from './Modal'

function Messages() {
  const { toast, question } = useMessages()
  const { t } = useTranslation()
  const closeToast = () => useMessages.setState({ toast: null })

  useEffect(() => {
    if (!toast) return
    const timer = setTimeout(closeToast, toast.wrong ? 10_000 : 6_000)
    return () => clearTimeout(timer)
  }, [toast])

  return (
    <>
      {question && (
        <Modal title={question.title} onClose={() => question.answer(false)}>
          <p>{question.text}</p>
          <div className="modal-actions">
            <button type="button" className="button second" onClick={() => question.answer(false)}>{question.no || t('app.cancel')}</button>
            <button type="button" className="button danger" onClick={() => question.answer(true)}>{question.yes}</button>
          </div>
        </Modal>
      )}
      {toast && (
        <div key={toast.key} className={`toast ${toast.wrong ? 'wrong' : ''}`} role={toast.wrong ? 'alert' : 'status'}>
          <span>{toast.text}</span>
          <button type="button" className="icon-button" onClick={closeToast} aria-label={t('app.close')}><Icon name="close" /></button>
        </div>
      )}
    </>
  )
}

export default Messages
