// node export.js > layouts.json : what the renderer and the page need of each layout
const {Builder} = require('./sengine.js'), T = {...require('./stables.js'), ...require('./county.js')}, o = {};
for (const k in T) { const t = T[k](Builder); o[k] = {title: t.title, c: t.c, ...t.art, lamps: t.lamps} }
console.log(JSON.stringify(o));
