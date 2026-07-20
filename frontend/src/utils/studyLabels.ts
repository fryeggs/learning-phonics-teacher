const stageLabels: Readonly<Record<string, string>> = {
  warm_up: '热身：想起旧音',
  sound_build: '新音：摆进音素格',
  word_work: '练习：读词和拼写',
  transfer: '迁移：换一个词试试',
  repair: '回教：只修一个音块',
  repair_check: '回访：撤提示换词独立做',
  story: '应用：读微故事',
}

const practiceLabels: Readonly<Record<string, string>> = {
  recall: '旧知识回忆',
  focus: '今天的重点',
  transfer: '换词迁移',
  repair: '老师引导重试',
  repair_check: '本课出口复测',
  practice: '独立练习',
}

export const lessonStageLabel = (stage: string) => stageLabels[stage] || '自然拼读小课'
export const practiceKindLabel = (kind: string) => practiceLabels[kind] || '自然拼读练习'
