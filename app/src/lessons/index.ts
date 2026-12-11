import week01 from './week_01.json'
import { validate } from '../validate'
import type { Lesson } from '../types/lesson'

export const lessons: Lesson[] = [week01 as Lesson].map(validate)
if (new Set(lessons.map(l=>l.id)).size!==lessons.length) throw Error('Duplicate lesson ID')
