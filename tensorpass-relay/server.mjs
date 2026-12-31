import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StreamableHTTPServerTransport } from '@modelcontextprotocol/sdk/server/streamableHttp.js';
import { CallToolRequestSchema,ListToolsRequestSchema } from '@modelcontextprotocol/sdk/types.js';
import { runTool,tools,workspaces } from './catalog.mjs';

const publicFiles = new Map([['/','index.html'],['/style.css','style.css'],['/app.mjs','app.mjs']]);
const sdkFiles=new Set(['aiconnect-elements.js','aiconnect-mcp.js','aiconnect-pdf.js','aiconnect-pdf-decoders.js','aiconnect-pdf-character-maps.js','aiconnect-pcm-worklet.js']);
const json=(res,status,data)=>res.writeHead(status,{'content-type':'application/json; charset=utf-8','cache-control':'no-store'}).end(JSON.stringify(data));

function createMcp(){
 const server=new Server({name:'relay-onboarding',version:'1.0.0'},{capabilities:{tools:{}}});
 server.setRequestHandler(ListToolsRequestSchema,async()=>({tools}));
 server.setRequestHandler(CallToolRequestSchema,async({params})=>{
  try{return {content:[{type:'text',text:JSON.stringify(runTool(params.name,params.arguments))}]}}
  catch(e){return {isError:true,content:[{type:'text',text:e.message}]}}
 });
 return server;
}
export function createRelayServer(){
 return createServer(async(req,res)=>{
  res.setHeader('X-Content-Type-Options','nosniff');
  res.setHeader('Referrer-Policy','no-referrer');
  try{
   const url=new URL(req.url,'http://localhost'); const path=url.pathname;
   // Same-origin browser requests only. Do not allow a browser on another origin to access MCP.
   if(req.headers.origin && req.headers.origin!==`http://${req.headers.host}` && req.headers.origin!==`https://${req.headers.host}`) return json(res,403,{error:'Origin denied'});
   if(path==='/api/mcp'){
    if(req.method!=='POST') return json(res,405,{error:'POST required'});
    const chunks=[]; let length=0;
    for await(const chunk of req){length+=chunk.length;if(length>65536){json(res,413,{error:'Request too large'});return;}chunks.push(chunk);}
    let body;try{body=JSON.parse(Buffer.concat(chunks).toString('utf8'));}catch{ return json(res,400,{jsonrpc:'2.0',id:null,error:{code:-32700,message:'Parse error'}}); }
    const server=createMcp();
    const transport=new StreamableHTTPServerTransport({sessionIdGenerator:undefined});
    res.on('close',()=>{void transport.close();void server.close();});
    await server.connect(transport); await transport.handleRequest(req,res,body); return;
   }
   if(req.method!=='GET') return json(res,405,{error:'GET required'});
   if(path==='/api/workspaces') return json(res,200,workspaces);
   if(path==='/api/config') return json(res,200,{siteKey:process.env.TENSORPASS_SITE_KEY||''});
   if(path.startsWith('/sdk/') && sdkFiles.has(path.slice(5))){
    const data=await readFile(new URL('./node_modules/@tensorpass/aiconnect-elements/dist/'+path.slice(5),import.meta.url));
    return res.writeHead(200,{'content-type':'text/javascript; charset=utf-8'}).end(data);
   }
   const file=publicFiles.get(path); if(!file) return json(res,404,{error:'Not found'});
   const types={'index.html':'text/html','style.css':'text/css','app.mjs':'text/javascript'};
   res.writeHead(200,{'content-type':types[file]+'; charset=utf-8'}).end(await readFile(new URL('./public/'+file,import.meta.url)));
  }catch(e){console.error(e.message);if(!res.headersSent) json(res,500,{error:'Internal error'});else res.end();}
 });
}
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){
 const port=Number(process.env.PORT||7107);createRelayServer().listen(port,process.env.HOST||'127.0.0.1',()=>console.log('Relay: http://localhost:'+port));
}
