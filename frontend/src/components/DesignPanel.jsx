import { useTranslation } from 'react-i18next'
import { designPictureUrl, isPlainColor, swatchUrl, TOTAL_DESIGNS } from '../webAssets'
import './DesignPanel.css'

function Colors({ title, woods, selected, onSelect }) {
  const name = woods.find((wood) => wood.texture_url === selected)?.name
  return (
    <section role="group" aria-label={title}>
      <h2>{title} <span>{name}</span></h2>
      <div className="color-list">
        {woods.map((wood) => (
          <button
            key={wood.id}
            type="button"
            className="color-item"
            aria-pressed={wood.texture_url === selected}
            onClick={() => onSelect(wood)}
          >
            {isPlainColor(wood.texture_url)
              ? <i style={{ backgroundColor: wood.texture_url }} />
              : <i><img src={swatchUrl(wood.texture_url)} alt="" /></i>}
            <span>{wood.name}</span>
          </button>
        ))}
      </div>
    </section>
  )
}

function DesignPanel({ project, woods, doorDesigns, onUpdate, onContinue }) {
  const { t } = useTranslation()
  const selectedId = project.door_design_id || 1
  const nameOf = (id) => doorDesigns.find((design) => design.id === id)?.name || `${t('designer.design')} ${id}`

  return (
    <aside className="design-panel">
      <div className="panel-choices">
        <section role="group" aria-label={t('designer.design')}>
          <h2>{t('designer.design')} <span>{nameOf(selectedId)}</span></h2>
          <div className="design-list">
            {Array.from({ length: TOTAL_DESIGNS }, (_, i) => i + 1).map((id) => (
              <button
                key={id}
                type="button"
                className="design-item"
                aria-pressed={id === selectedId}
                onClick={() => onUpdate({ door_design_id: id })}
              >
                <img src={designPictureUrl(id)} alt="" width="240" height="533" />
                <span>{nameOf(id)}</span>
              </button>
            ))}
          </div>
        </section>
        <Colors
          title={t('designer.doorColor')}
          woods={woods}
          selected={project.door_color_url}
          onSelect={(wood) => onUpdate({ wood_id: wood.id, door_color_url: wood.texture_url })}
        />
        <Colors
          title={t('designer.frameColor')}
          woods={woods}
          selected={project.frame_color_url}
          onSelect={(wood) => onUpdate({ frame_color_url: wood.texture_url })}
        />
      </div>
      <div className="panel-footer">
        <button type="button" className="continue-button" onClick={onContinue}>{t('designer.send')}</button>
      </div>
    </aside>
  )
}

export default DesignPanel
