// Entirely fictional customer data. No private data or credentials are stored here.
export const workspaces = [
  {id:'atlas', name:'Atlas Logistics', industry:'Logistics', owner:'Implementation', target:'Jan 12', checks:[
    {name:'SSO',status:'ready',detail:'SAML metadata validated'},
    {name:'Data import',status:'blocked',detail:'Mapping for shipment_id missing; customer to confirm CSV schema'},
    {name:'API access',status:'ready',detail:'Read-only sandbox token verified'},
    {name:'Acceptance testing',status:'pending',detail:'Schedule after import validation'}]},
  {id:'ember',name:'Ember Commerce',industry:'Retail',owner:'Solutions',target:'Jan 18',checks:[
    {name:'SSO',status:'pending',detail:'Awaiting identity provider metadata'},
    {name:'Data import',status:'ready',detail:'Sample catalog imported'},
    {name:'API access',status:'blocked',detail:'Sandbox returns HTTP 429; agree on test rate limit'},
    {name:'Acceptance testing',status:'pending',detail:'Test checkout and retry workflow'}]},
  {id:'north',name:'Northstar Studio',industry:'Professional services',owner:'Implementation',target:'Jan 10',checks:[
    {name:'SSO',status:'ready',detail:'OAuth test login successful'},
    {name:'Data import',status:'ready',detail:'Schema and row counts reconciled'},
    {name:'API access',status:'ready',detail:'Sandbox permissions verified'},
    {name:'Acceptance testing',status:'ready',detail:'Acceptance criteria signed off'}]}
];
const object = (properties, required=[])=>({type:'object',properties,required,additionalProperties:false});
const idSchema={type:'string',enum:workspaces.map(w=>w.id)};
const annotations={readOnlyHint:true,destructiveHint:false,idempotentHint:true,openWorldHint:false};
export const tools=[
 {name:'list_workspaces',description:'List fictional customer workspaces, readiness counts and target dates. Use before comparing readiness.',inputSchema:object({}),annotations},
 {name:'get_workspace',description:'Return source checkpoint status and exact notes for one fictional workspace. Cite checkpoint names and distinguish blocked from pending.',inputSchema:object({id:idSchema},['id']),annotations},
 {name:'list_blockers',description:'List blocked checkpoints across the fictional workspaces, with source workspace and exact evidence. Optionally filter by workspace ID.',inputSchema:object({id:idSchema}),annotations}
];
export function runTool(name,args={}){
 if(!args || typeof args!=='object'||Array.isArray(args)) throw Error('Arguments must be an object.');
 if(!tools.some(t=>t.name===name)) throw Error('Unknown tool.');
 if(Object.keys(args).some(k=>k!=='id') || (name==='list_workspaces' && Object.keys(args).length)) throw Error('Unexpected argument.');
 if('id' in args && !workspaces.some(w=>w.id===args.id)) throw Error('Unknown workspace ID.');
 if(name==='get_workspace' && !args.id) throw Error('Workspace ID required.');
 const summarize=w=>({id:w.id,name:w.name,industry:w.industry,target:w.target,ready:w.checks.filter(c=>c.status==='ready').length,total:w.checks.length,blocked:w.checks.filter(c=>c.status==='blocked').length});
 if(name==='list_workspaces') return workspaces.map(summarize);
 if(name==='get_workspace') return workspaces.find(w=>w.id===args.id);
 return workspaces.filter(w=>!args.id||w.id===args.id).flatMap(w=>w.checks.filter(c=>c.status==='blocked').map(c=>({workspace:w.name,id:w.id,checkpoint:c.name,evidence:c.detail})));
}
