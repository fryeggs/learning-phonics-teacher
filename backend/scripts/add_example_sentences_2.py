#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
为第二批一级汉字添加例句
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第二批汉字的例句数据
EXAMPLE_SENTENCES_2 = {
    "美": [
        {"content": "花很美。", "pinyin": "huā hěn měi", "meaning": "The flower is beautiful."},
        {"content": "美丽的风景。", "pinyin": "měi lì de fēng jǐng", "meaning": "Beautiful scenery."},
        {"content": "美好的一天。", "pinyin": "měi hǎo de yī tiān", "meaning": "A beautiful day."}
    ],
    "早": [
        {"content": "早上好。", "pinyin": "zǎo shàng hǎo", "meaning": "Good morning."},
        {"content": "起得很早。", "pinyin": "qǐ de hěn zǎo", "meaning": "Get up very early."},
        {"content": "早点睡觉。", "pinyin": "zǎo diǎn shuì jiào", "meaning": "Go to bed early."}
    ],
    "晚": [
        {"content": "晚上好。", "pinyin": "wǎn shàng hǎo", "meaning": "Good evening."},
        {"content": "很晚了。", "pinyin": "hěn wǎn le", "meaning": "It's very late."},
        {"content": "晚饭时间。", "pinyin": "wǎn fàn shí jiān", "meaning": "Dinner time."}
    ],
    "远": [
        {"content": "很远的地方。", "pinyin": "hěn yuǎn de dì fāng", "meaning": "A very far place."},
        {"content": "远山。", "pinyin": "yuǎn shān", "meaning": "Distant mountains."},
        {"content": "走得很远。", "pinyin": "zǒu de hěn yuǎn", "meaning": "Walk very far."}
    ],
    "近": [
        {"content": "很近的地方。", "pinyin": "hěn jìn de dì fāng", "meaning": "A very close place."},
        {"content": "离家很近。", "pinyin": "lí jiā hěn jìn", "meaning": "Very close to home."},
        {"content": "最近怎么样？", "pinyin": "zuì jìn zěn me yàng", "meaning": "How are you recently?"}
    ],
    "百": [
        {"content": "一百个人。", "pinyin": "yī bǎi gè rén", "meaning": "One hundred people."},
        {"content": "百花齐放。", "pinyin": "bǎi huā qí fàng", "meaning": "A hundred flowers bloom."},
        {"content": "百分之百。", "pinyin": "bǎi fēn zhī bǎi", "meaning": "One hundred percent."}
    ],
    "鸡": [
        {"content": "小鸡。", "pinyin": "xiǎo jī", "meaning": "Little chicken."},
        {"content": "公鸡打鸣。", "pinyin": "gōng jī dǎ míng", "meaning": "The rooster crows."},
        {"content": "鸡蛋。", "pinyin": "jī dàn", "meaning": "Chicken egg."}
    ],
    "鸭": [
        {"content": "小鸭子。", "pinyin": "xiǎo yā zi", "meaning": "Little duck."},
        {"content": "鸭子游泳。", "pinyin": "yā zi yóu yǒng", "meaning": "Ducks swimming."},
        {"content": "烤鸭。", "pinyin": "kǎo yā", "meaning": "Roast duck."}
    ],
    "兔": [
        {"content": "小白兔。", "pinyin": "xiǎo bái tù", "meaning": "Little white rabbit."},
        {"content": "兔子跑得快。", "pinyin": "tù zi pǎo de kuài", "meaning": "Rabbits run fast."},
        {"content": "兔子吃萝卜。", "pinyin": "tù zi chī luó bo", "meaning": "Rabbits eat carrots."}
    ],
    "龙": [
        {"content": "中国龙。", "pinyin": "zhōng guó lóng", "meaning": "Chinese dragon."},
        {"content": "龙的传说。", "pinyin": "lóng de chuán shuō", "meaning": "Legend of the dragon."},
        {"content": "龙年。", "pinyin": "lóng nián", "meaning": "Year of the dragon."}
    ],
    "花": [
        {"content": "红花。", "pinyin": "hóng huā", "meaning": "Red flower."},
        {"content": "花开了。", "pinyin": "huā kāi le", "meaning": "The flowers bloomed."},
        {"content": "种花。", "pinyin": "zhòng huā", "meaning": "Plant flowers."}
    ],
    "树": [
        {"content": "大树。", "pinyin": "dà shù", "meaning": "Big tree."},
        {"content": "种树。", "pinyin": "zhòng shù", "meaning": "Plant trees."},
        {"content": "树叶。", "pinyin": "shù yè", "meaning": "Tree leaves."}
    ],
    "草": [
        {"content": "绿草。", "pinyin": "lǜ cǎo", "meaning": "Green grass."},
        {"content": "草地。", "pinyin": "cǎo dì", "meaning": "Grassland."},
        {"content": "小草。", "pinyin": "xiǎo cǎo", "meaning": "Small grass."}
    ],
    "叶": [
        {"content": "树叶。", "pinyin": "shù yè", "meaning": "Tree leaves."},
        {"content": "叶子黄了。", "pinyin": "yè zi huáng le", "meaning": "The leaves turned yellow."},
        {"content": "一片叶子。", "pinyin": "yī piàn yè zi", "meaning": "A leaf."}
    ],
    "果": [
        {"content": "水果。", "pinyin": "shuǐ guǒ", "meaning": "Fruit."},
        {"content": "苹果。", "pinyin": "píng guǒ", "meaning": "Apple."},
        {"content": "结果。", "pinyin": "jié guǒ", "meaning": "Result."}
    ],
    "桃": [
        {"content": "桃子。", "pinyin": "táo zi", "meaning": "Peach."},
        {"content": "桃花。", "pinyin": "táo huā", "meaning": "Peach blossom."},
        {"content": "桃树。", "pinyin": "táo shù", "meaning": "Peach tree."}
    ],
    "李": [
        {"content": "李子。", "pinyin": "lǐ zi", "meaning": "Plum."},
        {"content": "李老师。", "pinyin": "lǐ lǎo shī", "meaning": "Teacher Li."},
        {"content": "桃李满天下。", "pinyin": "táo lǐ mǎn tiān xià", "meaning": "Students everywhere."}
    ],
    "瓜": [
        {"content": "西瓜。", "pinyin": "xī guā", "meaning": "Watermelon."},
        {"content": "冬瓜。", "pinyin": "dōng guā", "meaning": "Winter melon."},
        {"content": "瓜子。", "pinyin": "guā zi", "meaning": "Melon seeds."}
    ],
    "豆": [
        {"content": "豆子。", "pinyin": "dòu zi", "meaning": "Beans."},
        {"content": "豆腐。", "pinyin": "dòu fu", "meaning": "Tofu."},
        {"content": "红豆。", "pinyin": "hóng dòu", "meaning": "Red beans."}
    ],
    "碗": [
        {"content": "饭碗。", "pinyin": "fàn wǎn", "meaning": "Rice bowl."},
        {"content": "洗碗。", "pinyin": "xǐ wǎn", "meaning": "Wash dishes."},
        {"content": "一碗汤。", "pinyin": "yī wǎn tāng", "meaning": "A bowl of soup."}
    ],
    "杯": [
        {"content": "茶杯。", "pinyin": "chá bēi", "meaning": "Tea cup."},
        {"content": "水杯。", "pinyin": "shuǐ bēi", "meaning": "Water cup."},
        {"content": "一杯水。", "pinyin": "yī bēi shuǐ", "meaning": "A cup of water."}
    ],
    "盘": [
        {"content": "盘子。", "pinyin": "pán zi", "meaning": "Plate."},
        {"content": "菜盘。", "pinyin": "cài pán", "meaning": "Vegetable plate."},
        {"content": "一盘菜。", "pinyin": "yī pán cài", "meaning": "A plate of food."}
    ],
    "针": [
        {"content": "缝针。", "pinyin": "féng zhēn", "meaning": "Sewing needle."},
        {"content": "打针。", "pinyin": "dǎ zhēn", "meaning": "Get an injection."},
        {"content": "针线。", "pinyin": "zhēn xiàn", "meaning": "Needle and thread."}
    ],
    "线": [
        {"content": "线条。", "pinyin": "xiàn tiáo", "meaning": "Line."},
        {"content": "电线。", "pinyin": "diàn xiàn", "meaning": "Electric wire."},
        {"content": "针线活。", "pinyin": "zhēn xiàn huó", "meaning": "Needlework."}
    ],
    "布": [
        {"content": "布料。", "pinyin": "bù liào", "meaning": "Fabric."},
        {"content": "白布。", "pinyin": "bái bù", "meaning": "White cloth."},
        {"content": "布娃娃。", "pinyin": "bù wá wa", "meaning": "Cloth doll."}
    ],
    "衣": [
        {"content": "衣服。", "pinyin": "yī fu", "meaning": "Clothes."},
        {"content": "穿衣服。", "pinyin": "chuān yī fu", "meaning": "Put on clothes."},
        {"content": "洗衣服。", "pinyin": "xǐ yī fu", "meaning": "Wash clothes."}
    ],
    "鞋": [
        {"content": "鞋子。", "pinyin": "xié zi", "meaning": "Shoes."},
        {"content": "穿鞋。", "pinyin": "chuān xié", "meaning": "Put on shoes."},
        {"content": "运动鞋。", "pinyin": "yùn dòng xié", "meaning": "Sports shoes."}
    ],
    "帽": [
        {"content": "帽子。", "pinyin": "mào zi", "meaning": "Hat."},
        {"content": "戴帽子。", "pinyin": "dài mào zi", "meaning": "Wear a hat."},
        {"content": "红帽子。", "pinyin": "hóng mào zi", "meaning": "Red hat."}
    ],
    "包": [
        {"content": "书包。", "pinyin": "shū bāo", "meaning": "School bag."},
        {"content": "包子。", "pinyin": "bāo zi", "meaning": "Steamed bun."},
        {"content": "背包。", "pinyin": "bēi bāo", "meaning": "Backpack."}
    ],
    "墙": [
        {"content": "白墙。", "pinyin": "bái qiáng", "meaning": "White wall."},
        {"content": "墙上。", "pinyin": "qiáng shàng", "meaning": "On the wall."},
        {"content": "围墙。", "pinyin": "wéi qiáng", "meaning": "Surrounding wall."}
    ],
    "门": [
        {"content": "开门。", "pinyin": "kāi mén", "meaning": "Open the door."},
        {"content": "关门。", "pinyin": "guān mén", "meaning": "Close the door."},
        {"content": "大门。", "pinyin": "dà mén", "meaning": "Main gate."}
    ],
    "窗": [
        {"content": "窗户。", "pinyin": "chuāng hu", "meaning": "Window."},
        {"content": "开窗。", "pinyin": "kāi chuāng", "meaning": "Open the window."},
        {"content": "窗台。", "pinyin": "chuāng tái", "meaning": "Window sill."}
    ],
    "床": [
        {"content": "睡觉的床。", "pinyin": "shuì jiào de chuáng", "meaning": "Bed for sleeping."},
        {"content": "上床睡觉。", "pinyin": "shàng chuáng shuì jiào", "meaning": "Go to bed."},
        {"content": "床单。", "pinyin": "chuáng dān", "meaning": "Bed sheet."}
    ],
    "灯": [
        {"content": "电灯。", "pinyin": "diàn dēng", "meaning": "Electric light."},
        {"content": "开灯。", "pinyin": "kāi dēng", "meaning": "Turn on the light."},
        {"content": "台灯。", "pinyin": "tái dēng", "meaning": "Table lamp."}
    ]
}

def add_example_sentences_2():
    """为第二批一级汉字添加例句"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        added_count = 0
        
        for character, sentences in EXAMPLE_SENTENCES_2.items():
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
    print("开始添加第二批一级汉字例句...")
    success = add_example_sentences_2()
    if success:
        print("第二批例句添加完成！")
    else:
        print("第二批例句添加失败！")
