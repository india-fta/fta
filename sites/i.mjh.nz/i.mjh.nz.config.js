const dayjs = require('dayjs')
const axios = require('axios')
const parser = require('epg-parser')
const isBetween = require('dayjs/plugin/isBetween')
const customParseFormat = require('dayjs/plugin/customParseFormat')

dayjs.extend(isBetween)
dayjs.extend(customParseFormat)

const API_ENDPOINT = 'https://raw.githubusercontent.com/india-fta/i.mjh.nz/master'

module.exports = {
  site: 'i.mjh.nz',
  days: 2,
  request: {
    cache: {
      ttl: 3 * 60 * 60 * 1000 // 3h
    },
    maxContentLength: 100 * 1024 * 1024 // 100Mb
  },
  url({ channel }) {
    const [path] = channel.site_id.split('#')

    return `${API_ENDPOINT}/${path}.xml`
  },
  parser({ content, channel, date }) {
    const items = parseItems(content, channel, date)

    const programs = items.map(item => {
      return {
        ...item,
        title: getTitle(item),
        description: getDescription(item),
        categories: getCategories(item),
        icon: getIcon(item)
      }
    })

    return mergeMovieParts(programs)
  },
  async channels({ provider }) {
    const providers = {
      samsung: [
        { path: 'SamsungTVPlus/in', lang: 'en' }
      ]
    }

    const channels = []
    const added = new Set()

    const providerOptions = providers[provider] || []
    for (const option of providerOptions) {
      const xml = await axios
        .get(`${API_ENDPOINT}/${option.path}.xml`)
        .then(r => r.data)
        .catch(err => {
          console.error(`Error fetching ${option.path}: ${err.message}`)
          return null
        })
      if (!xml) continue

      const data = parser.parse(xml)

      data.channels.forEach(item => {
        const site_id = `${option.path}#${item.id}`
        if (!added.has(site_id)) {
          added.add(site_id)
          channels.push({
            lang: option.lang,
            site_id,
            name: item.displayName?.[0]?.value || item.name?.[0]?.value || item.id
          })
        }
      })
    }

    return channels
  }
}

function mergeMovieParts(programs) {
  const output = []

  programs.forEach(prog => {
    let prev = output[output.length - 1]
    let found =
      prev &&
      prog.categories.includes('Movie') &&
      prev.title === prog.title &&
      prev.description === prog.description

    if (found) {
      prev.stop = prog.stop
    } else {
      output.push(prog)
    }
  })

  return output
}

function getTitle(item) {
  return item.title.length ? item.title[0].value : null
}

function getDescription(item) {
  return item.desc.length ? item.desc[0].value : null
}

function getCategories(item) {
  return item.category.map(c => c.value)
}

function getIcon(item) {
  return item.icon && item.icon.length ? item.icon[0].src : null
}

function parseItems(content, channel, date) {
  try {
    const curr_day = date
    const next_day = date.add(1, 'd')
    const [path, site_id] = channel.site_id.split('#')
    const programmes = indexProgrammes(path, content).get(site_id)
    if (!programmes) return []
    const data = parser.parse(`<tv>${programmes.join('')}</tv>`)
    if (!data || !Array.isArray(data.programs)) return []

    return data.programs
      .filter(
        p =>
          p.channel === site_id && dayjs(p.start, 'YYYYMMDDHHmmss ZZ').isBetween(curr_day, next_day)
      )
      .map(p => {
        if (Array.isArray(p.date) && p.date.length) {
          p.date = p.date[0]
        }
        return p
      })
  } catch {
    return []
  }
}

// Each platform file is up to 100MB, and parsing all of it for every channel and day runs the
// grabber out of memory. Index its <programme> elements by channel once per download instead, and
// parse only the requested channel's.
const indexes = new Map()

function indexProgrammes(path, content) {
  const xml = content.toString()
  const cached = indexes.get(path)
  if (cached && cached.length === xml.length) return cached.byChannel

  const byChannel = new Map()
  for (const [element] of xml.matchAll(/<programme\b[^>]*?(?:\/>|>[\s\S]*?<\/programme>)/g)) {
    const match = element.match(/\bchannel="([^"]*)"/)
    if (!match) continue
    const id = unescapeXml(match[1])
    if (!byChannel.has(id)) byChannel.set(id, [])
    byChannel.get(id).push(element)
  }
  indexes.set(path, { length: xml.length, byChannel })

  return byChannel
}

function unescapeXml(value) {
  return value
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&apos;/g, "'")
    .replace(/&amp;/g, '&')
}
