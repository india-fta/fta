const { parser, url } = require('./i.mjh.nz.config.js')
const fs = require('fs')
const path = require('path')
const dayjs = require('dayjs')
const utc = require('dayjs/plugin/utc')
const customParseFormat = require('dayjs/plugin/customParseFormat')
dayjs.extend(customParseFormat)
dayjs.extend(utc)

const date = dayjs.utc('2027-01-01', 'YYYY-MM-DD').startOf('d')
const channel = {
  site_id: 'SamsungTVPlus/in#CHANNEL_ID', // Yahan India ke channel ki asli ID dalein
  xmltv_id: 'ChannelName.in',
  lang: 'en'
}

it('can generate valid url', () => {
  expect(url({ channel })).toBe(
    'https://githubusercontent.com'
  )
})

it('can parse response', () => {
  const content = fs.readFileSync(path.resolve(__dirname, '__data__/content.xml'))
  const results = parser({ content, channel, date })

  expect(Array.isArray(results)).toBe(true)
})

it('can handle empty guide', () => {
  const result = parser({
    content: '404: Not Found',
    channel,
    date
  })
  expect(result).toMatchObject([])
})
