#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
为第七批一级汉字添加例句
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第七批汉字的例句数据
EXAMPLE_SENTENCES_7 = {
    "帮": [
        {"content": "帮助别人。", "pinyin": "bāng zhù bié rén", "meaning": "Help others."},
        {"content": "帮妈妈做家务。", "pinyin": "bāng mā ma zuò jiā wù", "meaning": "Help mom with housework."},
        {"content": "互相帮忙。", "pinyin": "hù xiāng bāng máng", "meaning": "Help each other."}
    ],
    "洗": [
        {"content": "洗手吃饭。", "pinyin": "xǐ shǒu chī fàn", "meaning": "Wash hands before eating."},
        {"content": "洗衣服。", "pinyin": "xǐ yī fu", "meaning": "Wash clothes."},
        {"content": "洗澡很舒服。", "pinyin": "xǐ zǎo hěn shū fu", "meaning": "Taking a bath is comfortable."}
    ],
    "找": [
        {"content": "找朋友玩。", "pinyin": "zhǎo péng yǒu wán", "meaning": "Look for friends to play."},
        {"content": "找不到书。", "pinyin": "zhǎo bù dào shū", "meaning": "Can't find the book."},
        {"content": "找到了。", "pinyin": "zhǎo dào le", "meaning": "Found it."}
    ],
    "买": [
        {"content": "买玩具。", "pinyin": "mǎi wán jù", "meaning": "Buy toys."},
        {"content": "去商店买东西。", "pinyin": "qù shāng diàn mǎi dōng xi", "meaning": "Go to the store to buy things."},
        {"content": "买书学习。", "pinyin": "mǎi shū xué xí", "meaning": "Buy books to study."}
    ],
    "红": [
        {"content": "红色的花。", "pinyin": "hóng sè de huā", "meaning": "Red flowers."},
        {"content": "红苹果很甜。", "pinyin": "hóng píng guǒ hěn tián", "meaning": "Red apples are very sweet."},
        {"content": "红绿灯。", "pinyin": "hóng lǜ dēng", "meaning": "Traffic lights."}
    ],
    "绿": [
        {"content": "绿色的叶子。", "pinyin": "lǜ sè de yè zi", "meaning": "Green leaves."},
        {"content": "绿草地。", "pinyin": "lǜ cǎo dì", "meaning": "Green grassland."},
        {"content": "绿茶很香。", "pinyin": "lǜ chá hěn xiāng", "meaning": "Green tea is very fragrant."}
    ],
    "蓝": [
        {"content": "蓝色的天空。", "pinyin": "lán sè de tiān kōng", "meaning": "Blue sky."},
        {"content": "蓝色的大海。", "pinyin": "lán sè de dà hǎi", "meaning": "Blue ocean."},
        {"content": "蓝鲸很大。", "pinyin": "lán jīng hěn dà", "meaning": "Blue whales are very big."}
    ],
    "黄": [
        {"content": "黄色的太阳。", "pinyin": "huáng sè de tài yáng", "meaning": "Yellow sun."},
        {"content": "黄金很贵。", "pinyin": "huáng jīn hěn guì", "meaning": "Gold is very expensive."},
        {"content": "黄瓜很脆。", "pinyin": "huáng guā hěn cuì", "meaning": "Cucumbers are very crisp."}
    ],
    "城": [
        {"content": "美丽的城市。", "pinyin": "měi lì de chéng shì", "meaning": "Beautiful city."},
        {"content": "城墙很高。", "pinyin": "chéng qiáng hěn gāo", "meaning": "The city wall is very high."},
        {"content": "进城买东西。", "pinyin": "jìn chéng mǎi dōng xi", "meaning": "Go to the city to buy things."}
    ],
    "国": [
        {"content": "我爱我的国家。", "pinyin": "wǒ ài wǒ de guó jiā", "meaning": "I love my country."},
        {"content": "中国很大。", "pinyin": "zhōng guó hěn dà", "meaning": "China is very big."},
        {"content": "外国朋友。", "pinyin": "wài guó péng yǒu", "meaning": "Foreign friends."}
    ],
    "唱": [
        {"content": "唱歌很快乐。", "pinyin": "chàng gē hěn kuài lè", "meaning": "Singing is very happy."},
        {"content": "小鸟在唱歌。", "pinyin": "xiǎo niǎo zài chàng gē", "meaning": "Little birds are singing."},
        {"content": "一起唱儿歌。", "pinyin": "yī qǐ chàng ér gē", "meaning": "Sing children's songs together."}
    ],
    "跳": [
        {"content": "跳舞很有趣。", "pinyin": "tiào wǔ hěn yǒu qù", "meaning": "Dancing is very interesting."},
        {"content": "青蛙跳得高。", "pinyin": "qīng wā tiào de gāo", "meaning": "Frogs jump high."},
        {"content": "跳绳运动。", "pinyin": "tiào shéng yùn dòng", "meaning": "Jump rope exercise."}
    ],
    "跑": [
        {"content": "跑步锻炼。", "pinyin": "pǎo bù duàn liàn", "meaning": "Running exercise."},
        {"content": "小狗跑得快。", "pinyin": "xiǎo gǒu pǎo de kuài", "meaning": "The puppy runs fast."},
        {"content": "跑步比赛。", "pinyin": "pǎo bù bǐ sài", "meaning": "Running competition."}
    ],
    "游": [
        {"content": "游泳很好玩。", "pinyin": "yóu yǒng hěn hǎo wán", "meaning": "Swimming is very fun."},
        {"content": "鱼儿在游泳。", "pinyin": "yú ér zài yóu yǒng", "meaning": "Fish are swimming."},
        {"content": "去公园游玩。", "pinyin": "qù gōng yuán yóu wán", "meaning": "Go to the park to play."}
    ],
    "车": [
        {"content": "坐车上学。", "pinyin": "zuò chē shàng xué", "meaning": "Take a car to school."},
        {"content": "红色的小车。", "pinyin": "hóng sè de xiǎo chē", "meaning": "Red little car."},
        {"content": "火车很长。", "pinyin": "huǒ chē hěn cháng", "meaning": "The train is very long."}
    ],
    "船": [
        {"content": "坐船过河。", "pinyin": "zuò chuán guò hé", "meaning": "Take a boat across the river."},
        {"content": "小船在水上。", "pinyin": "xiǎo chuán zài shuǐ shàng", "meaning": "The small boat is on the water."},
        {"content": "大船载货物。", "pinyin": "dà chuán zài huò wù", "meaning": "Big ships carry goods."}
    ],
    "飞": [
        {"content": "飞机在天空。", "pinyin": "fēi jī zài tiān kōng", "meaning": "The airplane is in the sky."},
        {"content": "小鸟会飞。", "pinyin": "xiǎo niǎo huì fēi", "meaning": "Little birds can fly."},
        {"content": "时间飞快。", "pinyin": "shí jiān fēi kuài", "meaning": "Time flies."}
    ],
    "山": [
        {"content": "高高的山。", "pinyin": "gāo gāo de shān", "meaning": "High mountains."},
        {"content": "爬山锻炼。", "pinyin": "pá shān duàn liàn", "meaning": "Mountain climbing exercise."},
        {"content": "山上有树。", "pinyin": "shān shàng yǒu shù", "meaning": "There are trees on the mountain."}
    ],
    "河": [
        {"content": "清澈的河水。", "pinyin": "qīng chè de hé shuǐ", "meaning": "Clear river water."},
        {"content": "小河流淌。", "pinyin": "xiǎo hé liú tǎng", "meaning": "The small river flows."},
        {"content": "过河要小心。", "pinyin": "guò hé yào xiǎo xīn", "meaning": "Be careful when crossing the river."}
    ],
    "海": [
        {"content": "蓝蓝的大海。", "pinyin": "lán lán de dà hǎi", "meaning": "Blue ocean."},
        {"content": "海边玩沙。", "pinyin": "hǎi biān wán shā", "meaning": "Play with sand at the beach."},
        {"content": "海浪很大。", "pinyin": "hǎi làng hěn dà", "meaning": "The waves are very big."}
    ],
    "日": [
        {"content": "太阳叫日。", "pinyin": "tài yáng jiào rì", "meaning": "The sun is called 'ri'."},
        {"content": "日出很美。", "pinyin": "rì chū hěn měi", "meaning": "Sunrise is very beautiful."},
        {"content": "今日天气好。", "pinyin": "jīn rì tiān qì hǎo", "meaning": "Today's weather is good."}
    ],
    "月": [
        {"content": "圆圆的月亮。", "pinyin": "yuán yuán de yuè liang", "meaning": "Round moon."},
        {"content": "月光很亮。", "pinyin": "yuè guāng hěn liàng", "meaning": "Moonlight is very bright."},
        {"content": "一月很冷。", "pinyin": "yī yuè hěn lěng", "meaning": "January is very cold."}
    ],
    "星": [
        {"content": "满天的星星。", "pinyin": "mǎn tiān de xīng xing", "meaning": "Stars all over the sky."},
        {"content": "星星眨眼睛。", "pinyin": "xīng xing zhǎ yǎn jīng", "meaning": "Stars blink."},
        {"content": "明星唱歌。", "pinyin": "míng xīng chàng gē", "meaning": "Stars sing."}
    ],
    "电": [
        {"content": "电灯很亮。", "pinyin": "diàn dēng hěn liàng", "meaning": "Electric lights are very bright."},
        {"content": "打雷闪电。", "pinyin": "dǎ léi shǎn diàn", "meaning": "Thunder and lightning."},
        {"content": "电脑很有用。", "pinyin": "diàn nǎo hěn yǒu yòng", "meaning": "Computers are very useful."}
    ],
    "金": [
        {"content": "金子很贵。", "pinyin": "jīn zi hěn guì", "meaning": "Gold is very expensive."},
        {"content": "金色的阳光。", "pinyin": "jīn sè de yáng guāng", "meaning": "Golden sunlight."},
        {"content": "金鱼很可爱。", "pinyin": "jīn yú hěn kě ài", "meaning": "Goldfish are very cute."}
    ],
    "木": [
        {"content": "木头做桌子。", "pinyin": "mù tou zuò zhuō zi", "meaning": "Wood makes tables."},
        {"content": "木马玩具。", "pinyin": "mù mǎ wán jù", "meaning": "Wooden horse toy."},
        {"content": "树木很高。", "pinyin": "shù mù hěn gāo", "meaning": "Trees are very tall."}
    ],
    "火": [
        {"content": "火很热。", "pinyin": "huǒ hěn rè", "meaning": "Fire is very hot."},
        {"content": "火车跑得快。", "pinyin": "huǒ chē pǎo de kuài", "meaning": "Trains run fast."},
        {"content": "生火做饭。", "pinyin": "shēng huǒ zuò fàn", "meaning": "Make fire to cook."}
    ],
    "土": [
        {"content": "黑色的土地。", "pinyin": "hēi sè de tǔ dì", "meaning": "Black soil."},
        {"content": "种花需要土。", "pinyin": "zhòng huā xū yào tǔ", "meaning": "Planting flowers needs soil."},
        {"content": "土豆很好吃。", "pinyin": "tǔ dòu hěn hǎo chī", "meaning": "Potatoes are very delicious."}
    ],
    "桌": [
        {"content": "木头桌子。", "pinyin": "mù tou zhuō zi", "meaning": "Wooden table."},
        {"content": "在桌子上写字。", "pinyin": "zài zhuō zi shàng xiě zì", "meaning": "Write on the table."},
        {"content": "擦桌子。", "pinyin": "cā zhuō zi", "meaning": "Wipe the table."}
    ],
    "椅": [
        {"content": "坐在椅子上。", "pinyin": "zuò zài yǐ zi shàng", "meaning": "Sit on the chair."},
        {"content": "红色的椅子。", "pinyin": "hóng sè de yǐ zi", "meaning": "Red chair."},
        {"content": "椅子很舒服。", "pinyin": "yǐ zi hěn shū fu", "meaning": "The chair is very comfortable."}
    ]
}

def add_example_sentences_7():
    """为第七批一级汉字添加例句"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        added_count = 0
        
        for character, sentences in EXAMPLE_SENTENCES_7.items():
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
    print("开始添加第七批一级汉字例句...")
    success = add_example_sentences_7()
    if success:
        print("第七批例句添加完成！")
    else:
        print("第七批例句添加失败！")
