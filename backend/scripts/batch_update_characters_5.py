#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第五批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第五批常用汉字数据
BATCH_5_CHARACTERS = {
    # 更多基础汉字
    "了": {"pinyin": "le", "meaning": "完了；了解"},
    "的": {"pinyin": "de", "meaning": "的；属于"},
    "我": {"pinyin": "wǒ", "meaning": "我；自己"},
    "你": {"pinyin": "nǐ", "meaning": "你；您"},
    "他": {"pinyin": "tā", "meaning": "他；那个人"},
    "她": {"pinyin": "tā", "meaning": "她；女性"},
    "它": {"pinyin": "tā", "meaning": "它；物品"},
    "们": {"pinyin": "men", "meaning": "们；复数"},
    "这": {"pinyin": "zhè", "meaning": "这个；这里"},
    "那": {"pinyin": "nà", "meaning": "那个；那里"},
    
    # 更多动词
    "能": {"pinyin": "néng", "meaning": "能够；可以"},
    "会": {"pinyin": "huì", "meaning": "会；能够"},
    "可": {"pinyin": "kě", "meaning": "可以；可能"},
    "要": {"pinyin": "yào", "meaning": "要；需要"},
    "想": {"pinyin": "xiǎng", "meaning": "想；思考"},
    "知": {"pinyin": "zhī", "meaning": "知道；了解"},
    "道": {"pinyin": "dào", "meaning": "道路；知道"},
    "得": {"pinyin": "de", "meaning": "得到；获得"},
    "让": {"pinyin": "ràng", "meaning": "让；使"},
    "把": {"pinyin": "bǎ", "meaning": "把；拿"},
    
    # 更多形容词
    "多": {"pinyin": "duō", "meaning": "很多；多少"},
    "少": {"pinyin": "shǎo", "meaning": "很少；少量"},
    "老": {"pinyin": "lǎo", "meaning": "年老；老人"},
    "新": {"pinyin": "xīn", "meaning": "新的；新鲜"},
    "旧": {"pinyin": "jiù", "meaning": "旧的；以前"},
    "难": {"pinyin": "nán", "meaning": "困难；难题"},
    "易": {"pinyin": "yì", "meaning": "容易；简单"},
    "重": {"pinyin": "zhòng", "meaning": "重的；重要"},
    "轻": {"pinyin": "qīng", "meaning": "轻的；轻松"},
    "快": {"pinyin": "kuài", "meaning": "快的；迅速"},
    
    # 更多时间词汇
    "时": {"pinyin": "shí", "meaning": "时间；时候"},
    "候": {"pinyin": "hòu", "meaning": "时候；等候"},
    "刻": {"pinyin": "kè", "meaning": "时刻；刻度"},
    "间": {"pinyin": "jiān", "meaning": "时间；中间"},
    "期": {"pinyin": "qī", "meaning": "期间；日期"},
    "段": {"pinyin": "duàn", "meaning": "段落；一段"},
    "瞬": {"pinyin": "shùn", "meaning": "瞬间；一瞬"},
    "刹": {"pinyin": "chà", "meaning": "刹那；刹车"},
    "霎": {"pinyin": "shà", "meaning": "霎时；一霎"},
    "顷": {"pinyin": "qǐng", "meaning": "顷刻；一顷"},
    
    # 更多地点词汇
    "这": {"pinyin": "zhè", "meaning": "这里；这个"},
    "那": {"pinyin": "nà", "meaning": "那里；那个"},
    "哪": {"pinyin": "nǎ", "meaning": "哪里；哪个"},
    "何": {"pinyin": "hé", "meaning": "何处；什么"},
    "处": {"pinyin": "chù", "meaning": "地方；处所"},
    "所": {"pinyin": "suǒ", "meaning": "地方；所在"},
    "位": {"pinyin": "wèi", "meaning": "位置；地位"},
    "点": {"pinyin": "diǎn", "meaning": "地点；一点"},
    "面": {"pinyin": "miàn", "meaning": "面；表面"},
    "边": {"pinyin": "biān", "meaning": "边；旁边"},
    
    # 更多数量词汇
    "个": {"pinyin": "gè", "meaning": "个；量词"},
    "只": {"pinyin": "zhī", "meaning": "只；一只"},
    "条": {"pinyin": "tiáo", "meaning": "条；一条"},
    "根": {"pinyin": "gēn", "meaning": "根；一根"},
    "片": {"pinyin": "piàn", "meaning": "片；一片"},
    "张": {"pinyin": "zhāng", "meaning": "张；一张"},
    "本": {"pinyin": "běn", "meaning": "本；一本"},
    "支": {"pinyin": "zhī", "meaning": "支；一支"},
    "把": {"pinyin": "bǎ", "meaning": "把；一把"},
    "块": {"pinyin": "kuài", "meaning": "块；一块"},
    
    # 更多颜色词汇
    "彩": {"pinyin": "cǎi", "meaning": "彩色；色彩"},
    "色": {"pinyin": "sè", "meaning": "颜色；色彩"},
    "深": {"pinyin": "shēn", "meaning": "深的；深度"},
    "浅": {"pinyin": "qiǎn", "meaning": "浅的；浅显"},
    "淡": {"pinyin": "dàn", "meaning": "淡的；清淡"},
    "浓": {"pinyin": "nóng", "meaning": "浓的；浓厚"},
    "鲜": {"pinyin": "xiān", "meaning": "鲜艳；新鲜"},
    "暗": {"pinyin": "àn", "meaning": "暗的；黑暗"},
    "亮": {"pinyin": "liàng", "meaning": "亮的；明亮"},
    "光": {"pinyin": "guāng", "meaning": "光；光线"},
    
    # 更多感觉词汇
    "感": {"pinyin": "gǎn", "meaning": "感觉；感受"},
    "觉": {"pinyin": "jué", "meaning": "觉得；感觉"},
    "受": {"pinyin": "shòu", "meaning": "感受；接受"},
    "情": {"pinyin": "qíng", "meaning": "感情；情况"},
    "心": {"pinyin": "xīn", "meaning": "心；心情"},
    "意": {"pinyin": "yì", "meaning": "意思；意见"},
    "思": {"pinyin": "sī", "meaning": "思想；思考"},
    "念": {"pinyin": "niàn", "meaning": "想念；念头"},
    "想": {"pinyin": "xiǎng", "meaning": "想；思考"},
    "愿": {"pinyin": "yuàn", "meaning": "愿意；心愿"},
    
    # 更多动作词汇
    "拿": {"pinyin": "ná", "meaning": "拿；取"},
    "取": {"pinyin": "qǔ", "meaning": "取；拿取"},
    "放": {"pinyin": "fàng", "meaning": "放；放置"},
    "送": {"pinyin": "sòng", "meaning": "送；赠送"},
    "带": {"pinyin": "dài", "meaning": "带；携带"},
    "领": {"pinyin": "lǐng", "meaning": "领；带领"},
    "跟": {"pinyin": "gēn", "meaning": "跟；跟随"},
    "随": {"pinyin": "suí", "meaning": "随；跟随"},
    "追": {"pinyin": "zhuī", "meaning": "追；追赶"},
    "赶": {"pinyin": "gǎn", "meaning": "赶；赶快"},
    
    # 更多生活词汇
    "吃": {"pinyin": "chī", "meaning": "吃；食用"},
    "喝": {"pinyin": "hē", "meaning": "喝；饮用"},
    "睡": {"pinyin": "shuì", "meaning": "睡觉；休息"},
    "醒": {"pinyin": "xǐng", "meaning": "醒来；清醒"},
    "起": {"pinyin": "qǐ", "meaning": "起来；起床"},
    "坐": {"pinyin": "zuò", "meaning": "坐；坐下"},
    "站": {"pinyin": "zhàn", "meaning": "站；站立"},
    "躺": {"pinyin": "tǎng", "meaning": "躺；平躺"},
    "跑": {"pinyin": "pǎo", "meaning": "跑；奔跑"},
    "走": {"pinyin": "zǒu", "meaning": "走；行走"},
    
    # 更多学习词汇
    "学": {"pinyin": "xué", "meaning": "学习；学校"},
    "习": {"pinyin": "xí", "meaning": "学习；习惯"},
    "教": {"pinyin": "jiāo", "meaning": "教；教学"},
    "读": {"pinyin": "dú", "meaning": "读；阅读"},
    "写": {"pinyin": "xiě", "meaning": "写；书写"},
    "画": {"pinyin": "huà", "meaning": "画；绘画"},
    "唱": {"pinyin": "chàng", "meaning": "唱；歌唱"},
    "跳": {"pinyin": "tiào", "meaning": "跳；跳舞"},
    "玩": {"pinyin": "wán", "meaning": "玩；游戏"},
    "乐": {"pinyin": "lè", "meaning": "快乐；音乐"},
    
    # 更多家庭词汇
    "家": {"pinyin": "jiā", "meaning": "家；家庭"},
    "房": {"pinyin": "fáng", "meaning": "房子；房间"},
    "屋": {"pinyin": "wū", "meaning": "屋子；房屋"},
    "门": {"pinyin": "mén", "meaning": "门；大门"},
    "窗": {"pinyin": "chuāng", "meaning": "窗户；窗口"},
    "床": {"pinyin": "chuáng", "meaning": "床；睡床"},
    "桌": {"pinyin": "zhuō", "meaning": "桌子；餐桌"},
    "椅": {"pinyin": "yǐ", "meaning": "椅子；座椅"},
    "柜": {"pinyin": "guì", "meaning": "柜子；衣柜"},
    "箱": {"pinyin": "xiāng", "meaning": "箱子；行李箱"},
    
    # 更多食物词汇
    "饭": {"pinyin": "fàn", "meaning": "米饭；吃饭"},
    "菜": {"pinyin": "cài", "meaning": "蔬菜；菜肴"},
    "汤": {"pinyin": "tāng", "meaning": "汤；汤水"},
    "粥": {"pinyin": "zhōu", "meaning": "粥；稀饭"},
    "面": {"pinyin": "miàn", "meaning": "面条；面粉"},
    "包": {"pinyin": "bāo", "meaning": "包子；面包"},
    "饼": {"pinyin": "bǐng", "meaning": "饼；烙饼"},
    "糕": {"pinyin": "gāo", "meaning": "糕点；蛋糕"},
    "糖": {"pinyin": "táng", "meaning": "糖；糖果"},
    "果": {"pinyin": "guǒ", "meaning": "水果；果实"},
    
    # 更多交通词汇
    "路": {"pinyin": "lù", "meaning": "道路；路径"},
    "街": {"pinyin": "jiē", "meaning": "街道；大街"},
    "道": {"pinyin": "dào", "meaning": "道路；道理"},
    "桥": {"pinyin": "qiáo", "meaning": "桥；大桥"},
    "站": {"pinyin": "zhàn", "meaning": "车站；站台"},
    "票": {"pinyin": "piào", "meaning": "票；车票"},
    "钱": {"pinyin": "qián", "meaning": "钱；金钱"},
    "元": {"pinyin": "yuán", "meaning": "元；人民币"},
    "角": {"pinyin": "jiǎo", "meaning": "角；一角"},
    "分": {"pinyin": "fēn", "meaning": "分；一分"},
    
    # 更多天气词汇
    "天": {"pinyin": "tiān", "meaning": "天；天空"},
    "气": {"pinyin": "qì", "meaning": "天气；空气"},
    "候": {"pinyin": "hòu", "meaning": "气候；时候"},
    "温": {"pinyin": "wēn", "meaning": "温度；温暖"},
    "度": {"pinyin": "dù", "meaning": "度数；温度"},
    "湿": {"pinyin": "shī", "meaning": "湿润；潮湿"},
    "干": {"pinyin": "gān", "meaning": "干燥；干净"},
    "燥": {"pinyin": "zào", "meaning": "干燥；急躁"},
    "润": {"pinyin": "rùn", "meaning": "湿润；润泽"},
    "爽": {"pinyin": "shuǎng", "meaning": "爽快；凉爽"},
}

def batch_update_characters_5():
    """第五批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_5_CHARACTERS.items():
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
    print("开始第五批批量更新一级汉字数据...")
    success = batch_update_characters_5()
    if success:
        print("第五批批量更新完成！")
    else:
        print("第五批批量更新失败！")
