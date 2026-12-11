import demo from './demo.json'
import { validate } from '../validate'
import type { Lesson } from '../types/lesson'

export const lessons: Lesson[] = [demo as Lesson].map(validate)
if (new Set(lessons.map(l=>l.id)).size!==lessons.length) throw Error('Duplicate lesson ID')
