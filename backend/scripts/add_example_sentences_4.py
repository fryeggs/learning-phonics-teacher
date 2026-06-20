#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
为第四批一级汉字添加例句
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第四批汉字的例句数据
EXAMPLE_SENTENCES_4 = {
    "出": [
        {"content": "出来玩。", "pinyin": "chū lái wán", "meaning": "Come out to play."},
        {"content": "太阳出来了。", "pinyin": "tài yáng chū lái le", "meaning": "The sun came out."},
        {"content": "出门上学。", "pinyin": "chū mén shàng xué", "meaning": "Go out to school."}
    ],
    "入": [
        {"content": "进入房间。", "pinyin": "jìn rù fáng jiān", "meaning": "Enter the room."},
        {"content": "入学考试。", "pinyin": "rù xué kǎo shì", "meaning": "Entrance exam."},
        {"content": "日落西山。", "pinyin": "rì luò xī shān", "meaning": "The sun sets behind the mountains."}
    ],
    "回": [
        {"content": "回家吃饭。", "pinyin": "huí jiā chī fàn", "meaning": "Go home for dinner."},
        {"content": "回来了。", "pinyin": "huí lái le", "meaning": "Came back."},
        {"content": "回头看。", "pinyin": "huí tóu kàn", "meaning": "Look back."}
    ],
    "成": [
        {"content": "成功了。", "pinyin": "chéng gōng le", "meaning": "Succeeded."},
        {"content": "长成大树。", "pinyin": "zhǎng chéng dà shù", "meaning": "Grow into a big tree."},
        {"content": "成为朋友。", "pinyin": "chéng wéi péng yǒu", "meaning": "Become friends."}
    ],
    "变": [
        {"content": "变魔术。", "pinyin": "biàn mó shù", "meaning": "Do magic tricks."},
        {"content": "天气变冷了。", "pinyin": "tiān qì biàn lěng le", "meaning": "The weather became cold."},
        {"content": "变成蝴蝶。", "pinyin": "biàn chéng hú dié", "meaning": "Turn into a butterfly."}
    ],
    "动": [
        {"content": "运动健身。", "pinyin": "yùn dòng jiàn shēn", "meaning": "Exercise for fitness."},
        {"content": "不要动。", "pinyin": "bù yào dòng", "meaning": "Don't move."},
        {"content": "动物园。", "pinyin": "dòng wù yuán", "meaning": "Zoo."}
    ],
    "静": [
        {"content": "安静学习。", "pinyin": "ān jìng xué xí", "meaning": "Study quietly."},
        {"content": "静静地坐着。", "pinyin": "jìng jìng de zuò zhe", "meaning": "Sit quietly."},
        {"content": "夜深人静。", "pinyin": "yè shēn rén jìng", "meaning": "Deep in the night when all is quiet."}
    ],
    "忙": [
        {"content": "很忙。", "pinyin": "hěn máng", "meaning": "Very busy."},
        {"content": "忙着工作。", "pinyin": "máng zhe gōng zuò", "meaning": "Busy with work."},
        {"content": "帮忙做事。", "pinyin": "bāng máng zuò shì", "meaning": "Help with things."}
    ],
    "累": [
        {"content": "很累。", "pinyin": "hěn lèi", "meaning": "Very tired."},
        {"content": "累了休息。", "pinyin": "lèi le xiū xi", "meaning": "Rest when tired."},
        {"content": "不累。", "pinyin": "bù lèi", "meaning": "Not tired."}
    ],
    "高": [
        {"content": "很高兴。", "pinyin": "hěn gāo xìng", "meaning": "Very happy."},
        {"content": "高山。", "pinyin": "gāo shān", "meaning": "High mountain."},
        {"content": "长得很高。", "pinyin": "zhǎng de hěn gāo", "meaning": "Grew very tall."}
    ],
    "科": [
        {"content": "科学实验。", "pinyin": "kē xué shí yàn", "meaning": "Science experiment."},
        {"content": "学科知识。", "pinyin": "xué kē zhī shi", "meaning": "Subject knowledge."},
        {"content": "科技发展。", "pinyin": "kē jì fā zhǎn", "meaning": "Technology development."}
    ],
    "技": [
        {"content": "技术很好。", "pinyin": "jì shù hěn hǎo", "meaning": "Good technique."},
        {"content": "学技能。", "pinyin": "xué jì néng", "meaning": "Learn skills."},
        {"content": "技巧练习。", "pinyin": "jì qiǎo liàn xí", "meaning": "Practice techniques."}
    ],
    "建": [
        {"content": "建房子。", "pinyin": "jiàn fáng zi", "meaning": "Build a house."},
        {"content": "建设学校。", "pinyin": "jiàn shè xué xiào", "meaning": "Build a school."},
        {"content": "建议休息。", "pinyin": "jiàn yì xiū xi", "meaning": "Suggest taking a rest."}
    ],
    "社": [
        {"content": "社会生活。", "pinyin": "shè huì shēng huó", "meaning": "Social life."},
        {"content": "社区活动。", "pinyin": "shè qū huó dòng", "meaning": "Community activities."},
        {"content": "社团组织。", "pinyin": "shè tuán zǔ zhī", "meaning": "Club organization."}
    ],
    "文": [
        {"content": "中文课。", "pinyin": "zhōng wén kè", "meaning": "Chinese class."},
        {"content": "文化传统。", "pinyin": "wén huà chuán tǒng", "meaning": "Cultural tradition."},
        {"content": "文章写得好。", "pinyin": "wén zhāng xiě de hǎo", "meaning": "The article is well written."}
    ],
    "商": [
        {"content": "商店购物。", "pinyin": "shāng diàn gòu wù", "meaning": "Shopping at the store."},
        {"content": "商业活动。", "pinyin": "shāng yè huó dòng", "meaning": "Business activities."},
        {"content": "商量事情。", "pinyin": "shāng liáng shì qíng", "meaning": "Discuss matters."}
    ],
    "交": [
        {"content": "交朋友。", "pinyin": "jiāo péng yǒu", "meaning": "Make friends."},
        {"content": "交通便利。", "pinyin": "jiāo tōng biàn lì", "meaning": "Convenient transportation."},
        {"content": "交作业。", "pinyin": "jiāo zuò yè", "meaning": "Hand in homework."}
    ],
    "医": [
        {"content": "看医生。", "pinyin": "kàn yī shēng", "meaning": "See a doctor."},
        {"content": "医院治病。", "pinyin": "yī yuàn zhì bìng", "meaning": "Hospital treats illness."},
        {"content": "医疗技术。", "pinyin": "yī liáo jì shù", "meaning": "Medical technology."}
    ],
    "健": [
        {"content": "身体健康。", "pinyin": "shēn tǐ jiàn kāng", "meaning": "Good health."},
        {"content": "健康饮食。", "pinyin": "jiàn kāng yǐn shí", "meaning": "Healthy diet."},
        {"content": "健身运动。", "pinyin": "jiàn shēn yùn dòng", "meaning": "Fitness exercise."}
    ],
    "育": [
        {"content": "教育孩子。", "pinyin": "jiào yù hái zi", "meaning": "Educate children."},
        {"content": "体育课。", "pinyin": "tǐ yù kè", "meaning": "Physical education class."},
        {"content": "培育花草。", "pinyin": "péi yù huā cǎo", "meaning": "Cultivate flowers and plants."}
    ],
    "知": [
        {"content": "知道答案。", "pinyin": "zhī dào dá àn", "meaning": "Know the answer."},
        {"content": "知识丰富。", "pinyin": "zhī shi fēng fù", "meaning": "Rich in knowledge."},
        {"content": "不知道。", "pinyin": "bù zhī dào", "meaning": "Don't know."}
    ],
    "得": [
        {"content": "得到礼物。", "pinyin": "dé dào lǐ wù", "meaning": "Get a gift."},
        {"content": "做得很好。", "pinyin": "zuò de hěn hǎo", "meaning": "Did very well."},
        {"content": "得分了。", "pinyin": "dé fēn le", "meaning": "Scored points."}
    ],
    "让": [
        {"content": "让座位。", "pinyin": "ràng zuò wèi", "meaning": "Give up a seat."},
        {"content": "让我来。", "pinyin": "ràng wǒ lái", "meaning": "Let me do it."},
        {"content": "让路。", "pinyin": "ràng lù", "meaning": "Make way."}
    ],
    "感": [
        {"content": "感谢老师。", "pinyin": "gǎn xiè lǎo shī", "meaning": "Thank the teacher."},
        {"content": "感觉很好。", "pinyin": "gǎn jué hěn hǎo", "meaning": "Feel very good."},
        {"content": "感冒了。", "pinyin": "gǎn mào le", "meaning": "Caught a cold."}
    ],
    "送": [
        {"content": "送礼物。", "pinyin": "sòng lǐ wù", "meaning": "Give a gift."},
        {"content": "送朋友回家。", "pinyin": "sòng péng yǒu huí jiā", "meaning": "Walk a friend home."},
        {"content": "送花。", "pinyin": "sòng huā", "meaning": "Give flowers."}
    ],
    "带": [
        {"content": "带书包。", "pinyin": "dài shū bāo", "meaning": "Carry a schoolbag."},
        {"content": "带小朋友玩。", "pinyin": "dài xiǎo péng yǒu wán", "meaning": "Play with children."},
        {"content": "带路。", "pinyin": "dài lù", "meaning": "Lead the way."}
    ],
    "饭": [
        {"content": "吃饭时间。", "pinyin": "chī fàn shí jiān", "meaning": "Meal time."},
        {"content": "做饭。", "pinyin": "zuò fàn", "meaning": "Cook rice."},
        {"content": "米饭很香。", "pinyin": "mǐ fàn hěn xiāng", "meaning": "The rice smells good."}
    ],
    "路": [
        {"content": "走路上学。", "pinyin": "zǒu lù shàng xué", "meaning": "Walk to school."},
        {"content": "马路很宽。", "pinyin": "mǎ lù hěn kuān", "meaning": "The road is very wide."},
        {"content": "迷路了。", "pinyin": "mí lù le", "meaning": "Got lost."}
    ],
    "钱": [
        {"content": "买东西要钱。", "pinyin": "mǎi dōng xi yào qián", "meaning": "Need money to buy things."},
        {"content": "存钱。", "pinyin": "cún qián", "meaning": "Save money."},
        {"content": "零花钱。", "pinyin": "líng huā qián", "meaning": "Pocket money."}
    ]
}

def add_example_sentences_4():
    """为第四批一级汉字添加例句"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        added_count = 0
        
        for character, sentences in EXAMPLE_SENTENCES_4.items():
            # 获取汉字ID
            cursor.execute(
                "SELECT id FROM characters WHERE character = ? AND level = 1",
                (character,)
            )
            result = cursor.fetchone()
            
            if result:
                character_id = result[0]
                
                for sentence_data in sentences:
                    # 检查例句是否已存在
                    cursor.execute(
                        "SELECT id FROM sentences WHERE content = ? AND target_character_id = ?",
                        (sentence_data["content"], character_id)
                    )
                    existing = cursor.fetchone()
                    
                    if not existing:
                        # 添加例句
                        cursor.execute("""
                            INSERT INTO sentences (
                                content, target_character_id, difficulty_level, 
                                sentence_type, length, pinyin, meaning, 
                                usage_count, is_active, is_system, source
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            sentence_data["content"],
                            character_id,
                            1,  # difficulty_level
                            'daily',  # sentence_type
                            len(sentence_data["content"]),  # length
                            sentence_data["pinyin"],
                            sentence_data["meaning"],
                            0,  # usage_count
                            True,  # is_active
                            True,  # is_system
                            'manual'  # source
                        ))
                        added_count += 1
                        print(f"添加例句: {character} - {sentence_data['content']}")
        
        # 提交更改
        conn.commit()
        print(f"\n成功添加了 {added_count} 个例句")
        
        # 检查更新后的统计
        cursor.execute('SELECT COUNT(*) FROM sentences')
        total_count = cursor.fetchone()[0]
        print(f"数据库中总例句数: {total_count}")
        
        conn.close()
        
    except Exception as e:
        print(f"添加例句失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("开始添加第四批一级汉字例句...")
    success = add_example_sentences_4()
    if success:
        print("第四批例句添加完成！")
    else:
        print("第四批例句添加失败！")
