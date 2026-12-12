import type {Lesson} from '../types/lesson'
export const lessonLoaders:Record<string,()=>Promise<Lesson>>={
  "4ccs1fc1/week_01":()=>import("../lessons/week_01.json").then(m=>m.default as Lesson),
  "4ccs1fc1/week_02":()=>import("../lessons/week_02.json").then(m=>m.default as Lesson),
  "4ccs1fc1/week_03":()=>import("../lessons/week_03.json").then(m=>m.default as Lesson),
  "4ccs1fc1/week_04":()=>import("../lessons/week_04.json").then(m=>m.default as Lesson),
  "4ccs1fc1/week_05":()=>import("../lessons/week_05.json").then(m=>m.default as Lesson),
  "4ccs1fc1/week_06":()=>import("../lessons/week_06.json").then(m=>m.default as Lesson),
  "4ccs1fc1/week_07":()=>import("../lessons/week_07.json").then(m=>m.default as Lesson),
  "4ccs1fc1/week_08":()=>import("../lessons/week_08.json").then(m=>m.default as Lesson),
  "4ccs1fc1/week_09":()=>import("../lessons/week_09.json").then(m=>m.default as Lesson),
  "4ccs1fc1/week_10":()=>import("../lessons/week_10.json").then(m=>m.default as Lesson),
  "4ccs1fc1/week_11":()=>import("../lessons/week_11.json").then(m=>m.default as Lesson),
}
