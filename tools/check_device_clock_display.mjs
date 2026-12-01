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

context.saved={device_id:'12345678',firmware:'2.05',observed_at:'2027-02-03T03:05:08+00:00'};
context.clock={last_change:{status:'verified',device_id:'12345678',setter_year_base:1980,year_basis:{year_base:2000},target_utc:'2027-02-03T03:05:06+00:00',verified_calendar:'2027-02-03T04:05:06'}};
const proofRows=JSON.parse(vm.runInContext('JSON.stringify(deviceClockRows(fixture,deviceClockProof(saved,clock)))',context));
assert.ok(proofRows[0][1].includes('2027-02-03 04:05:06'));assert.ok(proofRows[1][0].includes('Letzte bestätigte'));
assert.ok(proofRows.every(row=>!row[1].includes('ungeprüft')));
for(const change of [{device_id:'87654321'},{status:'uncertain'},{setter_year_base:2000},{target_utc:'invalid'}]){
  context.changed={last_change:{...context.clock.last_change,...change}};
  assert.equal(vm.runInContext('deviceClockProof(saved,changed)',context),null);
}
context.older={...context.saved,observed_at:'2027-02-03T03:04:00+00:00'};
assert.equal(vm.runInContext('deviceClockProof(older,clock)',context),null);
console.log('Verified clock display checked: selected device, independent bases, historical confirmation, stale/mismatched/uncertain proof rejected.');
