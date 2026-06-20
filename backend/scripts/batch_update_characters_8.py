#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第八批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第八批常用汉字数据
BATCH_8_CHARACTERS = {
    # 更多基础汉字
    "说": {"pinyin": "shuō", "meaning": "说话；讲述"},
    "话": {"pinyin": "huà", "meaning": "话语；说话"},
    "讲": {"pinyin": "jiǎng", "meaning": "讲述；讲话"},
    "述": {"pinyin": "shù", "meaning": "叙述；描述"},
    "告": {"pinyin": "gào", "meaning": "告诉；报告"},
    "诉": {"pinyin": "sù", "meaning": "告诉；诉说"},
    "报": {"pinyin": "bào", "meaning": "报告；报纸"},
    "答": {"pinyin": "dá", "meaning": "回答；答案"},
    "问": {"pinyin": "wèn", "meaning": "问题；询问"},
    "询": {"pinyin": "xún", "meaning": "询问；咨询"},
    
    # 更多动词
    "听": {"pinyin": "tīng", "meaning": "听见；倾听"},
    "见": {"pinyin": "jiàn", "meaning": "看见；见面"},
    "观": {"pinyin": "guān", "meaning": "观看；观察"},
    "察": {"pinyin": "chá", "meaning": "观察；检查"},
    "检": {"pinyin": "jiǎn", "meaning": "检查；检验"},
    "验": {"pinyin": "yàn", "meaning": "检验；试验"},
    "试": {"pinyin": "shì", "meaning": "试验；尝试"},
    "尝": {"pinyin": "cháng", "meaning": "尝试；品尝"},
    "品": {"pinyin": "pǐn", "meaning": "品尝；品质"},
    "味": {"pinyin": "wèi", "meaning": "味道；品味"},
    
    # 更多形容词
    "真": {"pinyin": "zhēn", "meaning": "真的；真实"},
    "假": {"pinyin": "jiǎ", "meaning": "假的；虚假"},
    "实": {"pinyin": "shí", "meaning": "真实；实际"},
    "虚": {"pinyin": "xū", "meaning": "虚假；空虚"},
    "空": {"pinyin": "kōng", "meaning": "空的；天空"},
    "满": {"pinyin": "mǎn", "meaning": "满的；充满"},
    "充": {"pinyin": "chōng", "meaning": "充满；充足"},
    "足": {"pinyin": "zú", "meaning": "足够；满足"},
    "够": {"pinyin": "gòu", "meaning": "足够；够用"},
    "缺": {"pinyin": "quē", "meaning": "缺少；缺乏"},
    
    # 更多数量词汇
    "全": {"pinyin": "quán", "meaning": "全部；完全"},
    "部": {"pinyin": "bù", "meaning": "部分；全部"},
    "分": {"pinyin": "fēn", "meaning": "部分；分开"},
    "半": {"pinyin": "bàn", "meaning": "一半；半个"},
    "整": {"pinyin": "zhěng", "meaning": "整个；整齐"},
    "零": {"pinyin": "líng", "meaning": "零；零散"},
    "单": {"pinyin": "dān", "meaning": "单个；单独"},
    "双": {"pinyin": "shuāng", "meaning": "双；一双"},
    "对": {"pinyin": "duì", "meaning": "一对；正确"},
    "错": {"pinyin": "cuò", "meaning": "错误；不对"},
    
    # 更多时间词汇
    "早": {"pinyin": "zǎo", "meaning": "早的；早晨"},
    "晚": {"pinyin": "wǎn", "meaning": "晚的；晚上"},
    "迟": {"pinyin": "chí", "meaning": "迟到；迟缓"},
    "急": {"pinyin": "jí", "meaning": "着急；紧急"},
    "忙": {"pinyin": "máng", "meaning": "忙碌；繁忙"},
    "闲": {"pinyin": "xián", "meaning": "空闲；悠闲"},
    "久": {"pinyin": "jiǔ", "meaning": "很久；长久"},
    "短": {"pinyin": "duǎn", "meaning": "短的；短暂"},
    "长": {"pinyin": "cháng", "meaning": "长的；长久"},
    "永": {"pinyin": "yǒng", "meaning": "永远；永久"},
    
    # 更多情感词汇
    "爱": {"pinyin": "ài", "meaning": "爱；喜爱"},
    "恨": {"pinyin": "hèn", "meaning": "恨；讨厌"},
    "喜": {"pinyin": "xǐ", "meaning": "喜欢；高兴"},
    "怒": {"pinyin": "nù", "meaning": "愤怒；生气"},
    "哀": {"pinyin": "āi", "meaning": "悲哀；哀伤"},
    "乐": {"pinyin": "lè", "meaning": "快乐；音乐"},
    "悲": {"pinyin": "bēi", "meaning": "悲伤；悲哀"},
    "伤": {"pinyin": "shāng", "meaning": "伤心；受伤"},
    "痛": {"pinyin": "tòng", "meaning": "疼痛；痛苦"},
    "苦": {"pinyin": "kǔ", "meaning": "痛苦；苦味"},
    
    # 更多学习词汇
    "课": {"pinyin": "kè", "meaning": "课程；上课"},
    "程": {"pinyin": "chéng", "meaning": "课程；程度"},
    "度": {"pinyin": "dù", "meaning": "程度；度数"},
    "级": {"pinyin": "jí", "meaning": "年级；等级"},
    "等": {"pinyin": "děng", "meaning": "等级；等待"},
    "待": {"pinyin": "dài", "meaning": "等待；对待"},
    "考": {"pinyin": "kǎo", "meaning": "考试；考虑"},
    "虑": {"pinyin": "lǜ", "meaning": "考虑；思虑"},
    "思": {"pinyin": "sī", "meaning": "思考；思想"},
    "想": {"pinyin": "xiǎng", "meaning": "想；思考"},
    
    # 更多工作词汇
    "工": {"pinyin": "gōng", "meaning": "工作；工人"},
    "作": {"pinyin": "zuò", "meaning": "工作；制作"},
    "制": {"pinyin": "zhì", "meaning": "制作；制度"},
    "造": {"pinyin": "zào", "meaning": "制造；建造"},
    "产": {"pinyin": "chǎn", "meaning": "生产；产品"},
    "生": {"pinyin": "shēng", "meaning": "生产；生活"},
    "活": {"pinyin": "huó", "meaning": "生活；活动"},
    "动": {"pinyin": "dòng", "meaning": "活动；运动"},
    "运": {"pinyin": "yùn", "meaning": "运动；运输"},
    "行": {"pinyin": "xíng", "meaning": "行走；进行"},
    
    # 更多生活词汇
    "住": {"pinyin": "zhù", "meaning": "居住；住宿"},
    "居": {"pinyin": "jū", "meaning": "居住；居民"},
    "民": {"pinyin": "mín", "meaning": "人民；民众"},
    "众": {"pinyin": "zhòng", "meaning": "众人；大众"},
    "群": {"pinyin": "qún", "meaning": "群体；群众"},
    "体": {"pinyin": "tǐ", "meaning": "身体；群体"},
    "身": {"pinyin": "shēn", "meaning": "身体；自身"},
    "心": {"pinyin": "xīn", "meaning": "心；心情"},
    "情": {"pinyin": "qíng", "meaning": "心情；感情"},
    "感": {"pinyin": "gǎn", "meaning": "感情；感觉"},
    
    # 更多关系词汇
    "父": {"pinyin": "fù", "meaning": "父亲；爸爸"},
    "母": {"pinyin": "mǔ", "meaning": "母亲；妈妈"},
    "子": {"pinyin": "zǐ", "meaning": "儿子；孩子"},
    "女": {"pinyin": "nǚ", "meaning": "女儿；女性"},
    "男": {"pinyin": "nán", "meaning": "男性；男孩"},
    "孩": {"pinyin": "hái", "meaning": "孩子；小孩"},
    "童": {"pinyin": "tóng", "meaning": "儿童；童年"},
    "年": {"pinyin": "nián", "meaning": "年；年龄"},
    "龄": {"pinyin": "líng", "meaning": "年龄；岁数"},
    "岁": {"pinyin": "suì", "meaning": "岁；年岁"},
    
    # 更多物品词汇
    "衣": {"pinyin": "yī", "meaning": "衣服；穿衣"},
    "服": {"pinyin": "fú", "meaning": "衣服；服务"},
    "穿": {"pinyin": "chuān", "meaning": "穿衣；穿过"},
    "戴": {"pinyin": "dài", "meaning": "戴帽；佩戴"},
    "帽": {"pinyin": "mào", "meaning": "帽子；戴帽"},
    "鞋": {"pinyin": "xié", "meaning": "鞋子；穿鞋"},
    "袜": {"pinyin": "wà", "meaning": "袜子；穿袜"},
    "裤": {"pinyin": "kù", "meaning": "裤子；穿裤"},
    "裙": {"pinyin": "qún", "meaning": "裙子；穿裙"},
    "袋": {"pinyin": "dài", "meaning": "袋子；口袋"},
    
    # 更多食物词汇
    "肉": {"pinyin": "ròu", "meaning": "肉类；肉食"},
    "蛋": {"pinyin": "dàn", "meaning": "鸡蛋；蛋类"},
    "奶": {"pinyin": "nǎi", "meaning": "牛奶；奶制品"},
    "油": {"pinyin": "yóu", "meaning": "油；食用油"},
    "盐": {"pinyin": "yán", "meaning": "盐；食盐"},
    "醋": {"pinyin": "cù", "meaning": "醋；食醋"},
    "酱": {"pinyin": "jiàng", "meaning": "酱；调料"},
    "料": {"pinyin": "liào", "meaning": "调料；材料"},
    "材": {"pinyin": "cái", "meaning": "材料；食材"},
    "食": {"pinyin": "shí", "meaning": "食物；吃食"},
    
    # 更多工具词汇
    "刀": {"pinyin": "dāo", "meaning": "刀子；切刀"},
    "叉": {"pinyin": "chā", "meaning": "叉子；餐叉"},
    "勺": {"pinyin": "sháo", "meaning": "勺子；汤勺"},
    "碗": {"pinyin": "wǎn", "meaning": "碗；饭碗"},
    "盘": {"pinyin": "pán", "meaning": "盘子；餐盘"},
    "杯": {"pinyin": "bēi", "meaning": "杯子；水杯"},
    "壶": {"pinyin": "hú", "meaning": "茶壶；水壶"},
    "锅": {"pinyin": "guō", "meaning": "锅子；炒锅"},
    "瓶": {"pinyin": "píng", "meaning": "瓶子；水瓶"},
    "罐": {"pinyin": "guàn", "meaning": "罐子；罐头"},
}

def batch_update_characters_8():
    """第八批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_8_CHARACTERS.items():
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
    print("开始第八批批量更新一级汉字数据...")
    success = batch_update_characters_8()
    if success:
        print("第八批批量更新完成！")
    else:
        print("第八批批量更新失败！")
