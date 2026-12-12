export function shouldHandleShortcut(target:EventTarget|null,modalOpen=false):boolean{
  if(modalOpen)return false
  if(!target||typeof target!=='object'||!('closest' in target))return false
  const element=target as Element
  if(element.closest('input,textarea,select,[contenteditable="true"],[role="dialog"],dialog[open],.search-palette'))return false
  return true
}

export type QuestionShortcut='check'|'next'|'previous'|'hint'|'flag'|'scratchpad'|'toggle-shortcut-help'|{option:number}
export function questionShortcut(key:string):QuestionShortcut|undefined{
  if(/^[1-6]$/.test(key))return {option:Number(key)-1}
  if(key==='Enter')return 'check'
  if(key==='ArrowLeft')return 'previous'
  if(key==='ArrowRight')return 'next'
  const normalized=key.toLowerCase()
  if(normalized==='h')return 'hint'
  if(normalized==='f')return 'flag'
  if(normalized==='s')return 'scratchpad'
  if(key==='?')return 'toggle-shortcut-help'
}
