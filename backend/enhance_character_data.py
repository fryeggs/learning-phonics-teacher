#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强汉字数据 - 添加拼音、含义、等级分类等完整信息
"""

import sys
import os
from sqlalchemy.orm import Session

# 添加app目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.models.database import SessionLocal
from app.models.character import Character
from app.models.sentence import Sentence

def get_enhanced_character_data():
    """
    获取增强的汉字数据，包含拼音、含义、等级等信息
    """
    # 一级汉字（最常用的100个汉字）
    level1_chars = {
        "一": {"pinyin": "yī", "meaning": "数词，最小的正整数", "difficulty": 1},
        "二": {"pinyin": "èr", "meaning": "数词，一加一的和", "difficulty": 1},
        "三": {"pinyin": "sān", "meaning": "数词，二加一的和", "difficulty": 1},
        "四": {"pinyin": "sì", "meaning": "数词，三加一的和", "difficulty": 2},
        "五": {"pinyin": "wǔ", "meaning": "数词，四加一的和", "difficulty": 2},
        "六": {"pinyin": "liù", "meaning": "数词，五加一的和", "difficulty": 2},
        "七": {"pinyin": "qī", "meaning": "数词，六加一的和", "difficulty": 2},
        "八": {"pinyin": "bā", "meaning": "数词，七加一的和", "difficulty": 2},
        "九": {"pinyin": "jiǔ", "meaning": "数词，八加一的和", "difficulty": 2},
        "十": {"pinyin": "shí", "meaning": "数词，九加一的和", "difficulty": 2},
        "人": {"pinyin": "rén", "meaning": "能制造工具并使用工具进行劳动的高等动物", "difficulty": 1},
        "大": {"pinyin": "dà", "meaning": "指面积、体积、容量、数量、强度、力量超过一般", "difficulty": 1},
        "小": {"pinyin": "xiǎo", "meaning": "指面积、体积、容量、数量、强度、力量不及一般", "difficulty": 1},
        "上": {"pinyin": "shàng", "meaning": "位置在高处的，与下相对", "difficulty": 1},
        "下": {"pinyin": "xià", "meaning": "位置在低处的，与上相对", "difficulty": 1},
        "中": {"pinyin": "zhōng", "meaning": "和四方、上下或两端距离同等的地位", "difficulty": 1},
        "天": {"pinyin": "tiān", "meaning": "在地面以上的高空", "difficulty": 2},
        "地": {"pinyin": "dì", "meaning": "人类生长活动的所在", "difficulty": 2},
        "水": {"pinyin": "shuǐ", "meaning": "一种无色、无臭、透明的液体", "difficulty": 2},
        "火": {"pinyin": "huǒ", "meaning": "燃烧，物质燃烧时所发出的光和焰", "difficulty": 2},
        "木": {"pinyin": "mù", "meaning": "树类植物的通称", "difficulty": 2},
        "金": {"pinyin": "jīn", "meaning": "一种化学元素，符号Au", "difficulty": 2},
        "土": {"pinyin": "tǔ", "meaning": "地面上的泥沙混合物", "difficulty": 1},
        "山": {"pinyin": "shān", "meaning": "地面形成的高耸的部分", "difficulty": 1},
        "日": {"pinyin": "rì", "meaning": "太阳", "difficulty": 2},
        "月": {"pinyin": "yuè", "meaning": "地球的天然卫星", "difficulty": 2},
        "年": {"pinyin": "nián", "meaning": "地球绕太阳一周的时间", "difficulty": 3},
        "手": {"pinyin": "shǒu", "meaning": "人和某些动物臂前端的部分", "difficulty": 2},
        "足": {"pinyin": "zú", "meaning": "脚", "difficulty": 2},
        "口": {"pinyin": "kǒu", "meaning": "人和动物吃东西和发声的器官", "difficulty": 1},
        "目": {"pinyin": "mù", "meaning": "眼睛", "difficulty": 2},
        "耳": {"pinyin": "ěr", "meaning": "听觉和平衡感觉的器官", "difficulty": 3},
        "心": {"pinyin": "xīn", "meaning": "人和高等动物体内主管血液循环的器官", "difficulty": 2},
        "白": {"pinyin": "bái", "meaning": "雪花或乳汁那样的颜色", "difficulty": 2},
        "黑": {"pinyin": "hēi", "meaning": "像墨和煤那样的颜色", "difficulty": 3},
        "红": {"pinyin": "hóng", "meaning": "像鲜血的颜色", "difficulty": 3},
        "绿": {"pinyin": "lǜ", "meaning": "像草和树叶茂盛时的颜色", "difficulty": 4},
        "来": {"pinyin": "lái", "meaning": "从别的地方到这里", "difficulty": 3},
        "去": {"pinyin": "qù", "meaning": "从所在的地方到别的地方", "difficulty": 2},
        "好": {"pinyin": "hǎo", "meaning": "优点多或使人满意的", "difficulty": 3},
        "不": {"pinyin": "bù", "meaning": "用在动词、形容词和其它词前面表示否定", "difficulty": 2},
        "是": {"pinyin": "shì", "meaning": "表示肯定", "difficulty": 3},
        "有": {"pinyin": "yǒu", "meaning": "存在", "difficulty": 3},
        "我": {"pinyin": "wǒ", "meaning": "自称，自己", "difficulty": 3},
        "你": {"pinyin": "nǐ", "meaning": "称对方", "difficulty": 3},
        "他": {"pinyin": "tā", "meaning": "称自己和对方以外的某个人", "difficulty": 3},
        "她": {"pinyin": "tā", "meaning": "称自己和对方以外的某个女性", "difficulty": 3},
        "它": {"pinyin": "tā", "meaning": "称人以外的事物", "difficulty": 3},
        "们": {"pinyin": "men", "meaning": "用在某些代词后，表示复数", "difficulty": 3},
        "这": {"pinyin": "zhè", "meaning": "代词，指示比较近的时间、地点或事物", "difficulty": 3},
        "那": {"pinyin": "nà", "meaning": "代词，指示比较远的时间、地点或事物", "difficulty": 3},
        "什": {"pinyin": "shén", "meaning": "疑问代词，表示疑问", "difficulty": 3},
        "么": {"pinyin": "me", "meaning": "助词，用在疑问代词后", "difficulty": 3},
        "的": {"pinyin": "de", "meaning": "助词，用在定语后面", "difficulty": 2},
        "了": {"pinyin": "le", "meaning": "助词，表示动作的完成", "difficulty": 2},
        "在": {"pinyin": "zài", "meaning": "存在于某个地方", "difficulty": 2},
        "和": {"pinyin": "hé", "meaning": "连词，表示并列关系", "difficulty": 2},
        "与": {"pinyin": "yǔ", "meaning": "连词，和", "difficulty": 3},
        "到": {"pinyin": "dào", "meaning": "动词，表示到达", "difficulty": 2},
        "从": {"pinyin": "cóng", "meaning": "介词，表示起点", "difficulty": 3},
        "为": {"pinyin": "wéi", "meaning": "介词，表示目的", "difficulty": 3},
        "以": {"pinyin": "yǐ", "meaning": "介词，表示方式", "difficulty": 3},
        "可": {"pinyin": "kě", "meaning": "助动词，表示可能", "difficulty": 2},
        "能": {"pinyin": "néng", "meaning": "助动词，表示能力", "difficulty": 3},
        "会": {"pinyin": "huì", "meaning": "助动词，表示可能或能力", "difficulty": 3},
        "要": {"pinyin": "yào", "meaning": "助动词，表示需要", "difficulty": 2},
        "想": {"pinyin": "xiǎng", "meaning": "动词，思考", "difficulty": 3},
        "看": {"pinyin": "kàn", "meaning": "动词，用眼睛观察", "difficulty": 2},
        "听": {"pinyin": "tīng", "meaning": "动词，用耳朵感受声音", "difficulty": 3},
        "说": {"pinyin": "shuō", "meaning": "动词，用语言表达", "difficulty": 3},
        "做": {"pinyin": "zuò", "meaning": "动词，进行某种活动", "difficulty": 2},
        "吃": {"pinyin": "chī", "meaning": "动词，把食物放进口中咀嚼咽下", "difficulty": 2},
        "喝": {"pinyin": "hē", "meaning": "动词，把液体吞入口中", "difficulty": 2},
        "走": {"pinyin": "zǒu", "meaning": "动词，人或动物的脚交替向前移动", "difficulty": 2},
        "跑": {"pinyin": "pǎo", "meaning": "动词，快速移动", "difficulty": 3},
        "飞": {"pinyin": "fēi", "meaning": "动词，在空中移动", "difficulty": 3},
        "游": {"pinyin": "yóu", "meaning": "动词，在水中移动", "difficulty": 3},
        "学": {"pinyin": "xué", "meaning": "动词，获得知识或技能", "difficulty": 3},
        "教": {"pinyin": "jiāo", "meaning": "动词，把知识或技能传授给别人", "difficulty": 4},
        "读": {"pinyin": "dú", "meaning": "动词，看着文字念出声音", "difficulty": 3},
        "写": {"pinyin": "xiě", "meaning": "动词，用笔画出文字", "difficulty": 3},
        "画": {"pinyin": "huà", "meaning": "动词，用笔等工具做图", "difficulty": 3},
        "唱": {"pinyin": "chàng", "meaning": "动词，发出乐音", "difficulty": 3},
        "跳": {"pinyin": "tiào", "meaning": "动词，两脚离地向上或向前移动", "difficulty": 3},
        "玩": {"pinyin": "wán", "meaning": "动词，游戏，娱乐", "difficulty": 2},
        "笑": {"pinyin": "xiào", "meaning": "动词，露出愉快的表情", "difficulty": 3},
        "哭": {"pinyin": "kū", "meaning": "动词，因痛苦或悲伤而流泪", "difficulty": 3},
        "睡": {"pinyin": "shuì", "meaning": "动词，闭眼休息", "difficulty": 3},
        "起": {"pinyin": "qǐ", "meaning": "动词，由躺而坐或由坐而立", "difficulty": 2},
        "坐": {"pinyin": "zuò", "meaning": "动词，把臀部放在椅子等上面", "difficulty": 2},
        "站": {"pinyin": "zhàn", "meaning": "动词，直立", "difficulty": 3},
        "躺": {"pinyin": "tāng", "meaning": "动词，平卧", "difficulty": 4},
        "开": {"pinyin": "kāi", "meaning": "动词，使关闭的东西不再关闭", "difficulty": 2},
        "关": {"pinyin": "guān", "meaning": "动词，使开着的东西合拢", "difficulty": 3},
        "进": {"pinyin": "jìn", "meaning": "动词，向前移动", "difficulty": 3},
        "出": {"pinyin": "chū", "meaning": "动词，从里面到外面", "difficulty": 2},
        "回": {"pinyin": "huí", "meaning": "动词，返回原来的地方", "difficulty": 3},
        "过": {"pinyin": "guò", "meaning": "动词，从一边到另一边", "difficulty": 3},
        "给": {"pinyin": "gěi", "meaning": "动词，把东西转移到别人那里", "difficulty": 3},
        "拿": {"pinyin": "ná", "meaning": "动词，用手取", "difficulty": 3},
        "放": {"pinyin": "fàng", "meaning": "动词，把东西搁置在某个地方", "difficulty": 2},
        "买": {"pinyin": "mǎi", "meaning": "动词，拿钱换东西", "difficulty": 3},
        "卖": {"pinyin": "mài", "meaning": "动词，拿东西换钱", "difficulty": 4},
        "用": {"pinyin": "yòng", "meaning": "动词，使用", "difficulty": 2},
        "穿": {"pinyin": "chuān", "meaning": "动词，把衣物套在身上", "difficulty": 3},
        "脱": {"pinyin": "tuō", "meaning": "动词，把穿着的衣物除下", "difficulty": 4},
        "洗": {"pinyin": "xǐ", "meaning": "动词，用水去掉污垢", "difficulty": 3},
        "刷": {"pinyin": "shuā", "meaning": "动词，用刷子清洁", "difficulty": 4},
        "擦": {"pinyin": "cā", "meaning": "动词，用布等摩擦使干净", "difficulty": 4},
        "扫": {"pinyin": "sǎo", "meaning": "动词，用扫帚清除垃圾", "difficulty": 4},
        "拖": {"pinyin": "tuō", "meaning": "动词，在地面上拉着走", "difficulty": 4},
        "抹": {"pinyin": "mǒ", "meaning": "动词，用手或布等摩擦", "difficulty": 4},
        "切": {"pinyin": "qiē", "meaning": "动词，用刀把东西分开", "difficulty": 4},
        "煮": {"pinyin": "zhǔ", "meaning": "动词，把食物放在水里用火加热", "difficulty": 4},
        "炒": {"pinyin": "chǎo", "meaning": "动词，用少量油在锅里加热翻动", "difficulty": 4}
    }
    
    return level1_chars

def get_sample_sentences():
    """
    获取示例句子数据
    """
    sentences = [
        {"char": "一", "content": "一个苹果", "pinyin": "yī gè píng guǒ", "meaning": "数量词的使用"},
        {"char": "一", "content": "一起玩", "pinyin": "yī qǐ wán", "meaning": "表示共同行动"},
        {"char": "二", "content": "二月天", "pinyin": "èr yuè tiān", "meaning": "表示月份"},
        {"char": "三", "content": "三个人", "pinyin": "sān gè rén", "meaning": "数量的表达"},
        {"char": "人", "content": "好人", "pinyin": "hǎo rén", "meaning": "形容人的品格"},
        {"char": "大", "content": "大树", "pinyin": "dà shù", "meaning": "形容树的大小"},
        {"char": "小", "content": "小鸟", "pinyin": "xiǎo niǎo", "meaning": "形容鸟的大小"},
        {"char": "水", "content": "喝水", "pinyin": "hē shuǐ", "meaning": "日常行为"},
        {"char": "火", "content": "火车", "pinyin": "huǒ chē", "meaning": "交通工具"},
        {"char": "好", "content": "很好", "pinyin": "hěn hǎo", "meaning": "表示程度"},
        {"char": "我", "content": "我家", "pinyin": "wǒ jiā", "meaning": "表示所属"},
        {"char": "你", "content": "你好", "pinyin": "nǐ hǎo", "meaning": "问候语"},
        {"char": "看", "content": "看书", "pinyin": "kàn shū", "meaning": "阅读行为"},
        {"char": "吃", "content": "吃饭", "pinyin": "chī fàn", "meaning": "用餐行为"},
        {"char": "学", "content": "学习", "pinyin": "xué xí", "meaning": "获取知识"}
    ]
    
    return sentences

def enhance_database():
    """
    增强数据库中的汉字信息
    """
    db = SessionLocal()
    
    try:
        print("🔄 开始增强汉字数据...")
        
        # 获取增强数据
        enhanced_data = get_enhanced_character_data()
        
        updated_count = 0
        for char, info in enhanced_data.items():
            # 查找现有汉字
            existing_char = db.query(Character).filter(
                Character.character == char
            ).first()
            
            if existing_char:
                # 更新现有汉字信息
                existing_char.pinyin = info["pinyin"]
                existing_char.meaning = info["meaning"]
                existing_char.level = 1  # 设为一级汉字
                existing_char.difficulty = info["difficulty"]
                existing_char.frequency_rank = updated_count + 1
                existing_char.is_common = True
                existing_char.is_active = True
                updated_count += 1
                print(f"✅ 更新汉字: {char} - {info['pinyin']} - {info['meaning']}")
        
        db.commit()
        print(f"✅ 更新了 {updated_count} 个一级汉字的信息")
        
        # 创建示例句子
        print("📝 创建示例句子...")
        sentences_data = get_sample_sentences()
        
        sentence_count = 0
        for sentence_data in sentences_data:
            # 查找目标汉字
            target_char = db.query(Character).filter(
                Character.character == sentence_data["char"]
            ).first()
            
            if target_char:
                # 检查句子是否已存在
                existing_sentence = db.query(Sentence).filter(
                    Sentence.content == sentence_data["content"]
                ).first()
                
                if not existing_sentence:
                    sentence = Sentence(
                        content=sentence_data["content"],
                        target_character_id=target_char.id,
                        pinyin=sentence_data["pinyin"],
                        meaning=sentence_data["meaning"],
                        sentence_type="example",
                        length=len(sentence_data["content"]),
                        difficulty_level=1,
                        is_system=True
                    )
                    db.add(sentence)
                    sentence_count += 1
                    print(f"📚 添加句子: {sentence_data['content']}")
        
        db.commit()
        print(f"✅ 创建了 {sentence_count} 个示例句子")
        
        # 显示统计信息
        total_chars = db.query(Character).count()
        level1_chars = db.query(Character).filter(Character.level == 1).count()
        chars_with_pinyin = db.query(Character).filter(Character.pinyin.isnot(None)).count()
        total_sentences = db.query(Sentence).count()
        
        print(f"\n📊 数据库统计:")
        print(f"   📝 总汉字数: {total_chars}")
        print(f"   🥇 一级汉字: {level1_chars}")
        print(f"   🔤 有拼音汉字: {chars_with_pinyin}")
        print(f"   📚 示例句子: {total_sentences}")
        
        return True
        
    except Exception as e:
        print(f"❌ 增强失败: {e}")
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    success = enhance_database()
    if success:
        print("🎉 汉字数据增强完成！")
    else:
        print("💥 汉字数据增强失败！")
