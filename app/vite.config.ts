import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { defineConfig } from 'vite'
import type {Plugin} from 'vite'

const offlineShell:Plugin={
  name:'revision-studio-offline-shell',
  apply:'build',
  generateBundle(_options,bundle){
    const core=['index.html','manifest.webmanifest','favicon.svg']
    const assets=Object.values(bundle).filter(item=>{
      if(item.fileName==='sw.js'||item.fileName.startsWith('downloads/'))return false
      return item.type==='chunk'||/\.(?:css|woff2?|ttf|svg|png|webp)$/.test(item.fileName)
    }).map(item=>item.fileName)
    const precache=[...new Set([...core,...assets])]
    const source=`const CACHE='4ccs1fc1-shell-v1';\nconst PRECACHE=${JSON.stringify(precache)};\nself.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(PRECACHE)).then(()=>self.skipWaiting())));\nself.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(key=>key.startsWith('4ccs1fc1-')&&key!==CACHE).map(key=>caches.delete(key)))).then(()=>self.clients.claim())));\nself.addEventListener('fetch',event=>{const request=event.request;if(request.method!=='GET')return;const url=new URL(request.url);if(url.origin!==self.location.origin)return;if(url.pathname.includes('/downloads/')){event.respondWith(fetch(request).then(response=>{if(response.ok){const copy=response.clone();caches.open(CACHE).then(cache=>cache.put(request,copy))}return response}).catch(async()=>await caches.match(request)||Response.error()));return}if(request.mode==='navigate'){event.respondWith(fetch(request).catch(async()=>await caches.match(new URL('index.html',self.registration.scope).href)||Response.error()));return}event.respondWith(caches.match(request).then(cached=>cached||fetch(request).then(response=>{if(response.ok&&url.pathname.includes('/assets/')){const copy=response.clone();caches.open(CACHE).then(cache=>cache.put(request,copy))}return response}))) });\n`;
    this.emitFile({type:'asset',fileName:'sw.js',source})
  },
}
export default defineConfig({
  // GitHub Pages hosts this repository under /foundationmaths1/.
  // Keep the normal root path for local development and other deployments.
  base: process.env.VITE_BASE_PATH ?? '/',
  plugins: [react(), tailwindcss(),offlineShell],
  build: { rollupOptions: { output: { manualChunks: (id) => id.includes('/generated/courseMetadata.json')?'course-metadata':id.includes('/katex/') ? 'maths' : undefined } } }
})
