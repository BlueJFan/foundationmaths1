// Bundle local fonts, maths, React and the same print layouts as the UI.
import {build} from 'vite'
import {resolve} from 'node:path'
await build({
  configFile:false, define:{'process.env.NODE_ENV':JSON.stringify('production')},
  publicDir:false,
  build:{
    outDir:resolve(process.argv[2]),
    emptyOutDir:false,
    lib:{entry:'src/export.tsx',name:'StudioPrint',formats:['iife'],fileName:()=> 'print.js',cssFileName:'print'}
  }
})
