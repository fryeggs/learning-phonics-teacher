# -*- coding: utf-8 -*-
"""Human-curated cumulative micro-stories for the child phonics loop.

The stories are deliberately short.  `heart_words` are the few support words
that are introduced as whole words instead of being claimed as decodable from
the learner's current code.  Runtime analysis supplies tap-to-help information
for the remaining words, but this file remains the reviewed source of truth for
the text and comprehension question.
"""

DECODABLE_STORIES = [
    {
        "id": "starter-sit",
        "unlock_order": 8,
        "title": "一起坐下",
        "target_graphemes": ["s", "a", "t", "p", "i", "n", "m", "d"],
        "sentences": ["Dad sat.", "A man sat."],
        "heart_words": ["a"],
        "question": "谁坐下了？",
        "choices": ["爸爸和一个男人", "一只鸭子和一条鱼", "一只狗和一只狐狸"],
        "answer": "爸爸和一个男人",
        "explanation": "故事先说 Dad sat，接着说 a man sat。",
    },
    {
        "id": "dig-together",
        "unlock_order": 18,
        "title": "一起挖",
        "target_graphemes": ["d", "g", "c/k", "i", "o"],
        "sentences": ["A pig can dig.", "A kid can dig."],
        "heart_words": ["a"],
        "question": "谁会挖？",
        "choices": ["猪和孩子", "猫和鸡", "鱼和狐狸"],
        "answer": "猪和孩子",
        "explanation": "两句话都以 can dig 结尾，主角分别是 pig 和 kid。",
    },
    {
        "id": "bed-friends",
        "unlock_order": 30,
        "title": "床上的朋友",
        "target_graphemes": ["e", "o", "h", "c/k"],
        "sentences": ["The hen is on the bed.", "The cat is on the bed."],
        "heart_words": ["the", "is"],
        "question": "谁在床上？",
        "choices": ["母鸡和猫", "猪和狗", "男孩和女孩"],
        "answer": "母鸡和猫",
        "explanation": "hen 和 cat 都在 bed 上。",
    },
    {
        "id": "ship-shop",
        "unlock_order": 43,
        "title": "船边的小店",
        "target_graphemes": ["sh", "ch", "th", "i"],
        "sentences": ["The ship is at the shop.", "A fish is in the ship."],
        "heart_words": ["the", "is", "a"],
        "question": "鱼在哪里？",
        "choices": ["在船里", "在商店里", "在树上"],
        "answer": "在船里",
        "explanation": "第二句是 A fish is in the ship。",
    },
    {
        "id": "cake-day",
        "unlock_order": 55,
        "title": "做蛋糕",
        "target_graphemes": ["a_e", "i_e", "o_e"],
        "sentences": ["Jake can make a cake.", "The cake is on a plate."],
        "heart_words": ["a", "the", "is"],
        "question": "Jake 做了什么？",
        "choices": ["蛋糕", "小船", "风筝"],
        "answer": "蛋糕",
        "explanation": "第一句里的 make a cake 就是做一个蛋糕。",
    },
    {
        "id": "rain-train",
        "unlock_order": 66,
        "title": "雨中的火车",
        "target_graphemes": ["ai", "oa", "ee"],
        "sentences": ["Rain hits the train.", "The train is on the road."],
        "heart_words": ["the", "is"],
        "question": "火车在哪里？",
        "choices": ["在路上", "在房间里", "在树上"],
        "answer": "在路上",
        "explanation": "第二句直接说 The train is on the road。",
    },
    {
        "id": "farm-star",
        "unlock_order": 76,
        "title": "农场的星星",
        "target_graphemes": ["ar", "ir", "or"],
        "sentences": ["A star is over the farm.", "A bird is in the barn."],
        "heart_words": ["a", "the", "is"],
        "question": "小鸟在哪里？",
        "choices": ["在谷仓里", "在星星上", "在小船里"],
        "answer": "在谷仓里",
        "explanation": "第二句里的 in the barn 表示在谷仓里。",
    },
    {
        "id": "brown-cow",
        "unlock_order": 86,
        "title": "镇上的奶牛",
        "target_graphemes": ["ow", "ou", "oy"],
        "sentences": ["A brown cow is in town.", "The boy can point at the cow."],
        "heart_words": ["a", "the", "is"],
        "question": "什么在镇上？",
        "choices": ["一头棕色奶牛", "一只蓝色小鸟", "一艘绿色小船"],
        "answer": "一头棕色奶牛",
        "explanation": "第一句是 A brown cow is in town。",
    },
    {
        "id": "moon-song",
        "unlock_order": 96,
        "title": "月光下的歌",
        "target_graphemes": ["oo", "ing", "ed"],
        "sentences": ["The boy is looking at the moon.", "He started singing."],
        "heart_words": ["the", "is", "he"],
        "question": "男孩开始做什么？",
        "choices": ["唱歌", "睡觉", "画画"],
        "answer": "唱歌",
        "explanation": "started singing 表示开始唱歌。",
    },
    {
        "id": "wet-road",
        "unlock_order": 101,
        "title": "为什么路湿了",
        "target_graphemes": ["said", "was", "because"],
        "sentences": ["People said the road was wet.", "It was wet because of rain."],
        "heart_words": ["the", "of"],
        "question": "路为什么湿了？",
        "choices": ["因为下雨", "因为下雪", "因为刮风"],
        "answer": "因为下雨",
        "explanation": "最后一句说 because of rain。",
    },
]


def select_story(course_order: int, focus_grapheme: str):
    """Select the newest unlocked story, preferring a matching target code."""

    unlocked = [story for story in DECODABLE_STORIES if story["unlock_order"] <= max(8, course_order)]
    matching = [story for story in unlocked if focus_grapheme in story["target_graphemes"]]
    return (matching or unlocked)[-1]
