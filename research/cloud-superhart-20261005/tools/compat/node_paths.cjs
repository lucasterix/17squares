// Filename-only compatibility. Certificate contents and SHA checks stay unchanged.
'use strict';
const fs = require('fs');
if (process.env.CLOUD_PATH_MAP) {
  const aliases = Object.entries(JSON.parse(fs.readFileSync(process.env.CLOUD_PATH_MAP, 'utf8')))
    .sort((a,b) => b[0].length-a[0].length);
  function resolve(value) {
    if (typeof value !== 'string' && !Buffer.isBuffer(value)) return value;
    const binary = Buffer.isBuffer(value); let text = value.toString();
    for (const [old,target] of aliases) {
      if (text === old || text.startsWith(old + '/')) {text = target + text.slice(old.length); break;}
    }
    return binary ? Buffer.from(text) : text;
  }
  for (const name of ['readFileSync','writeFileSync','appendFileSync','openSync','existsSync','statSync','lstatSync','readdirSync','mkdirSync','unlinkSync','rmSync','realpathSync','chmodSync']) {
    const original = fs[name];
    if (original) fs[name] = function(file,...args) {return original.call(fs,resolve(file),...args);};
  }
  for (const name of ['renameSync','copyFileSync']) {
    const original = fs[name];
    fs[name] = function(source,target,...args) {return original.call(fs,resolve(source),resolve(target),...args);};
  }
  for (const name of ['readFile','writeFile','appendFile','open','stat','lstat','readdir','mkdir','unlink']) {
    const original = fs[name];
    if (original) fs[name] = function(file,...args) {return original.call(fs,resolve(file),...args);};
    if (fs.promises[name]) {
      const asyncOriginal = fs.promises[name].bind(fs.promises);
      fs.promises[name] = function(file,...args) {return asyncOriginal(resolve(file),...args);};
    }
  }
}
