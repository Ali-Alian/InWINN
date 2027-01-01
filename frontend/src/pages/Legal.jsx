import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import LanguageMenu from '../components/LanguageMenu'
import company from '../legal/company.json'

// One text file for each language: # is the title, ## a headline, every other line a paragraph
const texts = import.meta.glob('../legal/*.md', { eager: true, query: '?raw', import: 'default' })
const TAGS = ['p', 'h1', 'h2']

// Puts the details of InWinn from company.json where a text says {name}, {email} and so on
const withDetails = (text) => text.split(/{(\w+)}/).map((part, index) => (index % 2 ? <bdi key={index}>{company[part]}</bdi> : part))

// The terms and the privacy policy
function Legal({ name }) {
  const { i18n } = useTranslation()
  const lines = texts[`../legal/${name}.${i18n.language}.md`].split('\n').filter(Boolean)
  return (
    <>
      <header className="top-bar">
        <Link to="/" className="brand">InWinn</Link>
        <LanguageMenu />
      </header>
      <main className="page narrow legal">
        {lines.map((line, index) => {
          const [, marks, text] = line.match(/^(#*) ?(.*)/)
          const Tag = TAGS[marks.length]
          return <Tag key={index}>{withDetails(text)}</Tag>
        })}
      </main>
    </>
  )
}

export default Legal
