import assert from 'node:assert/strict';

export async function runCombinedStatistics({evaluate,waitFor,screenshot,send}){
  await evaluate(`(async()=>{
    const run=await post('simulation',{days:1,interval_minutes:10,seed:42,scenario:'humidity'});
    await refreshRuns(run.id);setSource('simulation');document.querySelector('#period').value='all';
    document.querySelector('#risk-mode').value='fixed';document.querySelector('#risk-value').value='15';
    document.querySelector('#risk-minimum').value='10';updateRiskControls();go('statistics');await analyzeStatistics();
  })()`);
  const report=await evaluate(`({text:document.querySelector('#statistics-phases').textContent,events:document.querySelector('#statistics-events').textContent,phases:state.statisticsReport.humidity_phases,query:state.statisticsQuery.toString()})`);
  assert.ok(report.text.includes('Feuchtestunden'));assert.ok(report.text.includes('längste Phase'));
  assert.ok(report.text.includes('Angenommene Oberfläche 15'));assert.ok(!report.text.includes('NaN'));
  assert.ok(report.events.includes('nicht zugeordnet'));assert.equal(report.phases.criteria.minimum_minutes,10);
  assert.equal(new URLSearchParams(report.query).has('air_threshold'),false);
  assert.equal(await evaluate(`fetch('api/export?'+state.statisticsQuery).then(r=>r.status)`),200);
  await evaluate(`window.statisticsOriginalApi=api;window.statisticsRelease=null;api=async(...args)=>{const value=await statisticsOriginalApi(...args);if(args[0].startsWith('statistics?'))await new Promise(resolve=>{statisticsRelease=resolve});return value};window.statisticsPending=analyzeStatistics();true`);
  await waitFor('statisticsRelease!==null');
  await evaluate(`document.querySelector('#risk-air').value='65';document.querySelector('#risk-air').dispatchEvent(new Event('input',{bubbles:true}));statisticsRelease();`);
  await evaluate('statisticsPending');
  assert.equal(await evaluate(`document.querySelector('#statistics-table').hidden&&document.querySelector('#statistics-export').disabled`),true);
  await evaluate(`api=statisticsOriginalApi;analyzeStatistics()`);
  assert.equal(await evaluate('state.statisticsReport.humidity_phases.criteria.air_threshold'),65);
  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
  assert.equal(await evaluate('document.documentElement.scrollWidth<=window.innerWidth'),true);
  await screenshot('combined-statistics-mobile.png');
  await evaluate(`setSource('live');document.querySelector('#period').value='all';analyzeStatistics()`);
  assert.equal(await evaluate('state.statisticsReport.events.status'),'available');
  assert.ok(await evaluate(`document.querySelector('#statistics-events').textContent.includes('gespeicherte Hostereignisse')`));
  return ['combined humidity hours and phases','explicit surface assumption','simulation event separation','raw CSV query unchanged','criteria stale-response guard','390px no overflow','host event count'];
}
