import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import { once } from 'node:events';
import { mkdir } from 'node:fs/promises';
import { createRelayServer } from '../server.mjs';
const server=createRelayServer().listen(0,'127.0.0.1');await once(server,'listening');
const url='http://127.0.0.1:'+server.address().port;
const browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{})});
try{
 await mkdir('test-results',{recursive:true});
 for(const viewport of [{width:1440,height:1000},{width:390,height:844}]){
  const page=await browser.newPage({viewport});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(url);await page.getByText('Atlas Logistics',{exact:true}).waitFor();
  await page.waitForFunction(()=>!!customElements.get('aiconnect-chat'));
  await page.getByText('Atlas Logistics',{exact:true}).click();
  await page.getByText('Mapping for shipment_id missing; customer to confirm CSV schema',{exact:true}).waitFor();
  await page.getByRole('button',{name:'Show launch blockers'}).click();
  assert.match(await page.locator('#result').innerText(),/shipment_id/);
  await page.getByRole('button',{name:'Who is ready?'}).click();
  assert.match(await page.locator('#result').innerText(),/Northstar Studio/);
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
  assert.deepEqual(errors,[]);
  await page.screenshot({path:'test-results/'+viewport.width+'.png',fullPage:true});await page.close();
  console.log('Passed browser smoke: '+viewport.width+'px');
 }
}finally{await browser.close();server.closeAllConnections();server.close();}
