// node export.js [name ...] > layouts.json : what the renderer and the page need of each layout. up: what stands on a deck
const {Builder} = require('./sengine.js'), fs = require('fs'), T = {...require('./stables.js')}, o = {};
for (const f of ['county', ...fs.existsSync(__dirname + '/designs') ? fs.readdirSync(__dirname + '/designs').filter(f => /^\w+\.js$/.test(f)).map(f => 'designs/' + f.slice(0, -3)) : []]) Object.assign(T, require('./' + f + '.js'));
const out = k => { const t = T[k](Builder); return {title: t.title, c: t.c, ...(t.floorart ?? t.art), ...(t.upart ? {up: t.upart} : {}), ...(t.field ? {field: t.field} : {}), lamps: t.lamps} };
module.exports = {T, out}; if (require.main === module) { const a = process.argv.slice(2); for (const k of a.length ? a : Object.keys(T)) o[k] = out(k); console.log(JSON.stringify(o)) }
