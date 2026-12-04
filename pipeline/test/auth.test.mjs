import test from 'node:test';
import assert from 'node:assert/strict';
import {handler} from '../handler.mjs';

test('sync rejects absent, invalid, and unconfigured tokens before accessing AWS',async()=>{
 const original=process.env.SYNC_TOKEN;
 try{
  const event={requestContext:{http:{method:'GET'}},headers:{}};
  delete process.env.SYNC_TOKEN;
  assert.equal((await handler({...event,headers:{authorization:'Bearer undefined'}})).statusCode,401);
  process.env.SYNC_TOKEN='a'.repeat(48);
  for(const authorization of [undefined,'Bearer wrong','Basic '+process.env.SYNC_TOKEN]){
   const result=await handler({...event,headers:{authorization}});
   assert.equal(result.statusCode,401);assert.equal(result.headers['cache-control'],'no-store');
   assert.deepEqual(JSON.parse(result.body),{error:'Unauthorized'});
  }
 }finally{if(original===undefined)delete process.env.SYNC_TOKEN;else process.env.SYNC_TOKEN=original;}
});
