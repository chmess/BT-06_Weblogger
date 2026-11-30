// Preserve both unverified calendar interpretations; no browser or device access.
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import vm from 'node:vm';
const source=await readFile(new URL('../web/js/app.js',import.meta.url),'utf8');
const context=vm.createContext({document:{querySelector:()=>({})}});
vm.runInContext(source.replace(/\nguard\(main\)\(\);\s*$/,'\n'),context);
context.fixture={clock_calendar_1980:'2007-02-03T04:05:06',clock_calendar_2000:'2027-02-03T04:05:06',clock_verified:false};
const before=JSON.stringify(context.fixture);
const rows=JSON.parse(vm.runInContext('JSON.stringify(deviceClockRows(fixture))',context));
assert.equal(rows.length,2);assert.ok(rows[0][0].includes('1980'));assert.ok(rows[1][0].includes('2000'));
assert.ok(rows[0][1].startsWith('2007-02-03 04:05:06'));assert.ok(rows[1][1].startsWith('2027-02-03 04:05:06'));
assert.ok(rows.every(row=>row[1].includes('ungeprüft')));assert.equal(JSON.stringify(context.fixture),before);
assert.equal(vm.runInContext('deviceClockRows({}).filter(row=>row[1]!=null).length',context),0);
assert.equal(vm.runInContext("deviceClockRows({clock_calendar_1980:'2007-02-03T04:05:06'}).filter(row=>row[1]!=null).length",context),1);
console.log('4 clock display checks passed: both years, unverified, immutable input, missing candidates.');
