import assert from 'node:assert/strict';

export async function runSharedSelection({evaluate,waitFor,click,screenshot,send}){
  await evaluate(`(async()=>{
    const run=await post('simulation',{days:1,interval_minutes:10,seed:42,scenario:'humidity'});
    await refreshRuns(run.id);setSource('simulation');go('statistics');document.querySelector('#data-selection > summary').click();
    window.selectionOriginalApi=api;window.selectionHistoryCalls=[];
    api=async(...args)=>{if(args[0].startsWith('history?'))selectionHistoryCalls.push(args[0]);return selectionOriginalApi(...args)};
    document.querySelector('#logger-select').selectedIndex=1;document.querySelector('#logger-select').dispatchEvent(new Event('change'));
    document.querySelector('#period').value='6';document.querySelector('#period').dispatchEvent(new Event('change'));
    await analyzeStatistics();
  })()`);
  assert.equal(await evaluate(`document.querySelector('#data-selection').hidden`),false);
  assert.equal(await evaluate(`document.querySelector('#period').getClientRects().length>0`),true);
  assert.equal(await evaluate('selectionHistoryCalls.length'),0);
  assert.equal(await evaluate('state.statisticsReport.range.seconds'),6*3600);
  assert.equal(await evaluate(`state.statisticsQuery.get('logger')===document.querySelector('#logger-select').value`),true);
  await evaluate(`document.querySelector('#period').value='12';document.querySelector('#period').dispatchEvent(new Event('change'))`);
  assert.equal(await evaluate(`document.querySelector('#statistics-status').textContent.includes('Auswahl geändert')`),true);
  assert.equal(await evaluate('state.statisticsReport.range.seconds'),6*3600);
  assert.equal(await evaluate(`document.querySelector('#statistics-visible').disabled`),true);
  await evaluate(`document.querySelector('#period').value='custom';document.querySelector('#period').dispatchEvent(new Event('change'));const end=Date.parse(state.run.options.end);document.querySelector('#range-start').value=rangeInput(end-3*3600000);document.querySelector('#range-end').value=rangeInput(end);`);
  await click('#apply-range');await evaluate('analyzeStatistics()');
  assert.equal(await evaluate('state.statisticsReport.range.seconds'),3*3600);
  assert.equal(await evaluate('selectionHistoryCalls.length'),0);
  await screenshot('shared-selection-statistics-desktop.png');
  await evaluate(`go('climate');analyzeRisk()`);
  assert.equal(await evaluate(`JSON.stringify(state.riskReport.range)===JSON.stringify(state.statisticsReport.range)`),true);
  await evaluate(`go('export');prepareExport()`);
  assert.equal(await evaluate(`state.exportBase.get('logger')===state.statisticsQuery.get('logger')&&state.exportBase.get('start')===state.statisticsQuery.get('start')&&state.exportBase.get('end')===state.statisticsQuery.get('end')`),true);
  await evaluate(`go('overview')`);assert.equal(await evaluate(`document.querySelector('#data-selection').hidden`),true);
  await click('.quick-actions [data-go="history"]');await waitFor('state.chartData!==null&&state.query!==null');
  assert.equal(await evaluate(`document.querySelector('#page-history').hidden`),false);
  assert.equal(await evaluate(`document.querySelector('#chart').clientWidth>0`),true);
  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
  await evaluate(`go('statistics');document.querySelector('#data-selection').open=false`);
  assert.equal(await evaluate('document.documentElement.scrollWidth<=window.innerWidth'),true);
  await screenshot('shared-selection-statistics-mobile.png');
  await evaluate(`go('logger')`);assert.equal(await evaluate(`document.querySelector('#source-context').hidden&&document.querySelector('#data-selection').hidden`),true);
  await evaluate('api=selectionOriginalApi');
  return ['selection available directly in statistics','no hidden chart requests','matching logger and preset range','stale report marked','custom range works without history navigation','same climate and export scope','overview remains compact','history quick action loads chart','390px no overflow','non-data pages hide selection'];
}
