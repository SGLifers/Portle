import http from 'node:http';
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import puppeteer from 'puppeteer-core';
import {captureDimensions} from './framing.mjs';
const root=path.dirname(fileURLToPath(import.meta.url));

export async function render(scene,recipe,seed){
  if(!scene.nodes?.length||!recipe.version)throw Error('Missing render input');
  const capture=captureDimensions(recipe);
  const files=new Map([['/','index.html'],['/view.mjs','view.mjs'],['/framing.mjs','framing.mjs'],['/camera-quality.mjs','camera-quality.mjs'],['/local-views.mjs','local-views.mjs'],['/hard-clues.mjs','hard-clues.mjs'],['/geometry.mjs','geometry.mjs'],['/stroke.mjs','stroke.mjs'],['/atlas-batch.js','atlas-batch.js'],['/portal-groups.js','portal-groups.js'],['/three.js','vendor/three.module.js']]);
  const server=http.createServer(async(req,res)=>{
    const file=files.get(req.url);if(!file){res.writeHead(404).end();return;}
    try{res.setHeader('Content-Type',file.endsWith('.html')?'text/html':'text/javascript');res.end(await fs.readFile(path.join(root,file)));}catch{res.writeHead(500).end();}
  });
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  let browser;
  try{
    let options={executablePath:process.env.PORTLE_CHROME,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--hide-scrollbars']};
    if(process.env.AWS_LAMBDA_FUNCTION_NAME){const {default:chromium}=await import('@sparticuz/chromium');options={...options,executablePath:await chromium.executablePath(),args:[...chromium.args,'--enable-unsafe-swiftshader']};}
    if(!options.executablePath)throw Error('Set PORTLE_CHROME for local rendering');
    browser=await puppeteer.launch(options);
    const page=await browser.newPage();await page.setViewport({width:recipe.width,height:recipe.height,deviceScaleFactor:capture.scale});
    const failures=[];page.on('pageerror',e=>failures.push(e.message));
    await page.goto(`http://127.0.0.1:${server.address().port}/`,{waitUntil:'networkidle0'});
    await page.waitForFunction('typeof window.renderClue === "function"');
    const setup=await page.evaluate(({scene,recipe,seed})=>window.prepare(scene,recipe,seed),{scene,recipe,seed});
    async function captureSet(metadata){
      const images=[];
      for(let stage=0;stage<6;stage++){
        const visiblePixels=await page.evaluate(i=>window.renderClue(i),stage);
        if(visiblePixels<(metadata.framing==='local-perspective'?2000:10)*capture.scale**2)throw Error('Blank or invisible clue');
        images.push(Buffer.from(await page.screenshot({type:'png',omitBackground:false,...(metadata.crop?{clip:metadata.crop}:{})})));
      }
      return {images,...metadata};
    }
    const result=await captureSet(setup);
    if(recipe.hardClues===true)result.variants={hard:await captureSet(await page.evaluate(()=>window.prepareHardClues()))};
    if(failures.length)throw Error('Browser rendering failed');
    return result;
  }finally{await browser?.close();await new Promise(r=>server.close(r));}
}
