#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
为第六批一级汉字添加例句
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第六批汉字的例句数据
EXAMPLE_SENTENCES_6 = {
    "说": [
        {"content": "说话要礼貌。", "pinyin": "shuō huà yào lǐ mào", "meaning": "Speak politely."},
        {"content": "老师在说故事。", "pinyin": "lǎo shī zài shuō gù shi", "meaning": "The teacher is telling a story."},
        {"content": "不要说谎。", "pinyin": "bù yào shuō huǎng", "meaning": "Don't lie."}
    ],
    "话": [
        {"content": "听话的孩子。", "pinyin": "tīng huà de hái zi", "meaning": "Obedient child."},
        {"content": "说话算数。", "pinyin": "shuō huà suàn shù", "meaning": "Keep one's word."},
        {"content": "电话响了。", "pinyin": "diàn huà xiǎng le", "meaning": "The phone rang."}
    ],
    "听": [
        {"content": "听音乐。", "pinyin": "tīng yīn yuè", "meaning": "Listen to music."},
        {"content": "认真听课。", "pinyin": "rèn zhēn tīng kè", "meaning": "Listen to class carefully."},
        {"content": "听见鸟叫。", "pinyin": "tīng jiàn niǎo jiào", "meaning": "Hear birds singing."}
    ],
    "看": [
        {"content": "看书学习。", "pinyin": "kàn shū xué xí", "meaning": "Read books to study."},
        {"content": "看电视。", "pinyin": "kàn diàn shì", "meaning": "Watch TV."},
        {"content": "看见彩虹。", "pinyin": "kàn jiàn cǎi hóng", "meaning": "See a rainbow."}
    ],
    "真": [
        {"content": "真的吗？", "pinyin": "zhēn de ma", "meaning": "Really?"},
        {"content": "真好看。", "pinyin": "zhēn hǎo kàn", "meaning": "Really beautiful."},
        {"content": "说真话。", "pinyin": "shuō zhēn huà", "meaning": "Tell the truth."}
    ],
    "假": [
        {"content": "假期到了。", "pinyin": "jià qī dào le", "meaning": "Holiday has arrived."},
        {"content": "假装睡觉。", "pinyin": "jiǎ zhuāng shuì jiào", "meaning": "Pretend to sleep."},
        {"content": "真假难辨。", "pinyin": "zhēn jiǎ nán biàn", "meaning": "Hard to tell true from false."}
    ],
    "全": [
        {"content": "全家人。", "pinyin": "quán jiā rén", "meaning": "The whole family."},
        {"content": "全部完成。", "pinyin": "quán bù wán chéng", "meaning": "All completed."},
        {"content": "安全第一。", "pinyin": "ān quán dì yī", "meaning": "Safety first."}
    ],
    "半": [
        {"content": "半个苹果。", "pinyin": "bàn gè píng guǒ", "meaning": "Half an apple."},
        {"content": "半夜时分。", "pinyin": "bàn yè shí fēn", "meaning": "Midnight."},
        {"content": "一年半。", "pinyin": "yī nián bàn", "meaning": "One and a half years."}
    ],
    "早": [
        {"content": "早上好。", "pinyin": "zǎo shang hǎo", "meaning": "Good morning."},
        {"content": "早起锻炼。", "pinyin": "zǎo qǐ duàn liàn", "meaning": "Get up early to exercise."},
        {"content": "早睡早起。", "pinyin": "zǎo shuì zǎo qǐ", "meaning": "Early to bed, early to rise."}
    ],
    "晚": [
        {"content": "晚上好。", "pinyin": "wǎn shang hǎo", "meaning": "Good evening."},
        {"content": "晚饭时间。", "pinyin": "wǎn fàn shí jiān", "meaning": "Dinner time."},
        {"content": "不要太晚。", "pinyin": "bù yào tài wǎn", "meaning": "Don't be too late."}
    ],
    "爱": [
        {"content": "爱护环境。", "pinyin": "ài hù huán jìng", "meaning": "Protect the environment."},
        {"content": "爱学习。", "pinyin": "ài xué xí", "meaning": "Love learning."},
        {"content": "可爱的小猫。", "pinyin": "kě ài de xiǎo māo", "meaning": "Cute little cat."}
    ],
    "喜": [
        {"content": "喜欢画画。", "pinyin": "xǐ huan huà huà", "meaning": "Like drawing."},
        {"content": "喜悦的心情。", "pinyin": "xǐ yuè de xīn qíng", "meaning": "Joyful mood."},
        {"content": "喜事连连。", "pinyin": "xǐ shì lián lián", "meaning": "Good news one after another."}
    ],
    "课": [
        {"content": "上课时间。", "pinyin": "shàng kè shí jiān", "meaning": "Class time."},
        {"content": "语文课。", "pinyin": "yǔ wén kè", "meaning": "Chinese class."},
        {"content": "课外活动。", "pinyin": "kè wài huó dòng", "meaning": "Extracurricular activities."}
    ],
    "工": [
        {"content": "工人叔叔。", "pinyin": "gōng rén shū shu", "meaning": "Worker uncle."},
        {"content": "工作努力。", "pinyin": "gōng zuò nǔ lì", "meaning": "Work hard."},
        {"content": "手工制作。", "pinyin": "shǒu gōng zhì zuò", "meaning": "Handmade."}
    ],
    "住": [
        {"content": "住在学校。", "pinyin": "zhù zài xué xiào", "meaning": "Live at school."},
        {"content": "住房问题。", "pinyin": "zhù fáng wèn tí", "meaning": "Housing problem."},
        {"content": "记住了。", "pinyin": "jì zhù le", "meaning": "Remembered."}
    ],
    "父": [
        {"content": "父亲节。", "pinyin": "fù qīn jié", "meaning": "Father's Day."},
        {"content": "父母亲。", "pinyin": "fù mǔ qīn", "meaning": "Parents."},
        {"content": "祖父爷爷。", "pinyin": "zǔ fù yé ye", "meaning": "Grandfather."}
    ],
    "母": [
        {"content": "母亲节。", "pinyin": "mǔ qīn jié", "meaning": "Mother's Day."},
        {"content": "母爱伟大。", "pinyin": "mǔ ài wěi dà", "meaning": "Mother's love is great."},
        {"content": "祖母奶奶。", "pinyin": "zǔ mǔ nǎi nai", "meaning": "Grandmother."}
    ],
    "子": [
        {"content": "儿子女儿。", "pinyin": "ér zi nǚ ér", "meaning": "Son and daughter."},
        {"content": "孩子们。", "pinyin": "hái zi men", "meaning": "Children."},
        {"content": "桌子椅子。", "pinyin": "zhuō zi yǐ zi", "meaning": "Table and chair."}
    ],
    "女": [
        {"content": "女孩子。", "pinyin": "nǚ hái zi", "meaning": "Girl."},
        {"content": "女老师。", "pinyin": "nǚ lǎo shī", "meaning": "Female teacher."},
        {"content": "女儿很乖。", "pinyin": "nǚ ér hěn guāi", "meaning": "Daughter is very well-behaved."}
    ],
    "男": [
        {"content": "男孩子。", "pinyin": "nán hái zi", "meaning": "Boy."},
        {"content": "男老师。", "pinyin": "nán lǎo shī", "meaning": "Male teacher."},
        {"content": "男女平等。", "pinyin": "nán nǚ píng děng", "meaning": "Gender equality."}
    ],
    "衣": [
        {"content": "穿衣服。", "pinyin": "chuān yī fu", "meaning": "Wear clothes."},
        {"content": "洗衣服。", "pinyin": "xǐ yī fu", "meaning": "Wash clothes."},
        {"content": "衣食住行。", "pinyin": "yī shí zhù xíng", "meaning": "Clothing, food, housing, transportation."}
    ],
    "穿": [
        {"content": "穿新衣。", "pinyin": "chuān xīn yī", "meaning": "Wear new clothes."},
        {"content": "穿鞋子。", "pinyin": "chuān xié zi", "meaning": "Wear shoes."},
        {"content": "穿过马路。", "pinyin": "chuān guò mǎ lù", "meaning": "Cross the road."}
    ],
    "肉": [
        {"content": "吃肉。", "pinyin": "chī ròu", "meaning": "Eat meat."},
        {"content": "猪肉牛肉。", "pinyin": "zhū ròu niú ròu", "meaning": "Pork and beef."},
        {"content": "肌肉发达。", "pinyin": "jī ròu fā dá", "meaning": "Well-developed muscles."}
    ],
    "蛋": [
        {"content": "鸡蛋营养。", "pinyin": "jī dàn yíng yǎng", "meaning": "Eggs are nutritious."},
        {"content": "煮鸡蛋。", "pinyin": "zhǔ jī dàn", "meaning": "Boil eggs."},
        {"content": "蛋糕很甜。", "pinyin": "dàn gāo hěn tián", "meaning": "Cake is very sweet."}
    ],
    "奶": [
        {"content": "喝牛奶。", "pinyin": "hē niú nǎi", "meaning": "Drink milk."},
        {"content": "奶奶很慈祥。", "pinyin": "nǎi nai hěn cí xiáng", "meaning": "Grandma is very kind."},
        {"content": "奶制品。", "pinyin": "nǎi zhì pǐn", "meaning": "Dairy products."}
    ],
    "碗": [
        {"content": "洗碗。", "pinyin": "xǐ wǎn", "meaning": "Wash dishes."},
        {"content": "一碗饭。", "pinyin": "yī wǎn fàn", "meaning": "A bowl of rice."},
        {"content": "碗筷餐具。", "pinyin": "wǎn kuài cān jù", "meaning": "Bowls, chopsticks, and tableware."}
    ],
    "杯": [
        {"content": "水杯。", "pinyin": "shuǐ bēi", "meaning": "Water cup."},
        {"content": "一杯茶。", "pinyin": "yī bēi chá", "meaning": "A cup of tea."},
        {"content": "杯子破了。", "pinyin": "bēi zi pò le", "meaning": "The cup is broken."}
    ]
}

def add_example_sentences_6():
    """为第六批一级汉字添加例句"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        added_count = 0
        
        for character, sentences in EXAMPLE_SENTENCES_6.items():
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
    print("开始添加第六批一级汉字例句...")
    success = add_example_sentences_6()
    if success:
        print("第六批例句添加完成！")
    else:
        print("第六批例句添加失败！")
