#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量补充一级汉字的拼音和含义数据
使用常用汉字数据库进行批量更新
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 常用汉字数据 - 分批处理
BATCH_CHARACTERS = {
    # 第一批：基础汉字
    "土": {"pinyin": "tǔ", "meaning": "土地；泥土"},
    "木": {"pinyin": "mù", "meaning": "木头；树木"},
    "金": {"pinyin": "jīn", "meaning": "金子；金属"},
    "石": {"pinyin": "shí", "meaning": "石头；岩石"},
    "草": {"pinyin": "cǎo", "meaning": "草；草地"},
    "花": {"pinyin": "huā", "meaning": "花朵；开花"},
    "树": {"pinyin": "shù", "meaning": "树木；大树"},
    "叶": {"pinyin": "yè", "meaning": "叶子；树叶"},
    "根": {"pinyin": "gēn", "meaning": "根；根部"},
    "果": {"pinyin": "guǒ", "meaning": "果实；水果"},
    
    # 第二批：天气和自然
    "风": {"pinyin": "fēng", "meaning": "风；刮风"},
    "雨": {"pinyin": "yǔ", "meaning": "雨；下雨"},
    "雪": {"pinyin": "xuě", "meaning": "雪；下雪"},
    "云": {"pinyin": "yún", "meaning": "云；云朵"},
    "雷": {"pinyin": "léi", "meaning": "雷；打雷"},
    "电": {"pinyin": "diàn", "meaning": "闪电；电"},
    "冰": {"pinyin": "bīng", "meaning": "冰；结冰"},
    "霜": {"pinyin": "shuāng", "meaning": "霜；霜冻"},
    "露": {"pinyin": "lù", "meaning": "露水；露珠"},
    "雾": {"pinyin": "wù", "meaning": "雾；雾气"},
    
    # 第三批：身体部位扩展
    "心": {"pinyin": "xīn", "meaning": "心；心脏"},
    "肝": {"pinyin": "gān", "meaning": "肝；肝脏"},
    "肺": {"pinyin": "fèi", "meaning": "肺；肺部"},
    "胃": {"pinyin": "wèi", "meaning": "胃；胃部"},
    "肾": {"pinyin": "shèn", "meaning": "肾；肾脏"},
    "骨": {"pinyin": "gǔ", "meaning": "骨头；骨骼"},
    "肉": {"pinyin": "ròu", "meaning": "肉；肌肉"},
    "血": {"pinyin": "xuè", "meaning": "血；血液"},
    "皮": {"pinyin": "pí", "meaning": "皮肤；皮"},
    "毛": {"pinyin": "máo", "meaning": "毛发；毛"},
    
    # 第四批：食物扩展
    "饭": {"pinyin": "fàn", "meaning": "米饭；吃饭"},
    "粥": {"pinyin": "zhōu", "meaning": "粥；稀饭"},
    "汤": {"pinyin": "tāng", "meaning": "汤；汤水"},
    "茶": {"pinyin": "chá", "meaning": "茶；茶叶"},
    "酒": {"pinyin": "jiǔ", "meaning": "酒；酒类"},
    "醋": {"pinyin": "cù", "meaning": "醋；酸醋"},
    "油": {"pinyin": "yóu", "meaning": "油；食用油"},
    "酱": {"pinyin": "jiàng", "meaning": "酱；调料"},
    "糖": {"pinyin": "táng", "meaning": "糖；甜味"},
    "蜜": {"pinyin": "mì", "meaning": "蜂蜜；甜蜜"},
    
    # 第五批：衣物
    "衣": {"pinyin": "yī", "meaning": "衣服；穿衣"},
    "裤": {"pinyin": "kù", "meaning": "裤子；长裤"},
    "裙": {"pinyin": "qún", "meaning": "裙子；连衣裙"},
    "帽": {"pinyin": "mào", "meaning": "帽子；戴帽"},
    "鞋": {"pinyin": "xié", "meaning": "鞋子；穿鞋"},
    "袜": {"pinyin": "wà", "meaning": "袜子；穿袜"},
    "带": {"pinyin": "dài", "meaning": "带子；腰带"},
    "扣": {"pinyin": "kòu", "meaning": "扣子；纽扣"},
    "袋": {"pinyin": "dài", "meaning": "袋子；口袋"},
    "包": {"pinyin": "bāo", "meaning": "包；书包"},
    
    # 第六批：交通工具
    "船": {"pinyin": "chuán", "meaning": "船；轮船"},
    "飞": {"pinyin": "fēi", "meaning": "飞机；飞行"},
    "马": {"pinyin": "mǎ", "meaning": "马；骑马"},
    "驴": {"pinyin": "lǘ", "meaning": "驴；毛驴"},
    "骆": {"pinyin": "luò", "meaning": "骆驼；沙漠"},
    "象": {"pinyin": "xiàng", "meaning": "大象；象牙"},
    "虎": {"pinyin": "hǔ", "meaning": "老虎；虎威"},
    "狮": {"pinyin": "shī", "meaning": "狮子；狮王"},
    "熊": {"pinyin": "xióng", "meaning": "熊；狗熊"},
    "鹿": {"pinyin": "lù", "meaning": "鹿；梅花鹿"},
    
    # 第七批：工具和用品
    "刀": {"pinyin": "dāo", "meaning": "刀；刀具"},
    "剑": {"pinyin": "jiàn", "meaning": "剑；宝剑"},
    "枪": {"pinyin": "qiāng", "meaning": "枪；手枪"},
    "弓": {"pinyin": "gōng", "meaning": "弓；弓箭"},
    "箭": {"pinyin": "jiàn", "meaning": "箭；射箭"},
    "锤": {"pinyin": "chuí", "meaning": "锤子；铁锤"},
    "钉": {"pinyin": "dīng", "meaning": "钉子；钉住"},
    "锯": {"pinyin": "jù", "meaning": "锯子；锯木"},
    "斧": {"pinyin": "fǔ", "meaning": "斧头；砍柴"},
    "铲": {"pinyin": "chǎn", "meaning": "铲子；铲土"},
    
    # 第八批：建筑和居住
    "房": {"pinyin": "fáng", "meaning": "房子；房间"},
    "屋": {"pinyin": "wū", "meaning": "屋子；房屋"},
    "楼": {"pinyin": "lóu", "meaning": "楼房；高楼"},
    "塔": {"pinyin": "tǎ", "meaning": "塔；宝塔"},
    "桥": {"pinyin": "qiáo", "meaning": "桥；大桥"},
    "路": {"pinyin": "lù", "meaning": "路；道路"},
    "街": {"pinyin": "jiē", "meaning": "街道；大街"},
    "巷": {"pinyin": "xiàng", "meaning": "巷子；小巷"},
    "院": {"pinyin": "yuàn", "meaning": "院子；庭院"},
    "园": {"pinyin": "yuán", "meaning": "花园；公园"},
    
    # 第九批：学习和文化
    "字": {"pinyin": "zì", "meaning": "汉字；文字"},
    "词": {"pinyin": "cí", "meaning": "词语；单词"},
    "句": {"pinyin": "jù", "meaning": "句子；语句"},
    "文": {"pinyin": "wén", "meaning": "文章；文字"},
    "章": {"pinyin": "zhāng", "meaning": "章节；文章"},
    "页": {"pinyin": "yè", "meaning": "页面；书页"},
    "本": {"pinyin": "běn", "meaning": "本子；书本"},
    "册": {"pinyin": "cè", "meaning": "册子；手册"},
    "卷": {"pinyin": "juàn", "meaning": "卷子；试卷"},
    "题": {"pinyin": "tí", "meaning": "题目；问题"},
    
    # 第十批：数量和计量
    "双": {"pinyin": "shuāng", "meaning": "双；一对"},
    "对": {"pinyin": "duì", "meaning": "对；正确"},
    "半": {"pinyin": "bàn", "meaning": "一半；半个"},
    "全": {"pinyin": "quán", "meaning": "全部；完全"},
    "空": {"pinyin": "kōng", "meaning": "空的；天空"},
    "满": {"pinyin": "mǎn", "meaning": "满的；充满"},
    "多": {"pinyin": "duō", "meaning": "很多；多少"},
    "少": {"pinyin": "shǎo", "meaning": "很少；少量"},
    "够": {"pinyin": "gòu", "meaning": "足够；够用"},
    "缺": {"pinyin": "quē", "meaning": "缺少；缺乏"},
    
    # 第十一批：情感和状态
    "喜": {"pinyin": "xǐ", "meaning": "喜欢；高兴"},
    "怒": {"pinyin": "nù", "meaning": "愤怒；生气"},
    "哀": {"pinyin": "āi", "meaning": "悲哀；伤心"},
    "乐": {"pinyin": "lè", "meaning": "快乐；音乐"},
    "爱": {"pinyin": "ài", "meaning": "爱；喜爱"},
    "恨": {"pinyin": "hèn", "meaning": "恨；讨厌"},
    "怕": {"pinyin": "pà", "meaning": "害怕；恐惧"},
    "急": {"pinyin": "jí", "meaning": "着急；紧急"},
    "慢": {"pinyin": "màn", "meaning": "慢；缓慢"},
    "忙": {"pinyin": "máng", "meaning": "忙碌；繁忙"},
    
    # 第十二批：动作扩展
    "拿": {"pinyin": "ná", "meaning": "拿；取"},
    "放": {"pinyin": "fàng", "meaning": "放；放置"},
    "给": {"pinyin": "gěi", "meaning": "给；给予"},
    "要": {"pinyin": "yào", "meaning": "要；需要"},
    "用": {"pinyin": "yòng", "meaning": "使用；用"},
    "做": {"pinyin": "zuò", "meaning": "做；制作"},
    "造": {"pinyin": "zào", "meaning": "制造；建造"},
    "建": {"pinyin": "jiàn", "meaning": "建设；建造"},
    "修": {"pinyin": "xiū", "meaning": "修理；修建"},
    "破": {"pinyin": "pò", "meaning": "破坏；破碎"},
}

def batch_update_characters():
    """批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_CHARACTERS.items():
            # 检查汉字是否存在于一级汉字中
            cursor.execute(
                "SELECT id FROM characters WHERE character = ? AND level = 1",
                (character,)
            )
            result = cursor.fetchone()
            
            if result:
                # 检查是否已有数据
                cursor.execute(
                    "SELECT pinyin, meaning FROM characters WHERE character = ? AND level = 1",
                    (character,)
                )
                existing = cursor.fetchone()
                
                if not existing[0] or not existing[1]:  # 如果拼音或含义为空
                    # 更新拼音和含义
                    cursor.execute(
                        "UPDATE characters SET pinyin = ?, meaning = ? WHERE character = ? AND level = 1",
                        (data["pinyin"], data["meaning"], character)
                    )
                    updated_count += 1
                    print(f"更新: {character} - {data['pinyin']} - {data['meaning']}")
        
        # 提交更改
        conn.commit()
        print(f"\n成功更新了 {updated_count} 个一级汉字的数据")
        
        # 检查更新后的统计
        cursor.execute('''
        SELECT 
            COUNT(*) as total,
            COUNT(CASE WHEN pinyin IS NOT NULL AND pinyin != '' THEN 1 END) as has_pinyin,
            COUNT(CASE WHEN meaning IS NOT NULL AND meaning != '' THEN 1 END) as has_meaning
        FROM characters 
        WHERE level = 1
        ''')
        
        result = cursor.fetchone()
        print(f"\n更新后统计:")
        print(f"一级汉字总数: {result[0]}")
        print(f"有拼音的: {result[1]}")
        print(f"有含义的: {result[2]}")
        
        conn.close()
        
    except Exception as e:
        print(f"更新失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("开始批量更新一级汉字数据...")
    success = batch_update_characters()
    if success:
        print("批量更新完成！")
    else:
        print("批量更新失败！")
