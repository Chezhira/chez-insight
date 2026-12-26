const {JSDOM}=require('jsdom'), assert=require('node:assert')
const w=new JSDOM(require('fs').readFileSync('Growth.html','utf8'),{runScripts:'dangerously'}).window
const d=w.document, days=d.querySelectorAll('input')[2]
assert(d.querySelector('#summary').textContent.includes('£1.64m'))
days.value=90
days.dispatchEvent(new w.Event('input',{bubbles:true}))
assert(d.querySelector('#summary').textContent.includes('£0.00m'))
d.querySelector('button').click()
assert.equal(days.value,70)
console.log('Growth PASS')
