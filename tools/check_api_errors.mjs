// Error presentation only; no browser, network, settings writes or BLE.
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import vm from 'node:vm';
const source=await readFile(new URL('../web/js/app.js',import.meta.url),'utf8');
const context=vm.createContext({document:{querySelector:()=>({})},fetch:async()=>context.response});
vm.runInContext(source.replace(/\nguard\(main\)\(\);\s*$/,'\n'),context);
for(const [status,pattern] of [[401,/Anmeldung/],[413,/Upload-Limit/],[502,/nicht erreichbar/],[503,/nicht verfügbar/],[504,/Zeitraum verkleinern/],[418,/HTTP 418/]]){
  context.response=new Response('<html>Proxy</html>',{status});
  await assert.rejects(vm.runInContext(`api('settings/preview')`,context),pattern);
}
context.response=new Response(JSON.stringify({error:'Konkreter Anwendungsfehler'}),{status:400});
await assert.rejects(vm.runInContext(`api('settings/preview')`,context),/^Error: Konkreter Anwendungsfehler$/);
context.response=new Response('{}',{status:413});
await assert.rejects(vm.runInContext(`api('settings/preview')`,context),/Upload-Limit/);
context.response=new Response('<html>Login</html>');
await assert.rejects(vm.runInContext(`api('settings/preview')`,context),/Unerwartete Antwort/);
context.response=new Response('{"value":42}');
assert.equal((await vm.runInContext(`api('status')`,context)).value,42);
console.log('10 API response checks passed.');
