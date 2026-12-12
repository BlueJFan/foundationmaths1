import type {Part} from './types/lesson'

export function Origin({part}:{part:Part}){
  const label=part.originLabel
  const source=part.sourceRefs.find(r=>r.question)
  const kind={'Tutorial Exercise':'Tutorial','Small Group Tutorial':'SGT','Practice Work':'Practice','Mock Quiz':'MockQuiz','AI-Generated Extra':'Extra'}[label]
  const number=source?.sourceFile.match(/\d+/g)?.at(-1)
  const provenance=source&&kind==='MockQuiz'?' · Q'+source.question:source&&kind!=='Extra'?' · Sheet '+(number??'')+' · Q'+source.question:''
  return <span className={'origin '+kind} aria-label={label+provenance}>{label}{provenance}</span>
}
