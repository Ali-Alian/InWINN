import { useTranslation } from 'react-i18next'
import { nameOf } from '../format'
import { designPictureUrl, isPlainColor, swatchUrl, TOTAL_DESIGNS } from '../webAssets'
import './DesignPanel.css'

function Colors({ title, woods, selected, onSelect }) {
  const name = nameOf(woods.find((wood) => wood.texture_url === selected))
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
            <span>{nameOf(wood)}</span>
          </button>
        ))}
      </div>
    </section>
  )
}

function DesignPanel({ project, woods, doorDesigns, onUpdate, onContinue }) {
  const { t } = useTranslation()
  const selectedId = project.door_design_id || 1
  const designName = (id) => nameOf(doorDesigns.find((design) => design.id === id)) || `${t('request.design')} ${id}`

  return (
    <aside className="design-panel">
      <div className="panel-choices">
        <section role="group" aria-label={t('request.design')}>
          <h2>{t('request.design')} <span>{designName(selectedId)}</span></h2>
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
                <span>{designName(id)}</span>
              </button>
            ))}
          </div>
        </section>
        <Colors
          title={t('request.doorColor')}
          woods={woods}
          selected={project.door_color_url}
          onSelect={(wood) => onUpdate({ wood_id: wood.id, door_color_url: wood.texture_url })}
        />
        <Colors
          title={t('request.frameColor')}
          woods={woods}
          selected={project.frame_color_url}
          onSelect={(wood) => onUpdate({ frame_color_url: wood.texture_url })}
        />
      </div>
      <div className="panel-footer">
        <button type="button" className="button wide" onClick={onContinue}>{t('designer.send')}</button>
      </div>
    </aside>
  )
}

export default DesignPanel
