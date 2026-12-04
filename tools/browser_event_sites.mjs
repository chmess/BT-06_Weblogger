import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {join} from 'node:path';

export async function runEventSites({evaluate,click,screenshot,send,scratch}){
  await evaluate(`(async()=>{
    const criteria={air_threshold:70,surface_threshold:80,hysteresis:2,minimum_minutes:60,surface_mode:'none',surface_value:null};
    window.eventSites=[];
    for(const name of ['Synthetischer Ort A','Synthetischer Ort B']){
      const current=await api('sites');
      const result=await post('sites/save',{revision:current.revision,id:null,values:{name,room:'Testraum',description:'',criteria}});
      eventSites.push(result.site.id);
    }
    updateHistorySites(await api('sites'));go('events');await loadEvents();
  })()`);
  assert.equal(await evaluate(`document.querySelector('#events-site').options.length`),3);
  await evaluate(`document.querySelector('#events-site').value=eventSites[0];document.querySelector('#events-site').dispatchEvent(new Event('input',{bubbles:true}))`);
  assert.equal(await evaluate(`document.querySelector('#events-export').disabled`),true);
  await evaluate('loadEvents()');
  const text=await evaluate(`document.querySelector('#events-values').textContent`);
  assert.ok(text.includes('Synthetischer Ort A'));assert.ok(!text.includes('Synthetischer Ort B'));
  assert.equal(await evaluate(`new URLSearchParams(state.eventsQuery).get('site')===eventSites[0]`),true);
  await send('Browser.setDownloadBehavior',{behavior:'allow',downloadPath:scratch});await click('#events-export');
  let csv='';for(let i=0;i<30;i++){try{csv=await readFile(join(scratch,'bt06-ereignisse.csv'),'utf8');break;}catch{await new Promise(r=>setTimeout(r,100));}}
  assert.ok(csv.includes('Synthetischer Ort A'));assert.ok(!csv.includes('Synthetischer Ort B'));
  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
  assert.equal(await evaluate(`document.documentElement.scrollWidth<=window.innerWidth`),true);
  await screenshot('event-sites-mobile.png');
  await evaluate(`(async()=>{document.querySelector('#events-site').value='';invalidateEvents();await loadEvents();})()`);
  assert.equal(await evaluate(`document.querySelector('#events-values').textContent.includes('Synthetischer Ort B')`),true);
  return ['site selector','filter invalidates export','persisted site selection','matching CSV download','all events restored','390px no overflow'];
}
