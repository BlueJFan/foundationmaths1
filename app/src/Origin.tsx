import type {Part} from './types/lesson'

export function Origin({part}:{part:Part}){
  const label=part.originLabel
  const source=part.sourceRefs.find(r=>r.question)
  const kind={'Tutorial Exercise':'Tutorial','Small Group Tutorial':'SGT','Practice Work':'Practice','AI-Generated Extra':'Extra'}[label]
  const number=source?.sourceFile.match(/\d+/g)?.at(-1)
  return <span className={'origin '+kind}>{label}{source&&kind!=='Extra'&&' · '+kind+' '+(number??'')+' · Q'+source.question}</span>
}
