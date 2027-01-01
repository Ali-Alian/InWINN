import { useEffect, useRef } from 'react'
import { createPortal } from 'react-dom'
import { useTranslation } from 'react-i18next'
import Icon from './Icon'

// A box on top of the page. The browser keeps the keyboard inside it, and Escape closes it.
function Modal({ title, onClose, children }) {
  const box = useRef()
  const { t } = useTranslation()
  useEffect(() => {
    const dialog = box.current
    dialog.showModal()
    return () => dialog.close()
  }, [])

  return createPortal(
    <dialog ref={box} className="modal" aria-label={title} onClose={() => box.current && !box.current.open && onClose()}>
      <div className="modal-title">
        <h2>{title}</h2>
        <button type="button" className="icon-button" onClick={onClose} aria-label={t('app.close')}><Icon name="close" /></button>
      </div>
      <div className="modal-body">{children}</div>
    </dialog>,
    document.body,
  )
}

export default Modal
