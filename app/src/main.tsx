import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'
import {current} from './modules'

document.title=current.code==='4CCS1FC1'?'4CCS1FC1 Foundations of Computing 1 revision':current.code+' '+current.name+' revision'
if(import.meta.env.PROD&&'serviceWorker' in navigator){
  window.addEventListener('load',()=>void navigator.serviceWorker.register(import.meta.env.BASE_URL+'sw.js').catch(()=>{}),{once:true})
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
