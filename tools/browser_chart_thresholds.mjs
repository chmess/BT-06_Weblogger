// Focused checks with disposable synthetic CSV and measuring-site settings only.
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {join} from 'node:path';

export async function runChartThresholds({evaluate,waitFor,click,screenshot,send,project,scratch}){
  await click('[data-page="simulation"]');
  await evaluate(`document.querySelector('#simulation-form [name=days]').value='3';document.querySelector('#simulation-form [name=scenario]').value='gaps';document.querySelector('#simulation-form').requestSubmit()`);
  await waitFor(`state.chartData?.raw_count>0&&document.querySelector('#chart canvas')`);
  const overlay=()=>evaluate(`({lines:state.chart.getOption().series[1].markLine.data.map(item=>item.yAxis),areas:state.chart.getOption().series[1].markArea.data.map(pair=>pair.map(item=>item.yAxis))})`);
  assert.deepEqual((await overlay()).lines,await evaluate(`[state.saved.humidity_warning,state.saved.humidity_critical]`));
  assert.equal((await overlay()).areas.length,2);
  assert.ok(await evaluate(`document.querySelector('#chart-threshold-note').textContent.includes('keine zeitlich bestätigte Warnung')`));
  const original=await evaluate(`JSON.stringify(state.chartData)`);
  await evaluate(`state.chart.dispatchAction({type:'dataZoom',start:20,end:80})`);
  await click('#chart-thresholds');assert.deepEqual(await overlay(),{lines:[],areas:[]});
  assert.equal(await evaluate(`state.chart.getOption().dataZoom[0].start`),20);
  assert.equal(await evaluate(`JSON.stringify(state.chartData)`),original);
  await send('Page.reload');await waitFor(`typeof state!=='undefined'&&state.chartData?.raw_count>0&&state.chart`);
  const reloaded=await evaluate(`JSON.stringify(state.chartData)`);
  assert.equal(await evaluate(`document.querySelector('#chart-thresholds').checked`),false);
  assert.deepEqual(await overlay(),{lines:[],areas:[]});await click('#chart-thresholds');
  await evaluate(`state.axes=defaultAxes();state.axes.humidity={mode:'manual',min:72,max:78};renderChart(state.chartData)`);
  assert.deepEqual((await overlay()).areas,[[72,78]]);
  await evaluate(`state.axes=defaultAxes();renderChart(state.chartData)`);
  assert.equal(await evaluate(`JSON.stringify(state.chartData)`),reloaded);
  await evaluate(`(async()=>{const data=await api('sites');const values=siteDefaults();values.name='Orientierung Test';values.criteria.air_threshold=73;values.criteria.hysteresis=7;values.criteria.minimum_minutes=17;const result=await post('sites/save',{revision:data.revision,id:null,values});window.thresholdSite=result.site.id;await loadSites();await post('sites/assign',{revision:sitesData.revision,logger:'bt06-12345678',site_id:thresholdSite});await loadSites();})()`);
  const fixture=spawnSync('python3',['-c',`import sys
from pathlib import Path
from datetime import timedelta
sys.path.insert(0,str(Path.cwd()/'tests'))
from test_live import frame
from backend.common.bt06 import decode
from backend.common.configuration import Configuration
from backend.common.live_store import LiveStore
from backend.common.storage import parse_time
root=Path(sys.argv[1]);sites=Configuration(root/'config').sites
stamp=next(item['start'] for item in sites.value['assignments'] if item['logger']=='bt06-12345678' and item['end'] is None)
store=LiveStore(root/'data',sites)
for minute in (0,1):store.append(decode(frame()).json(),-50,(parse_time(stamp)+timedelta(minutes=minute)).isoformat())
`,join(scratch,'data')],{cwd:project,encoding:'utf8'});
  assert.equal(fixture.status,0,fixture.stderr);
  await evaluate(`(async()=>{setSource('live');go('history');document.querySelector('#period').value='0';document.querySelector('#history-site').value=thresholdSite;chooseLogger();await loadHistory();})()`);
  assert.deepEqual((await overlay()).lines,[66,73]);
  assert.ok(await evaluate(`document.querySelector('#chart-threshold-note').textContent.includes('17,0 min')&&document.querySelector('#chart-threshold-note').textContent.includes('Keine historische Kriterienzuordnung')`));
  await evaluate(`(async()=>{const data=await api('sites');const site=data.sites.find(item=>item.id===thresholdSite);const {id,created_at,updated_at,...values}=site;values.criteria.air_threshold=76;values.criteria.hysteresis=3;await post('sites/save',{revision:data.revision,id,values});await loadHistory();})()`);
  assert.deepEqual((await overlay()).lines,[73,76]);
  await evaluate(`historySitesRevision--;renderChart(state.chartData)`);
  assert.deepEqual(await overlay(),{lines:[],areas:[]});
  assert.ok(await evaluate(`document.querySelector('#chart-threshold-note').textContent.includes('neu laden')`));
  await evaluate(`loadHistory()`);assert.deepEqual((await overlay()).lines,[73,76]);
  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
  assert.equal(await evaluate(`document.documentElement.scrollWidth<=window.innerWidth`),true);
  await evaluate(`document.querySelector('#chart').scrollIntoView({block:'center'})`);
  assert.equal(await evaluate(`state.chart.getOption().xAxis[0].axisLabel.hideOverlap`),true);
  await screenshot('chart-thresholds-mobile.png');
  await evaluate(`(async()=>{setSource('simulation');await loadHistory();})()`);
  assert.deepEqual((await overlay()).lines,await evaluate(`[state.saved.humidity_warning,state.saved.humidity_critical]`));
  const mimes=await evaluate(`Promise.all(['assets/favicon.svg','favicon.ico'].map(async path=>(await fetch(path)).headers.get('Content-Type')))`);
  assert.ok(mimes[0].startsWith('image/svg+xml'));assert.ok(mimes[1].startsWith('image/x-icon'));
  return ['program humidity lines and bands','orientation distinguished from timed warnings','toggle preserves zoom and persists after reload','manual-axis clipping','original chart data unchanged','saved site criteria and explicit current scope','external criteria revision refreshed','stale criteria suppressed','390px layout','source separation','existing favicon MIME types'];
}
