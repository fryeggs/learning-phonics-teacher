#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
为第三批一级汉字添加例句
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第三批汉字的例句数据
EXAMPLE_SENTENCES_3 = {
    "春": [
        {"content": "春天来了。", "pinyin": "chūn tiān lái le", "meaning": "Spring has come."},
        {"content": "春花开放。", "pinyin": "chūn huā kāi fàng", "meaning": "Spring flowers bloom."},
        {"content": "春雨绵绵。", "pinyin": "chūn yǔ mián mián", "meaning": "Spring rain is continuous."}
    ],
    "夏": [
        {"content": "夏天很热。", "pinyin": "xià tiān hěn rè", "meaning": "Summer is very hot."},
        {"content": "夏日炎炎。", "pinyin": "xià rì yán yán", "meaning": "The summer sun is blazing."},
        {"content": "夏夜凉爽。", "pinyin": "xià yè liáng shuǎng", "meaning": "Summer nights are cool."}
    ],
    "秋": [
        {"content": "秋天到了。", "pinyin": "qiū tiān dào le", "meaning": "Autumn has arrived."},
        {"content": "秋叶飘落。", "pinyin": "qiū yè piāo luò", "meaning": "Autumn leaves are falling."},
        {"content": "秋高气爽。", "pinyin": "qiū gāo qì shuǎng", "meaning": "Autumn is crisp and clear."}
    ],
    "冬": [
        {"content": "冬天很冷。", "pinyin": "dōng tiān hěn lěng", "meaning": "Winter is very cold."},
        {"content": "冬雪纷飞。", "pinyin": "dōng xuě fēn fēi", "meaning": "Winter snow is falling."},
        {"content": "冬日暖阳。", "pinyin": "dōng rì nuǎn yáng", "meaning": "Warm winter sun."}
    ],
    "热": [
        {"content": "天气很热。", "pinyin": "tiān qì hěn rè", "meaning": "The weather is very hot."},
        {"content": "热水。", "pinyin": "rè shuǐ", "meaning": "Hot water."},
        {"content": "热情。", "pinyin": "rè qíng", "meaning": "Enthusiasm."}
    ],
    "冷": [
        {"content": "天气很冷。", "pinyin": "tiān qì hěn lěng", "meaning": "The weather is very cold."},
        {"content": "冷水。", "pinyin": "lěng shuǐ", "meaning": "Cold water."},
        {"content": "感冒了。", "pinyin": "gǎn mào le", "meaning": "Caught a cold."}
    ],
    "暖": [
        {"content": "天气暖和。", "pinyin": "tiān qì nuǎn huo", "meaning": "The weather is warm."},
        {"content": "暖气。", "pinyin": "nuǎn qì", "meaning": "Heating."},
        {"content": "心里暖暖的。", "pinyin": "xīn lǐ nuǎn nuǎn de", "meaning": "Feeling warm inside."}
    ],
    "凉": [
        {"content": "天气凉爽。", "pinyin": "tiān qì liáng shuǎng", "meaning": "The weather is cool."},
        {"content": "凉水。", "pinyin": "liáng shuǐ", "meaning": "Cool water."},
        {"content": "树荫很凉。", "pinyin": "shù yīn hěn liáng", "meaning": "The shade is very cool."}
    ],
    "打": [
        {"content": "打球。", "pinyin": "dǎ qiú", "meaning": "Play ball."},
        {"content": "打电话。", "pinyin": "dǎ diàn huà", "meaning": "Make a phone call."},
        {"content": "打开门。", "pinyin": "dǎ kāi mén", "meaning": "Open the door."}
    ],
    "拍": [
        {"content": "拍照。", "pinyin": "pāi zhào", "meaning": "Take photos."},
        {"content": "拍手。", "pinyin": "pāi shǒu", "meaning": "Clap hands."},
        {"content": "拍球。", "pinyin": "pāi qiú", "meaning": "Bounce the ball."}
    ],
    "推": [
        {"content": "推门。", "pinyin": "tuī mén", "meaning": "Push the door."},
        {"content": "推车。", "pinyin": "tuī chē", "meaning": "Push the cart."},
        {"content": "推荐。", "pinyin": "tuī jiàn", "meaning": "Recommend."}
    ],
    "拉": [
        {"content": "拉门。", "pinyin": "lā mén", "meaning": "Pull the door."},
        {"content": "拉手。", "pinyin": "lā shǒu", "meaning": "Hold hands."},
        {"content": "拉车。", "pinyin": "lā chē", "meaning": "Pull the cart."}
    ],
    "举": [
        {"content": "举手。", "pinyin": "jǔ shǒu", "meaning": "Raise your hand."},
        {"content": "举重。", "pinyin": "jǔ zhòng", "meaning": "Weightlifting."},
        {"content": "举办。", "pinyin": "jǔ bàn", "meaning": "Organize."}
    ],
    "抬": [
        {"content": "抬头。", "pinyin": "tái tóu", "meaning": "Raise your head."},
        {"content": "抬起来。", "pinyin": "tái qǐ lái", "meaning": "Lift it up."},
        {"content": "抬桌子。", "pinyin": "tái zhuō zi", "meaning": "Lift the table."}
    ],
    "记": [
        {"content": "记住。", "pinyin": "jì zhù", "meaning": "Remember."},
        {"content": "记录。", "pinyin": "jì lù", "meaning": "Record."},
        {"content": "记日记。", "pinyin": "jì rì jì", "meaning": "Keep a diary."}
    ],
    "忘": [
        {"content": "忘记了。", "pinyin": "wàng jì le", "meaning": "Forgot."},
        {"content": "不要忘记。", "pinyin": "bù yào wàng jì", "meaning": "Don't forget."},
        {"content": "忘记带书。", "pinyin": "wàng jì dài shū", "meaning": "Forgot to bring the book."}
    ],
    "想": [
        {"content": "我想你。", "pinyin": "wǒ xiǎng nǐ", "meaning": "I miss you."},
        {"content": "想一想。", "pinyin": "xiǎng yī xiǎng", "meaning": "Think about it."},
        {"content": "想吃饭。", "pinyin": "xiǎng chī fàn", "meaning": "Want to eat."}
    ],
    "思": [
        {"content": "思考。", "pinyin": "sī kǎo", "meaning": "Think."},
        {"content": "思想。", "pinyin": "sī xiǎng", "meaning": "Thought."},
        {"content": "思念。", "pinyin": "sī niàn", "meaning": "Miss."}
    ],
    "考": [
        {"content": "考试。", "pinyin": "kǎo shì", "meaning": "Exam."},
        {"content": "考虑。", "pinyin": "kǎo lǜ", "meaning": "Consider."},
        {"content": "考得好。", "pinyin": "kǎo de hǎo", "meaning": "Did well on the exam."}
    ],
    "试": [
        {"content": "试试看。", "pinyin": "shì shi kàn", "meaning": "Give it a try."},
        {"content": "试验。", "pinyin": "shì yàn", "meaning": "Experiment."},
        {"content": "试穿。", "pinyin": "shì chuān", "meaning": "Try on."}
    ],
    "圆": [
        {"content": "圆形。", "pinyin": "yuán xíng", "meaning": "Circle."},
        {"content": "圆桌。", "pinyin": "yuán zhuō", "meaning": "Round table."},
        {"content": "团圆。", "pinyin": "tuán yuán", "meaning": "Reunion."}
    ],
    "方": [
        {"content": "方形。", "pinyin": "fāng xíng", "meaning": "Square."},
        {"content": "方向。", "pinyin": "fāng xiàng", "meaning": "Direction."},
        {"content": "方法。", "pinyin": "fāng fǎ", "meaning": "Method."}
    ],
    "直": [
        {"content": "直线。", "pinyin": "zhí xiàn", "meaning": "Straight line."},
        {"content": "一直走。", "pinyin": "yī zhí zǒu", "meaning": "Go straight."},
        {"content": "直接。", "pinyin": "zhí jiē", "meaning": "Direct."}
    ],
    "弯": [
        {"content": "弯曲。", "pinyin": "wān qū", "meaning": "Curved."},
        {"content": "转弯。", "pinyin": "zhuǎn wān", "meaning": "Turn."},
        {"content": "弯腰。", "pinyin": "wān yāo", "meaning": "Bend over."}
    ],
    "今": [
        {"content": "今天。", "pinyin": "jīn tiān", "meaning": "Today."},
        {"content": "今年。", "pinyin": "jīn nián", "meaning": "This year."},
        {"content": "今晚。", "pinyin": "jīn wǎn", "meaning": "Tonight."}
    ],
    "明": [
        {"content": "明天。", "pinyin": "míng tiān", "meaning": "Tomorrow."},
        {"content": "明年。", "pinyin": "míng nián", "meaning": "Next year."},
        {"content": "明亮。", "pinyin": "míng liàng", "meaning": "Bright."}
    ],
    "昨": [
        {"content": "昨天。", "pinyin": "zuó tiān", "meaning": "Yesterday."},
        {"content": "昨晚。", "pinyin": "zuó wǎn", "meaning": "Last night."},
        {"content": "昨日。", "pinyin": "zuó rì", "meaning": "Yesterday."}
    ],
    "店": [
        {"content": "商店。", "pinyin": "shāng diàn", "meaning": "Store."},
        {"content": "书店。", "pinyin": "shū diàn", "meaning": "Bookstore."},
        {"content": "开店。", "pinyin": "kāi diàn", "meaning": "Open a store."}
    ],
    "馆": [
        {"content": "图书馆。", "pinyin": "tú shū guǎn", "meaning": "Library."},
        {"content": "博物馆。", "pinyin": "bó wù guǎn", "meaning": "Museum."},
        {"content": "饭馆。", "pinyin": "fàn guǎn", "meaning": "Restaurant."}
    ],
    "场": [
        {"content": "广场。", "pinyin": "guǎng chǎng", "meaning": "Square."},
        {"content": "操场。", "pinyin": "cāo chǎng", "meaning": "Playground."},
        {"content": "市场。", "pinyin": "shì chǎng", "meaning": "Market."}
    ],
    "院": [
        {"content": "院子。", "pinyin": "yuàn zi", "meaning": "Courtyard."},
        {"content": "医院。", "pinyin": "yī yuàn", "meaning": "Hospital."},
        {"content": "学院。", "pinyin": "xué yuàn", "meaning": "College."}
    ],
    "园": [
        {"content": "花园。", "pinyin": "huā yuán", "meaning": "Garden."},
        {"content": "公园。", "pinyin": "gōng yuán", "meaning": "Park."},
        {"content": "动物园。", "pinyin": "dòng wù yuán", "meaning": "Zoo."}
    ],
    "铁": [
        {"content": "铁路。", "pinyin": "tiě lù", "meaning": "Railway."},
        {"content": "铁锅。", "pinyin": "tiě guō", "meaning": "Iron pot."},
        {"content": "钢铁。", "pinyin": "gāng tiě", "meaning": "Steel."}
    ],
    "金": [
        {"content": "金子。", "pinyin": "jīn zi", "meaning": "Gold."},
        {"content": "金钱。", "pinyin": "jīn qián", "meaning": "Money."},
        {"content": "金色。", "pinyin": "jīn sè", "meaning": "Golden."}
    ],
    "银": [
        {"content": "银子。", "pinyin": "yín zi", "meaning": "Silver."},
        {"content": "银行。", "pinyin": "yín háng", "meaning": "Bank."},
        {"content": "银色。", "pinyin": "yín sè", "meaning": "Silver color."}
    ]
}

def add_example_sentences_3():
    """为第三批一级汉字添加例句"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        added_count = 0
        
        for character, sentences in EXAMPLE_SENTENCES_3.items():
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
    print("开始添加第三批一级汉字例句...")
    success = add_example_sentences_3()
    if success:
        print("第三批例句添加完成！")
    else:
        print("第三批例句添加失败！")
