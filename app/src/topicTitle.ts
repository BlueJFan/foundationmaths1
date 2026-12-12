import type {Task} from './core'

const workedTitles:Record<string,string>={
  'week_07/W1':'Build the search tree',
  'week_07/W2':'Find meteorology',
  'week_07/W3':'Insert chemistry',
  'week_08/W1':'Trace A1',
  'week_08/W2':'Describe L(A)',
  'week_08/W3':'Run A5'
}

function plainTopic(text:string){
  return text
    .replace(/\\begin\{[^}]+\}([\s\S]*?)\\end\{[^}]+\}/g,' $1 ')
    .replace(/\\(?:text|mathrm|mathbb|mathcal|operatorname)\{([^{}]*)\}/g,'$1')
    .replace(/\\frac\{([^{}]*)\}\{([^{}]*)\}/g,'$1/$2')
    .replace(/\\(?:hline|cdot|times|ldots|dots|rightarrow|to|in|subseteq|cup|cap|left|right|big|Big|quad|qquad)\b/g,' ')
    .replace(/\\[a-zA-Z]+/g,' ')
    .replace(/[${}\\]/g,' ')
    .replace(/\s+/g,' ')
    .trim()
}

export function sidebarLabel(text:string){
  return plainTopic(text)
}

export function topicTitle({lesson,activity,part}:Task){
  const matrix=lesson.id==='week_07'&&part.id.match(/^T7\.4-(M\d+)$/)
  if(matrix)return 'Adjacency matrix '+matrix[1]
  if(part.id==='P2.2-covers')return 'Hasse covers'
  const named=workedTitles[lesson.id+'/'+part.id]
  if(named)return named
  const topic=lesson.concepts.find(c=>activity.conceptIds.includes(c.id))?.title
  const clean=plainTopic(topic??'')
  if(clean)return clean
  const prompt=plainTopic(part.prompt).replace(/[.!?].*$/,'')
  return prompt.slice(0,52)||'Practice question'
}
