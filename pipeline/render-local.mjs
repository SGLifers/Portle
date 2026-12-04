import fs from 'node:fs/promises';
import path from 'node:path';
import {render} from './renderer/render.mjs';
import {sha} from './core.mjs';
const [source,output,seed='local-review']=process.argv.slice(2);
if(!source||!output)throw Error('Usage: node render-local.mjs scene.json output-directory [seed]');
const scene=JSON.parse(await fs.readFile(source)),recipe=JSON.parse(await fs.readFile(new URL('./recipe.json',import.meta.url)));
const result=await render(scene,recipe,seed);await fs.mkdir(output,{recursive:true});
const images=[];for(const [i,b] of result.images.entries()){const file=sha(b)+'.png';await fs.writeFile(path.join(output,file),b);images.push({stage:i+1,file,bytes:b.length});}
await fs.writeFile(path.join(output,'review.json'),JSON.stringify({mapId:scene.mapId,counts:result.counts,connectionCounts:result.connectionCounts,images},null,2));
console.log(JSON.stringify({counts:result.counts,connectionCounts:result.connectionCounts,images:images.length,bytes:images.reduce((n,i)=>n+i.bytes,0)}));
