#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第二十三批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第二十三批常用汉字数据
BATCH_23_CHARACTERS = {
    # 更多基础汉字
    "容": {"pinyin": "róng", "meaning": "笑容；容易"},
    "易": {"pinyin": "yì", "meaning": "容易；简易"},
    "难": {"pinyin": "nán", "meaning": "困难；难题"},
    "困": {"pinyin": "kùn", "meaning": "困难；困倦"},
    "苦": {"pinyin": "kǔ", "meaning": "困苦；苦难"},
    "甜": {"pinyin": "tián", "meaning": "甜美；甜蜜"},
    "美": {"pinyin": "měi", "meaning": "甜美；美丽"},
    "丽": {"pinyin": "lì", "meaning": "美丽；华丽"},
    "华": {"pinyin": "huá", "meaning": "华丽；中华"},
    "丑": {"pinyin": "chǒu", "meaning": "美丑；丑陋"},
    
    # 更多形容词
    "陋": {"pinyin": "lòu", "meaning": "丑陋；简陋"},
    "简": {"pinyin": "jiǎn", "meaning": "简陋；简单"},
    "单": {"pinyin": "dān", "meaning": "简单；单独"},
    "复": {"pinyin": "fù", "meaning": "复杂；重复"},
    "杂": {"pinyin": "zá", "meaning": "复杂；杂乱"},
    "乱": {"pinyin": "luàn", "meaning": "杂乱；混乱"},
    "整": {"pinyin": "zhěng", "meaning": "整齐；整理"},
    "齐": {"pinyin": "qí", "meaning": "整齐；齐全"},
    "净": {"pinyin": "jìng", "meaning": "干净；洁净"},
    "脏": {"pinyin": "zāng", "meaning": "脏乱；肮脏"},
    
    # 更多清洁词汇
    "洁": {"pinyin": "jié", "meaning": "洁净；清洁"},
    "清": {"pinyin": "qīng", "meaning": "清洁；清楚"},
    "浊": {"pinyin": "zhuó", "meaning": "清浊；浑浊"},
    "浑": {"pinyin": "hún", "meaning": "浑浊；浑身"},
    "澄": {"pinyin": "chéng", "meaning": "澄清；澄澈"},
    "澈": {"pinyin": "chè", "meaning": "澄澈；清澈"},
    "透": {"pinyin": "tòu", "meaning": "透明；透气"},
    "明": {"pinyin": "míng", "meaning": "透明；明亮"},
    "暗": {"pinyin": "àn", "meaning": "明暗；黑暗"},
    "昏": {"pinyin": "hūn", "meaning": "昏暗；昏迷"},
    
    # 更多光线词汇
    "迷": {"pinyin": "mí", "meaning": "昏迷；迷路"},
    "醒": {"pinyin": "xǐng", "meaning": "清醒；醒来"},
    "睡": {"pinyin": "shuì", "meaning": "睡觉；睡眠"},
    "眠": {"pinyin": "mián", "meaning": "睡眠；冬眠"},
    "梦": {"pinyin": "mèng", "meaning": "做梦；梦想"},
    "想": {"pinyin": "xiǎng", "meaning": "梦想；思想"},
    "思": {"pinyin": "sī", "meaning": "思想；思考"},
    "考": {"pinyin": "kǎo", "meaning": "思考；考试"},
    "虑": {"pinyin": "lǜ", "meaning": "考虑；思虑"},
    "忧": {"pinyin": "yōu", "meaning": "忧虑；担忧"},
    
    # 更多忧虑词汇
    "愁": {"pinyin": "chóu", "meaning": "忧愁；发愁"},
    "烦": {"pinyin": "fán", "meaning": "烦恼；麻烦"},
    "恼": {"pinyin": "nǎo", "meaning": "烦恼；恼怒"},
    "怒": {"pinyin": "nù", "meaning": "恼怒；愤怒"},
    "愤": {"pinyin": "fèn", "meaning": "愤怒；愤慨"},
    "慨": {"pinyin": "kǎi", "meaning": "愤慨；感慨"},
    "叹": {"pinyin": "tàn", "meaning": "感叹；叹气"},
    "息": {"pinyin": "xī", "meaning": "叹息；休息"},
    "休": {"pinyin": "xiū", "meaning": "休息；休假"},
    "假": {"pinyin": "jià", "meaning": "休假；假期"},
    
    # 更多假期词汇
    "期": {"pinyin": "qī", "meaning": "假期；期待"},
    "待": {"pinyin": "dài", "meaning": "期待；等待"},
    "盼": {"pinyin": "pàn", "meaning": "盼望；期盼"},
    "望": {"pinyin": "wàng", "meaning": "盼望；希望"},
    "希": {"pinyin": "xī", "meaning": "希望；稀少"},
    "求": {"pinyin": "qiú", "meaning": "要求；请求"},
    "请": {"pinyin": "qǐng", "meaning": "请求；请客"},
    "客": {"pinyin": "kè", "meaning": "请客；客人"},
    "宾": {"pinyin": "bīn", "meaning": "宾客；宾馆"},
    "馆": {"pinyin": "guǎn", "meaning": "宾馆；图书馆"},
    
    # 更多场所词汇
    "店": {"pinyin": "diàn", "meaning": "商店；店铺"},
    "铺": {"pinyin": "pù", "meaning": "店铺；铺子"},
    "摊": {"pinyin": "tān", "meaning": "摊位；地摊"},
    "位": {"pinyin": "wèi", "meaning": "摊位；位置"},
    "柜": {"pinyin": "guì", "meaning": "柜台；柜子"},
    "台": {"pinyin": "tái", "meaning": "柜台；舞台"},
    "货": {"pinyin": "huò", "meaning": "货物；商品"},
    "品": {"pinyin": "pǐn", "meaning": "商品；品质"},
    "物": {"pinyin": "wù", "meaning": "货物；事物"},
    "件": {"pinyin": "jiàn", "meaning": "物件；一件"},
    
    # 更多商品词汇
    "样": {"pinyin": "yàng", "meaning": "样品；样子"},
    "式": {"pinyin": "shì", "meaning": "样式；方式"},
    "型": {"pinyin": "xíng", "meaning": "样型；类型"},
    "类": {"pinyin": "lèi", "meaning": "类型；种类"},
    "种": {"pinyin": "zhǒng", "meaning": "种类；种子"},
    "牌": {"pinyin": "pái", "meaning": "品牌；牌子"},
    "号": {"pinyin": "hào", "meaning": "牌号；号码"},
    "码": {"pinyin": "mǎ", "meaning": "号码；密码"},
    "价": {"pinyin": "jià", "meaning": "价格；价钱"},
    "钱": {"pinyin": "qián", "meaning": "价钱；金钱"},
    
    # 更多金钱词汇
    "币": {"pinyin": "bì", "meaning": "货币；钱币"},
    "元": {"pinyin": "yuán", "meaning": "元钱；公元"},
    "角": {"pinyin": "jiǎo", "meaning": "角钱；三角"},
    "分": {"pinyin": "fēn", "meaning": "分钱；分开"},
    "厘": {"pinyin": "lí", "meaning": "厘米；分厘"},
    "毫": {"pinyin": "háo", "meaning": "毫米；毫升"},
    "升": {"pinyin": "shēng", "meaning": "毫升；上升"},
    "降": {"pinyin": "jiàng", "meaning": "上升；下降"},
    "涨": {"pinyin": "zhǎng", "meaning": "涨价；涨潮"},
    "跌": {"pinyin": "diē", "meaning": "跌价；跌倒"},
    
    # 更多涨跌词汇
    "落": {"pinyin": "luò", "meaning": "跌落；落下"},
    "掉": {"pinyin": "diào", "meaning": "掉落；掉队"},
    "丢": {"pinyin": "diū", "meaning": "丢失；丢掉"},
    "失": {"pinyin": "shī", "meaning": "丢失；失去"},
    "去": {"pinyin": "qù", "meaning": "失去；去年"},
    "来": {"pinyin": "lái", "meaning": "来去；来到"},
    "到": {"pinyin": "dào", "meaning": "来到；到达"},
    "达": {"pinyin": "dá", "meaning": "到达；表达"},
    "抵": {"pinyin": "dǐ", "meaning": "抵达；抵抗"},
    "临": {"pinyin": "lín", "meaning": "来临；临时"},
    
    # 更多时间词汇
    "时": {"pinyin": "shí", "meaning": "临时；时间"},
    "刻": {"pinyin": "kè", "meaning": "时刻；刻苦"},
    "分": {"pinyin": "fēn", "meaning": "分钟；分开"},
    "秒": {"pinyin": "miǎo", "meaning": "秒钟；秒杀"},
    "瞬": {"pinyin": "shùn", "meaning": "瞬间；一瞬"},
    "间": {"pinyin": "jiān", "meaning": "瞬间；中间"},
    "暂": {"pinyin": "zàn", "meaning": "暂时；暂停"},
    "停": {"pinyin": "tíng", "meaning": "暂停；停车"},
    "续": {"pinyin": "xù", "meaning": "继续；连续"},
    "继": {"pinyin": "jì", "meaning": "继续；继承"},
    
    # 更多继续词汇
    "承": {"pinyin": "chéng", "meaning": "继承；承担"},
    "接": {"pinyin": "jiē", "meaning": "接续；接受"},
    "连": {"pinyin": "lián", "meaning": "连续；连接"},
    "断": {"pinyin": "duàn", "meaning": "连断；断开"},
    "裂": {"pinyin": "liè", "meaning": "断裂；裂开"},
    "破": {"pinyin": "pò", "meaning": "破裂；破坏"},
    "坏": {"pinyin": "huài", "meaning": "破坏；坏人"},
    "毁": {"pinyin": "huǐ", "meaning": "毁坏；毁灭"},
    "灭": {"pinyin": "miè", "meaning": "毁灭；消灭"},
    "消": {"pinyin": "xiāo", "meaning": "消灭；消失"},
    
    # 更多消失词汇
    "失": {"pinyin": "shī", "meaning": "消失；失去"},
    "逝": {"pinyin": "shì", "meaning": "逝去；逝世"},
    "世": {"pinyin": "shì", "meaning": "逝世；世界"},
    "亡": {"pinyin": "wáng", "meaning": "死亡；亡国"},
    "死": {"pinyin": "sǐ", "meaning": "死亡；死人"},
    "生": {"pinyin": "shēng", "meaning": "生死；生活"},
    "活": {"pinyin": "huó", "meaning": "生活；活动"},
    "存": {"pinyin": "cún", "meaning": "生存；存在"},
    "在": {"pinyin": "zài", "meaning": "存在；在家"},
    "有": {"pinyin": "yǒu", "meaning": "存有；有无"},
    
    # 更多存在词汇
    "无": {"pinyin": "wú", "meaning": "有无；无人"},
    "空": {"pinyin": "kōng", "meaning": "空无；天空"},
    "虚": {"pinyin": "xū", "meaning": "空虚；虚假"},
    "实": {"pinyin": "shí", "meaning": "虚实；真实"},
    "真": {"pinyin": "zhēn", "meaning": "真实；真的"},
    "假": {"pinyin": "jiǎ", "meaning": "真假；假的"},
    "正": {"pinyin": "zhèng", "meaning": "正确；正面"},
    "误": {"pinyin": "wù", "meaning": "错误；误会"},
    "错": {"pinyin": "cuò", "meaning": "错误；错过"},
    "对": {"pinyin": "duì", "meaning": "对错；对待"},
}

def batch_update_characters_23():
    """第二十三批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_23_CHARACTERS.items():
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
    print("开始第二十三批批量更新一级汉字数据...")
    success = batch_update_characters_23()
    if success:
        print("第二十三批批量更新完成！")
    else:
        print("第二十三批批量更新失败！")
