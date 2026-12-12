export type StudyTaskTiming = { estimatedMinutes: number; role?: string; activityRole?: string }
export type StudyTiming = { learn: number; practice: number; total: number }

export function studyTiming(concepts: readonly { estimatedMinutes: number }[], tasks: readonly StudyTaskTiming[]): StudyTiming {
  const conceptMinutes = concepts.reduce((sum, concept) => sum + concept.estimatedMinutes, 0)
  const workedMinutes = tasks.filter(task => (task.activityRole ?? task.role) === 'worked')
    .reduce((sum, task) => sum + task.estimatedMinutes, 0)
  const practice = tasks.filter(task => (task.activityRole ?? task.role) === 'practice')
    .reduce((sum, task) => sum + task.estimatedMinutes, 0)
  const learn = conceptMinutes + workedMinutes
  return { learn, practice, total: learn + practice }
}

export function mockDurationMinutes(tasks: readonly { part: { estimatedMinutes: number } }[], fixed120 = false): number {
  if (fixed120) return 120
  const solvingMinutes = tasks.reduce((sum, task) => sum + task.part.estimatedMinutes, 0)
  if (!solvingMinutes) return 0

  const target = solvingMinutes * 1.12
  const firstFiveMinuteMark = Math.ceil(solvingMinutes * 1.1 / 5) * 5
  const lastFiveMinuteMark = Math.floor(solvingMinutes * 1.15 / 5) * 5
  if (firstFiveMinuteMark <= lastFiveMinuteMark) {
    return Math.min(lastFiveMinuteMark, Math.max(firstFiveMinuteMark, Math.round(target / 5) * 5))
  }
  return Math.max(solvingMinutes + 1, Math.round(target))
}
