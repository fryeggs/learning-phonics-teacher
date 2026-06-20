#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
为一级汉字添加例句
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 一级汉字的例句数据
EXAMPLE_SENTENCES = {
    "一": [
        {"content": "我有一个苹果。", "pinyin": "wǒ yǒu yī gè píng guǒ", "meaning": "I have one apple."},
        {"content": "一加一等于二。", "pinyin": "yī jiā yī děng yú èr", "meaning": "One plus one equals two."},
        {"content": "这是一本书。", "pinyin": "zhè shì yī běn shū", "meaning": "This is a book."}
    ],
    "二": [
        {"content": "我有二个橘子。", "pinyin": "wǒ yǒu èr gè jú zi", "meaning": "I have two oranges."},
        {"content": "二月很冷。", "pinyin": "èr yuè hěn lěng", "meaning": "February is very cold."},
        {"content": "第二名很棒。", "pinyin": "dì èr míng hěn bàng", "meaning": "Second place is great."}
    ],
    "三": [
        {"content": "三个小朋友在玩。", "pinyin": "sān gè xiǎo péng yǒu zài wán", "meaning": "Three children are playing."},
        {"content": "三点钟了。", "pinyin": "sān diǎn zhōng le", "meaning": "It's three o'clock."},
        {"content": "我三岁了。", "pinyin": "wǒ sān suì le", "meaning": "I am three years old."}
    ],
    "四": [
        {"content": "四季很美。", "pinyin": "sì jì hěn měi", "meaning": "The four seasons are beautiful."},
        {"content": "我四岁了。", "pinyin": "wǒ sì suì le", "meaning": "I am four years old."},
        {"content": "四个苹果。", "pinyin": "sì gè píng guǒ", "meaning": "Four apples."}
    ],
    "五": [
        {"content": "五颜六色。", "pinyin": "wǔ yán liù sè", "meaning": "Colorful."},
        {"content": "我五岁了。", "pinyin": "wǒ wǔ suì le", "meaning": "I am five years old."},
        {"content": "五个手指。", "pinyin": "wǔ gè shǒu zhǐ", "meaning": "Five fingers."}
    ],
    "人": [
        {"content": "他是好人。", "pinyin": "tā shì hǎo rén", "meaning": "He is a good person."},
        {"content": "人很多。", "pinyin": "rén hěn duō", "meaning": "There are many people."},
        {"content": "中国人。", "pinyin": "zhōng guó rén", "meaning": "Chinese person."}
    ],
    "大": [
        {"content": "大象很大。", "pinyin": "dà xiàng hěn dà", "meaning": "The elephant is very big."},
        {"content": "我长大了。", "pinyin": "wǒ zhǎng dà le", "meaning": "I have grown up."},
        {"content": "大家好。", "pinyin": "dà jiā hǎo", "meaning": "Hello everyone."}
    ],
    "小": [
        {"content": "小猫很可爱。", "pinyin": "xiǎo māo hěn kě ài", "meaning": "The kitten is very cute."},
        {"content": "我是小朋友。", "pinyin": "wǒ shì xiǎo péng yǒu", "meaning": "I am a child."},
        {"content": "小心一点。", "pinyin": "xiǎo xīn yī diǎn", "meaning": "Be careful."}
    ],
    "上": [
        {"content": "上学去。", "pinyin": "shàng xué qù", "meaning": "Go to school."},
        {"content": "在桌子上。", "pinyin": "zài zhuō zi shàng", "meaning": "On the table."},
        {"content": "上课了。", "pinyin": "shàng kè le", "meaning": "Class has started."}
    ],
    "下": [
        {"content": "下雨了。", "pinyin": "xià yǔ le", "meaning": "It's raining."},
        {"content": "在树下。", "pinyin": "zài shù xià", "meaning": "Under the tree."},
        {"content": "下课了。", "pinyin": "xià kè le", "meaning": "Class is over."}
    ],
    "中": [
        {"content": "中国很大。", "pinyin": "zhōng guó hěn dà", "meaning": "China is very big."},
        {"content": "在中间。", "pinyin": "zài zhōng jiān", "meaning": "In the middle."},
        {"content": "中午吃饭。", "pinyin": "zhōng wǔ chī fàn", "meaning": "Have lunch at noon."}
    ],
    "天": [
        {"content": "今天很热。", "pinyin": "jīn tiān hěn rè", "meaning": "Today is very hot."},
        {"content": "天空很蓝。", "pinyin": "tiān kōng hěn lán", "meaning": "The sky is very blue."},
        {"content": "每天学习。", "pinyin": "měi tiān xué xí", "meaning": "Study every day."}
    ],
    "地": [
        {"content": "在地上。", "pinyin": "zài dì shàng", "meaning": "On the ground."},
        {"content": "地球很美。", "pinyin": "dì qiú hěn měi", "meaning": "The Earth is beautiful."},
        {"content": "扫地。", "pinyin": "sǎo dì", "meaning": "Sweep the floor."}
    ],
    "水": [
        {"content": "喝水。", "pinyin": "hē shuǐ", "meaning": "Drink water."},
        {"content": "水很清。", "pinyin": "shuǐ hěn qīng", "meaning": "The water is very clear."},
        {"content": "游泳在水里。", "pinyin": "yóu yǒng zài shuǐ lǐ", "meaning": "Swimming in the water."}
    ],
    "来": [
        {"content": "快来这里。", "pinyin": "kuài lái zhè lǐ", "meaning": "Come here quickly."},
        {"content": "他来了。", "pinyin": "tā lái le", "meaning": "He came."},
        {"content": "来学校。", "pinyin": "lái xué xiào", "meaning": "Come to school."}
    ],
    "去": [
        {"content": "去公园。", "pinyin": "qù gōng yuán", "meaning": "Go to the park."},
        {"content": "我要去。", "pinyin": "wǒ yào qù", "meaning": "I want to go."},
        {"content": "去买菜。", "pinyin": "qù mǎi cài", "meaning": "Go buy vegetables."}
    ],
    "看": [
        {"content": "看电视。", "pinyin": "kàn diàn shì", "meaning": "Watch TV."},
        {"content": "看书。", "pinyin": "kàn shū", "meaning": "Read a book."},
        {"content": "看见了。", "pinyin": "kàn jiàn le", "meaning": "I saw it."}
    ],
    "听": [
        {"content": "听音乐。", "pinyin": "tīng yīn yuè", "meaning": "Listen to music."},
        {"content": "听老师说。", "pinyin": "tīng lǎo shī shuō", "meaning": "Listen to the teacher."},
        {"content": "听见了。", "pinyin": "tīng jiàn le", "meaning": "I heard it."}
    ],
    "说": [
        {"content": "说话。", "pinyin": "shuō huà", "meaning": "Speak."},
        {"content": "说中文。", "pinyin": "shuō zhōng wén", "meaning": "Speak Chinese."},
        {"content": "他说得对。", "pinyin": "tā shuō de duì", "meaning": "He is right."}
    ],
    "走": [
        {"content": "走路。", "pinyin": "zǒu lù", "meaning": "Walk."},
        {"content": "走回家。", "pinyin": "zǒu huí jiā", "meaning": "Walk home."},
        {"content": "慢慢走。", "pinyin": "màn màn zǒu", "meaning": "Walk slowly."}
    ],
    "吃": [
        {"content": "吃饭。", "pinyin": "chī fàn", "meaning": "Eat."},
        {"content": "吃苹果。", "pinyin": "chī píng guǒ", "meaning": "Eat an apple."},
        {"content": "好吃。", "pinyin": "hǎo chī", "meaning": "Delicious."}
    ],
    "喝": [
        {"content": "喝水。", "pinyin": "hē shuǐ", "meaning": "Drink water."},
        {"content": "喝牛奶。", "pinyin": "hē niú nǎi", "meaning": "Drink milk."},
        {"content": "喝茶。", "pinyin": "hē chá", "meaning": "Drink tea."}
    ],
    "爸": [
        {"content": "我的爸爸。", "pinyin": "wǒ de bà ba", "meaning": "My father."},
        {"content": "爸爸回来了。", "pinyin": "bà ba huí lái le", "meaning": "Dad came back."},
        {"content": "爸爸很高。", "pinyin": "bà ba hěn gāo", "meaning": "Dad is very tall."}
    ],
    "妈": [
        {"content": "我的妈妈。", "pinyin": "wǒ de mā ma", "meaning": "My mother."},
        {"content": "妈妈做饭。", "pinyin": "mā ma zuò fàn", "meaning": "Mom cooks."},
        {"content": "妈妈很美。", "pinyin": "mā ma hěn měi", "meaning": "Mom is very beautiful."}
    ],
    "好": [
        {"content": "很好。", "pinyin": "hěn hǎo", "meaning": "Very good."},
        {"content": "好朋友。", "pinyin": "hǎo péng yǒu", "meaning": "Good friend."},
        {"content": "好吃。", "pinyin": "hǎo chī", "meaning": "Delicious."}
    ],
    "不": [
        {"content": "不对。", "pinyin": "bù duì", "meaning": "Not right."},
        {"content": "不要。", "pinyin": "bù yào", "meaning": "Don't want."},
        {"content": "不知道。", "pinyin": "bù zhī dào", "meaning": "Don't know."}
    ],

    # 新增汉字例句
    "工": [
        {"content": "爸爸去工作。", "pinyin": "bà ba qù gōng zuò", "meaning": "Dad goes to work."},
        {"content": "工人很辛苦。", "pinyin": "gōng rén hěn xīn kǔ", "meaning": "Workers are very hardworking."},
        {"content": "这是工厂。", "pinyin": "zhè shì gōng chǎng", "meaning": "This is a factory."}
    ],
    "力": [
        {"content": "我有力气。", "pinyin": "wǒ yǒu lì qi", "meaning": "I have strength."},
        {"content": "用力推。", "pinyin": "yòng lì tuī", "meaning": "Push hard."},
        {"content": "力量很大。", "pinyin": "lì liàng hěn dà", "meaning": "The strength is great."}
    ],
    "万": [
        {"content": "一万个人。", "pinyin": "yī wàn gè rén", "meaning": "Ten thousand people."},
        {"content": "万岁。", "pinyin": "wàn suì", "meaning": "Long live."},
        {"content": "万分感谢。", "pinyin": "wàn fēn gǎn xiè", "meaning": "Thank you very much."}
    ],
    "千": [
        {"content": "一千块钱。", "pinyin": "yī qiān kuài qián", "meaning": "One thousand yuan."},
        {"content": "千里之行。", "pinyin": "qiān lǐ zhī xíng", "meaning": "A journey of a thousand miles."},
        {"content": "千万小心。", "pinyin": "qiān wàn xiǎo xīn", "meaning": "Be very careful."}
    ],
    "开": [
        {"content": "开门。", "pinyin": "kāi mén", "meaning": "Open the door."},
        {"content": "开车。", "pinyin": "kāi chē", "meaning": "Drive a car."},
        {"content": "开始学习。", "pinyin": "kāi shǐ xué xí", "meaning": "Start studying."}
    ],
    "关": [
        {"content": "关门。", "pinyin": "guān mén", "meaning": "Close the door."},
        {"content": "关灯。", "pinyin": "guān dēng", "meaning": "Turn off the light."},
        {"content": "关心你。", "pinyin": "guān xīn nǐ", "meaning": "Care about you."}
    ],
    "坐": [
        {"content": "坐下。", "pinyin": "zuò xià", "meaning": "Sit down."},
        {"content": "坐车。", "pinyin": "zuò chē", "meaning": "Take a car."},
        {"content": "坐在椅子上。", "pinyin": "zuò zài yǐ zi shàng", "meaning": "Sit on the chair."}
    ],
    "站": [
        {"content": "站起来。", "pinyin": "zhàn qǐ lái", "meaning": "Stand up."},
        {"content": "车站。", "pinyin": "chē zhàn", "meaning": "Bus station."},
        {"content": "站在这里。", "pinyin": "zhàn zài zhè lǐ", "meaning": "Stand here."}
    ],
    "飞": [
        {"content": "鸟儿飞。", "pinyin": "niǎo ér fēi", "meaning": "Birds fly."},
        {"content": "飞机。", "pinyin": "fēi jī", "meaning": "Airplane."},
        {"content": "时间飞快。", "pinyin": "shí jiān fēi kuài", "meaning": "Time flies."}
    ],
    "游": [
        {"content": "游泳。", "pinyin": "yóu yǒng", "meaning": "Swimming."},
        {"content": "游戏。", "pinyin": "yóu xì", "meaning": "Game."},
        {"content": "去游玩。", "pinyin": "qù yóu wán", "meaning": "Go play."}
    ],
    "跳": [
        {"content": "跳舞。", "pinyin": "tiào wǔ", "meaning": "Dance."},
        {"content": "跳高。", "pinyin": "tiào gāo", "meaning": "High jump."},
        {"content": "心跳。", "pinyin": "xīn tiào", "meaning": "Heartbeat."}
    ],
    "笑": [
        {"content": "开心笑。", "pinyin": "kāi xīn xiào", "meaning": "Laugh happily."},
        {"content": "微笑。", "pinyin": "wēi xiào", "meaning": "Smile."},
        {"content": "笑话。", "pinyin": "xiào huà", "meaning": "Joke."}
    ],
    "哭": [
        {"content": "伤心哭。", "pinyin": "shāng xīn kū", "meaning": "Cry sadly."},
        {"content": "不要哭。", "pinyin": "bù yào kū", "meaning": "Don't cry."},
        {"content": "哭声。", "pinyin": "kū shēng", "meaning": "Crying sound."}
    ],
    "学": [
        {"content": "学中文。", "pinyin": "xué zhōng wén", "meaning": "Learn Chinese."},
        {"content": "上学。", "pinyin": "shàng xué", "meaning": "Go to school."},
        {"content": "学生。", "pinyin": "xué shēng", "meaning": "Student."}
    ],
    "教": [
        {"content": "教书。", "pinyin": "jiāo shū", "meaning": "Teach."},
        {"content": "老师教我。", "pinyin": "lǎo shī jiāo wǒ", "meaning": "The teacher teaches me."},
        {"content": "教室。", "pinyin": "jiào shì", "meaning": "Classroom."}
    ],
    "买": [
        {"content": "买东西。", "pinyin": "mǎi dōng xi", "meaning": "Buy things."},
        {"content": "买菜。", "pinyin": "mǎi cài", "meaning": "Buy vegetables."},
        {"content": "买书。", "pinyin": "mǎi shū", "meaning": "Buy books."}
    ],
    "卖": [
        {"content": "卖东西。", "pinyin": "mài dōng xi", "meaning": "Sell things."},
        {"content": "卖菜。", "pinyin": "mài cài", "meaning": "Sell vegetables."},
        {"content": "商店卖书。", "pinyin": "shāng diàn mài shū", "meaning": "The store sells books."}
    ],
    "家": [
        {"content": "回家。", "pinyin": "huí jiā", "meaning": "Go home."},
        {"content": "我的家。", "pinyin": "wǒ de jiā", "meaning": "My home."},
        {"content": "家人。", "pinyin": "jiā rén", "meaning": "Family."}
    ],
    "车": [
        {"content": "开车。", "pinyin": "kāi chē", "meaning": "Drive a car."},
        {"content": "坐车。", "pinyin": "zuò chē", "meaning": "Take a car."},
        {"content": "自行车。", "pinyin": "zì xíng chē", "meaning": "Bicycle."}
    ],
    "火": [
        {"content": "生火。", "pinyin": "shēng huǒ", "meaning": "Make a fire."},
        {"content": "火车。", "pinyin": "huǒ chē", "meaning": "Train."},
        {"content": "火热。", "pinyin": "huǒ rè", "meaning": "Hot."}
    ],
    "电": [
        {"content": "用电。", "pinyin": "yòng diàn", "meaning": "Use electricity."},
        {"content": "电话。", "pinyin": "diàn huà", "meaning": "Telephone."},
        {"content": "电视。", "pinyin": "diàn shì", "meaning": "Television."}
    ]
}

def add_example_sentences():
    """为一级汉字添加例句"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        added_count = 0
        
        for character, sentences in EXAMPLE_SENTENCES.items():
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
    print("开始添加一级汉字例句...")
    success = add_example_sentences()
    if success:
        print("例句添加完成！")
    else:
        print("例句添加失败！")
