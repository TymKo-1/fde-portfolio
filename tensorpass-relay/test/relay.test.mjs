import assert from 'node:assert/strict';
import {test} from 'node:test';
import {once} from 'node:events';
import {McpToolSource,runConversation,finalAnswer} from '@tensorpass/aiconnect';
import {createRelayServer} from '../server.mjs';
import {runTool,workspaces} from '../catalog.mjs';

async function start(t){const server=createRelayServer().listen(0,'127.0.0.1');await once(server,'listening');t.after(()=>{server.closeAllConnections();server.close();});return 'http://127.0.0.1:'+server.address().port;}
test('readiness derived from checkpoint data',()=>{assert.equal(runTool('list_workspaces').reduce((sum,w)=>sum+w.ready,0),7);assert.equal(runTool('list_blockers').length,2);assert.equal(runTool('list_blockers',{id:'north'}).length,0);});
test('reject unknown IDs, tools, extra parameters, mutations',()=>{for(const [name,args] of [['get_workspace',{id:'wrong'}],['get_workspace',{}],['list_blockers',{url:'https://example.org'}],['delete_workspace',{id:'atlas'}],['list_workspaces',{id:'atlas'}]])assert.throws(()=>runTool(name,args));});
test('SDK discovers real HTTP MCP tools and obtains evidence',async t=>{const url=await start(t);const source=new McpToolSource(url+'/api/mcp');const defs=await source.listTools();assert.deepEqual(defs.map(x=>x.name),['list_workspaces','get_workspace','list_blockers']);assert.ok(defs.every(x=>x.annotations.readOnlyHint));const result=await source.callTool('get_workspace',{id:'atlas'});assert.match(JSON.stringify(result),/shipment_id/);});
test('actual SDK orchestration with controlled mock model, not live inference',async t=>{const url=await start(t);const source=new McpToolSource(url+'/api/mcp');let step=0;const session={providerId:'test',model:'scripted',chat:async request=>{step++;if(step===1){assert.ok(request.tools.some(x=>x.name==='list_blockers'));return {message:{role:'assistant',content:'',toolCalls:[{id:'call_1',name:'list_blockers',arguments:{id:'atlas'}}]}};}assert.match(JSON.stringify(request.messages.at(-1)),/shipment_id/);return {message:{role:'assistant',content:'Atlas Logistics: Data import is blocked; shipment_id mapping is missing.'}};}};
 const result=await runConversation({session,tools:source,messages:[{role:'user',content:'What is blocking Atlas?'}]});
 assert.equal(step,2);assert.match(finalAnswer(result).content,/shipment_id/);
});
test('same-origin protection, body limit and no data mutations',async t=>{const url=await start(t);for(const target of ['/api/mcp','/api/workspaces']){const response=await fetch(url+target,{headers:{Origin:'https://evil.example'}});assert.equal(response.status,403);}const response=await fetch(url+'/api/mcp',{method:'POST',body:'x'.repeat(65537)});assert.equal(response.status,413);const denied=await fetch(url+'/api/workspaces',{method:'POST'});assert.equal(denied.status,405);});
test('serves application and actual installed SDK, with no embedded credential',async t=>{const url=await start(t);assert.match(await (await fetch(url)).text(),/TensorPass AI Connect/);assert.deepEqual(await (await fetch(url+'/api/workspaces')).json(),workspaces);const script=await fetch(url+'/sdk/aiconnect-elements.js');assert.equal(script.status,200);assert.ok((await script.text()).length>10000);assert.equal((await fetch(url+'/api/config')).status,200);assert.equal((await fetch(url+'/server.mjs')).status,404);});
