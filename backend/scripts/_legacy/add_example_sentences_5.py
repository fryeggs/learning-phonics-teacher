#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
为第五批一级汉字添加例句
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第五批汉字的例句数据
EXAMPLE_SENTENCES_5 = {
    "开": [
        {"content": "开门。", "pinyin": "kāi mén", "meaning": "Open the door."},
        {"content": "开始上课。", "pinyin": "kāi shǐ shàng kè", "meaning": "Start class."},
        {"content": "开心地玩。", "pinyin": "kāi xīn de wán", "meaning": "Play happily."}
    ],
    "关": [
        {"content": "关门。", "pinyin": "guān mén", "meaning": "Close the door."},
        {"content": "关灯睡觉。", "pinyin": "guān dēng shuì jiào", "meaning": "Turn off the lights and sleep."},
        {"content": "关心朋友。", "pinyin": "guān xīn péng yǒu", "meaning": "Care about friends."}
    ],
    "完": [
        {"content": "作业完成了。", "pinyin": "zuò yè wán chéng le", "meaning": "Homework is finished."},
        {"content": "吃完饭。", "pinyin": "chī wán fàn", "meaning": "Finished eating."},
        {"content": "完美的画。", "pinyin": "wán měi de huà", "meaning": "Perfect painting."}
    ],
    "强": [
        {"content": "身体很强壮。", "pinyin": "shēn tǐ hěn qiáng zhuàng", "meaning": "Very strong body."},
        {"content": "强风吹来。", "pinyin": "qiáng fēng chuī lái", "meaning": "Strong wind blows."},
        {"content": "学习要强。", "pinyin": "xué xí yào qiáng", "meaning": "Study hard."}
    ],
    "弱": [
        {"content": "身体很弱。", "pinyin": "shēn tǐ hěn ruò", "meaning": "Weak body."},
        {"content": "弱小的动物。", "pinyin": "ruò xiǎo de dòng wù", "meaning": "Small weak animal."},
        {"content": "声音很弱。", "pinyin": "shēng yīn hěn ruò", "meaning": "Very weak voice."}
    ],
    "甜": [
        {"content": "糖很甜。", "pinyin": "táng hěn tián", "meaning": "Sugar is very sweet."},
        {"content": "甜美的笑容。", "pinyin": "tián měi de xiào róng", "meaning": "Sweet smile."},
        {"content": "甜甜的蜂蜜。", "pinyin": "tián tián de fēng mì", "meaning": "Sweet honey."}
    ],
    "酸": [
        {"content": "柠檬很酸。", "pinyin": "níng méng hěn suān", "meaning": "Lemon is very sour."},
        {"content": "酸甜的水果。", "pinyin": "suān tián de shuǐ guǒ", "meaning": "Sweet and sour fruit."},
        {"content": "酸奶很好喝。", "pinyin": "suān nǎi hěn hǎo hē", "meaning": "Yogurt tastes good."}
    ],
    "软": [
        {"content": "枕头很软。", "pinyin": "zhěn tou hěn ruǎn", "meaning": "The pillow is very soft."},
        {"content": "软软的面包。", "pinyin": "ruǎn ruǎn de miàn bāo", "meaning": "Soft bread."},
        {"content": "软件程序。", "pinyin": "ruǎn jiàn chéng xù", "meaning": "Software program."}
    ],
    "硬": [
        {"content": "石头很硬。", "pinyin": "shí tou hěn yìng", "meaning": "The stone is very hard."},
        {"content": "硬币掉了。", "pinyin": "yìng bì diào le", "meaning": "The coin dropped."},
        {"content": "硬件设备。", "pinyin": "yìng jiàn shè bèi", "meaning": "Hardware equipment."}
    ],
    "明": [
        {"content": "明天见。", "pinyin": "míng tiān jiàn", "meaning": "See you tomorrow."},
        {"content": "明亮的灯。", "pinyin": "míng liàng de dēng", "meaning": "Bright light."},
        {"content": "明白了。", "pinyin": "míng bái le", "meaning": "Understood."}
    ],
    "暗": [
        {"content": "房间很暗。", "pinyin": "fáng jiān hěn àn", "meaning": "The room is very dark."},
        {"content": "暗暗地想。", "pinyin": "àn àn de xiǎng", "meaning": "Think secretly."},
        {"content": "暗号密码。", "pinyin": "àn hào mì mǎ", "meaning": "Secret code."}
    ],
    "宽": [
        {"content": "马路很宽。", "pinyin": "mǎ lù hěn kuān", "meaning": "The road is very wide."},
        {"content": "宽大的衣服。", "pinyin": "kuān dà de yī fu", "meaning": "Loose clothes."},
        {"content": "心胸宽广。", "pinyin": "xīn xiōng kuān guǎng", "meaning": "Broad-minded."}
    ],
    "窄": [
        {"content": "小路很窄。", "pinyin": "xiǎo lù hěn zhǎi", "meaning": "The path is very narrow."},
        {"content": "窄窄的门。", "pinyin": "zhǎi zhǎi de mén", "meaning": "Narrow door."},
        {"content": "眼界太窄。", "pinyin": "yǎn jiè tài zhǎi", "meaning": "Too narrow-minded."}
    ],
    "东": [
        {"content": "太阳从东边升起。", "pinyin": "tài yáng cóng dōng biān shēng qǐ", "meaning": "The sun rises from the east."},
        {"content": "东西南北。", "pinyin": "dōng xī nán běi", "meaning": "East, west, south, north."},
        {"content": "东方文化。", "pinyin": "dōng fāng wén huà", "meaning": "Eastern culture."}
    ],
    "西": [
        {"content": "太阳从西边落下。", "pinyin": "tài yáng cóng xī biān luò xià", "meaning": "The sun sets in the west."},
        {"content": "西瓜很甜。", "pinyin": "xī guā hěn tián", "meaning": "Watermelon is very sweet."},
        {"content": "西方国家。", "pinyin": "xī fāng guó jiā", "meaning": "Western countries."}
    ],
    "南": [
        {"content": "南方很温暖。", "pinyin": "nán fāng hěn wēn nuǎn", "meaning": "The south is very warm."},
        {"content": "南北方向。", "pinyin": "nán běi fāng xiàng", "meaning": "North-south direction."},
        {"content": "南风轻吹。", "pinyin": "nán fēng qīng chuī", "meaning": "South wind blows gently."}
    ],
    "北": [
        {"content": "北方很寒冷。", "pinyin": "běi fāng hěn hán lěng", "meaning": "The north is very cold."},
        {"content": "北极熊。", "pinyin": "běi jí xióng", "meaning": "Polar bear."},
        {"content": "北风呼呼。", "pinyin": "běi fēng hū hū", "meaning": "North wind howls."}
    ],
    "春": [
        {"content": "春天来了。", "pinyin": "chūn tiān lái le", "meaning": "Spring has come."},
        {"content": "春暖花开。", "pinyin": "chūn nuǎn huā kāi", "meaning": "Spring warmth brings flowers."},
        {"content": "春雨绵绵。", "pinyin": "chūn yǔ mián mián", "meaning": "Spring rain continues."}
    ],
    "夏": [
        {"content": "夏天很热。", "pinyin": "xià tiān hěn rè", "meaning": "Summer is very hot."},
        {"content": "夏日炎炎。", "pinyin": "xià rì yán yán", "meaning": "Hot summer day."},
        {"content": "夏令营。", "pinyin": "xià lìng yíng", "meaning": "Summer camp."}
    ],
    "秋": [
        {"content": "秋天到了。", "pinyin": "qiū tiān dào le", "meaning": "Autumn has arrived."},
        {"content": "秋高气爽。", "pinyin": "qiū gāo qì shuǎng", "meaning": "Clear autumn weather."},
        {"content": "秋收季节。", "pinyin": "qiū shōu jì jié", "meaning": "Harvest season."}
    ],
    "冬": [
        {"content": "冬天很冷。", "pinyin": "dōng tiān hěn lěng", "meaning": "Winter is very cold."},
        {"content": "冬雪纷飞。", "pinyin": "dōng xuě fēn fēi", "meaning": "Winter snow falls."},
        {"content": "冬眠动物。", "pinyin": "dōng mián dòng wù", "meaning": "Hibernating animals."}
    ],
    "晴": [
        {"content": "今天晴天。", "pinyin": "jīn tiān qíng tiān", "meaning": "It's sunny today."},
        {"content": "晴空万里。", "pinyin": "qíng kōng wàn lǐ", "meaning": "Clear sky for miles."},
        {"content": "心情晴朗。", "pinyin": "xīn qíng qíng lǎng", "meaning": "Cheerful mood."}
    ],
    "雨": [
        {"content": "下雨了。", "pinyin": "xià yǔ le", "meaning": "It's raining."},
        {"content": "雨滴答答。", "pinyin": "yǔ dī dā dā", "meaning": "Raindrops patter."},
        {"content": "雨后彩虹。", "pinyin": "yǔ hòu cǎi hóng", "meaning": "Rainbow after rain."}
    ],
    "雪": [
        {"content": "下雪了。", "pinyin": "xià xuě le", "meaning": "It's snowing."},
        {"content": "雪花飞舞。", "pinyin": "xuě huā fēi wǔ", "meaning": "Snowflakes dance."},
        {"content": "雪人很可爱。", "pinyin": "xuě rén hěn kě ài", "meaning": "The snowman is very cute."}
    ],
    "风": [
        {"content": "风很大。", "pinyin": "fēng hěn dà", "meaning": "The wind is very strong."},
        {"content": "春风拂面。", "pinyin": "chūn fēng fú miàn", "meaning": "Spring breeze caresses the face."},
        {"content": "风景如画。", "pinyin": "fēng jǐng rú huà", "meaning": "Scenery like a painting."}
    ],
    "花": [
        {"content": "花很美。", "pinyin": "huā hěn měi", "meaning": "The flowers are very beautiful."},
        {"content": "花开了。", "pinyin": "huā kāi le", "meaning": "The flowers bloomed."},
        {"content": "花香阵阵。", "pinyin": "huā xiāng zhèn zhèn", "meaning": "Waves of flower fragrance."}
    ],
    "草": [
        {"content": "草地绿绿的。", "pinyin": "cǎo dì lǜ lǜ de", "meaning": "The grass is green."},
        {"content": "小草发芽。", "pinyin": "xiǎo cǎo fā yá", "meaning": "Little grass sprouts."},
        {"content": "草原广阔。", "pinyin": "cǎo yuán guǎng kuò", "meaning": "The grassland is vast."}
    ],
    "树": [
        {"content": "大树很高。", "pinyin": "dà shù hěn gāo", "meaning": "The big tree is very tall."},
        {"content": "树叶绿了。", "pinyin": "shù yè lǜ le", "meaning": "The leaves turned green."},
        {"content": "种树造林。", "pinyin": "zhòng shù zào lín", "meaning": "Plant trees to create forests."}
    ],
    "鸟": [
        {"content": "小鸟唱歌。", "pinyin": "xiǎo niǎo chàng gē", "meaning": "Little bird sings."},
        {"content": "鸟儿飞翔。", "pinyin": "niǎo ér fēi xiáng", "meaning": "Birds fly."},
        {"content": "鸟语花香。", "pinyin": "niǎo yǔ huā xiāng", "meaning": "Birds singing and flowers fragrant."}
    ],
    "鱼": [
        {"content": "鱼在水里游。", "pinyin": "yú zài shuǐ lǐ yóu", "meaning": "Fish swim in the water."},
        {"content": "小鱼很可爱。", "pinyin": "xiǎo yú hěn kě ài", "meaning": "Little fish are very cute."},
        {"content": "钓鱼很有趣。", "pinyin": "diào yú hěn yǒu qù", "meaning": "Fishing is very interesting."}
    ],
    "猫": [
        {"content": "小猫很可爱。", "pinyin": "xiǎo māo hěn kě ài", "meaning": "The kitten is very cute."},
        {"content": "猫咪喵喵叫。", "pinyin": "māo mī miāo miāo jiào", "meaning": "The cat meows."},
        {"content": "猫抓老鼠。", "pinyin": "māo zhuā lǎo shǔ", "meaning": "Cat catches mouse."}
    ],
    "狗": [
        {"content": "小狗汪汪叫。", "pinyin": "xiǎo gǒu wāng wāng jiào", "meaning": "The puppy barks."},
        {"content": "狗是好朋友。", "pinyin": "gǒu shì hǎo péng yǒu", "meaning": "Dogs are good friends."},
        {"content": "看门狗。", "pinyin": "kān mén gǒu", "meaning": "Guard dog."}
    ],
    "头": [
        {"content": "点点头。", "pinyin": "diǎn diǎn tóu", "meaning": "Nod the head."},
        {"content": "头发很长。", "pinyin": "tóu fa hěn cháng", "meaning": "Hair is very long."},
        {"content": "头脑聪明。", "pinyin": "tóu nǎo cōng míng", "meaning": "Smart brain."}
    ],
    "眼": [
        {"content": "眼睛很大。", "pinyin": "yǎn jīng hěn dà", "meaning": "Eyes are very big."},
        {"content": "眼泪流下来。", "pinyin": "yǎn lèi liú xià lái", "meaning": "Tears flow down."},
        {"content": "眼光很好。", "pinyin": "yǎn guāng hěn hǎo", "meaning": "Good eyesight."}
    ],
    "手": [
        {"content": "举手发言。", "pinyin": "jǔ shǒu fā yán", "meaning": "Raise hand to speak."},
        {"content": "洗手吃饭。", "pinyin": "xǐ shǒu chī fàn", "meaning": "Wash hands before eating."},
        {"content": "手拉手。", "pinyin": "shǒu lā shǒu", "meaning": "Hand in hand."}
    ],
    "脚": [
        {"content": "用脚走路。", "pinyin": "yòng jiǎo zǒu lù", "meaning": "Walk with feet."},
        {"content": "脚步轻快。", "pinyin": "jiǎo bù qīng kuài", "meaning": "Light footsteps."},
        {"content": "光着脚。", "pinyin": "guāng zhe jiǎo", "meaning": "Barefoot."}
    ]
}

def add_example_sentences_5():
    """为第五批一级汉字添加例句"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        added_count = 0
        
        for character, sentences in EXAMPLE_SENTENCES_5.items():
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
    print("开始添加第五批一级汉字例句...")
    success = add_example_sentences_5()
    if success:
        print("第五批例句添加完成！")
    else:
        print("第五批例句添加失败！")
