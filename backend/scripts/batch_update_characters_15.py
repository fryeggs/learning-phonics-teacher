#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十五批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第十五批常用汉字数据
BATCH_15_CHARACTERS = {
    # 更多基础汉字
    "信": {"pinyin": "xìn", "meaning": "信息；相信"},
    "息": {"pinyin": "xī", "meaning": "信息；休息"},
    "消": {"pinyin": "xiāo", "meaning": "消息；消失"},
    "传": {"pinyin": "chuán", "meaning": "传播；传递"},
    "播": {"pinyin": "bō", "meaning": "传播；播种"},
    "递": {"pinyin": "dì", "meaning": "传递；递给"},
    "送": {"pinyin": "sòng", "meaning": "传送；赠送"},
    "达": {"pinyin": "dá", "meaning": "到达；表达"},
    "表": {"pinyin": "biǎo", "meaning": "表达；手表"},
    "示": {"pinyin": "shì", "meaning": "表示；显示"},
    
    # 更多动词
    "显": {"pinyin": "xiǎn", "meaning": "显示；明显"},
    "露": {"pinyin": "lù", "meaning": "显露；露水"},
    "现": {"pinyin": "xiàn", "meaning": "出现；现在"},
    "出": {"pinyin": "chū", "meaning": "出现；出来"},
    "隐": {"pinyin": "yǐn", "meaning": "隐藏；隐瞒"},
    "藏": {"pinyin": "cáng", "meaning": "隐藏；收藏"},
    "瞒": {"pinyin": "mán", "meaning": "隐瞒；欺瞒"},
    "欺": {"pinyin": "qī", "meaning": "欺骗；欺负"},
    "骗": {"pinyin": "piàn", "meaning": "欺骗；骗人"},
    "诚": {"pinyin": "chéng", "meaning": "诚实；真诚"},
    
    # 更多形容词
    "实": {"pinyin": "shí", "meaning": "诚实；真实"},
    "真": {"pinyin": "zhēn", "meaning": "真实；真的"},
    "假": {"pinyin": "jiǎ", "meaning": "假的；虚假"},
    "虚": {"pinyin": "xū", "meaning": "虚假；空虚"},
    "空": {"pinyin": "kōng", "meaning": "空虚；天空"},
    "满": {"pinyin": "mǎn", "meaning": "满足；充满"},
    "足": {"pinyin": "zú", "meaning": "满足；足够"},
    "够": {"pinyin": "gòu", "meaning": "足够；够用"},
    "缺": {"pinyin": "quē", "meaning": "缺少；缺乏"},
    "乏": {"pinyin": "fá", "meaning": "缺乏；疲乏"},
    
    # 更多情感词汇
    "情": {"pinyin": "qíng", "meaning": "感情；情况"},
    "感": {"pinyin": "gǎn", "meaning": "感情；感觉"},
    "受": {"pinyin": "shòu", "meaning": "感受；接受"},
    "触": {"pinyin": "chù", "meaning": "感触；触摸"},
    "动": {"pinyin": "dòng", "meaning": "感动；运动"},
    "激": {"pinyin": "jī", "meaning": "激动；激励"},
    "励": {"pinyin": "lì", "meaning": "激励；鼓励"},
    "鼓": {"pinyin": "gǔ", "meaning": "鼓励；打鼓"},
    "安": {"pinyin": "ān", "meaning": "安慰；安全"},
    "慰": {"pinyin": "wèi", "meaning": "安慰；慰问"},
    
    # 更多思维词汇
    "思": {"pinyin": "sī", "meaning": "思考；思想"},
    "考": {"pinyin": "kǎo", "meaning": "思考；考试"},
    "虑": {"pinyin": "lǜ", "meaning": "考虑；思虑"},
    "想": {"pinyin": "xiǎng", "meaning": "思想；想念"},
    "念": {"pinyin": "niàn", "meaning": "想念；念书"},
    "忆": {"pinyin": "yì", "meaning": "回忆；记忆"},
    "记": {"pinyin": "jì", "meaning": "记忆；记录"},
    "忘": {"pinyin": "wàng", "meaning": "忘记；遗忘"},
    "遗": {"pinyin": "yí", "meaning": "遗忘；遗失"},
    "失": {"pinyin": "shī", "meaning": "遗失；失去"},
    
    # 更多学习词汇
    "习": {"pinyin": "xí", "meaning": "学习；习惯"},
    "惯": {"pinyin": "guàn", "meaning": "习惯；惯例"},
    "例": {"pinyin": "lì", "meaning": "惯例；例子"},
    "练": {"pinyin": "liàn", "meaning": "练习；训练"},
    "训": {"pinyin": "xùn", "meaning": "训练；教训"},
    "教": {"pinyin": "jiāo", "meaning": "教训；教学"},
    "导": {"pinyin": "dǎo", "meaning": "指导；导师"},
    "指": {"pinyin": "zhǐ", "meaning": "指导；手指"},
    "引": {"pinyin": "yǐn", "meaning": "引导；引起"},
    "领": {"pinyin": "lǐng", "meaning": "引领；领导"},
    
    # 更多工作词汇
    "职": {"pinyin": "zhí", "meaning": "职业；职务"},
    "业": {"pinyin": "yè", "meaning": "职业；事业"},
    "务": {"pinyin": "wù", "meaning": "职务；事务"},
    "岗": {"pinyin": "gǎng", "meaning": "岗位；站岗"},
    "位": {"pinyin": "wèi", "meaning": "岗位；位置"},
    "责": {"pinyin": "zé", "meaning": "责任；负责"},
    "任": {"pinyin": "rèn", "meaning": "责任；担任"},
    "担": {"pinyin": "dān", "meaning": "担任；担心"},
    "负": {"pinyin": "fù", "meaning": "负责；负担"},
    "承": {"pinyin": "chéng", "meaning": "承担；承认"},
    
    # 更多技能词汇
    "技": {"pinyin": "jì", "meaning": "技能；技术"},
    "能": {"pinyin": "néng", "meaning": "技能；能够"},
    "力": {"pinyin": "lì", "meaning": "能力；力量"},
    "才": {"pinyin": "cái", "meaning": "才能；刚才"},
    "华": {"pinyin": "huá", "meaning": "才华；中华"},
    "智": {"pinyin": "zhì", "meaning": "智慧；智力"},
    "慧": {"pinyin": "huì", "meaning": "智慧；聪慧"},
    "聪": {"pinyin": "cōng", "meaning": "聪明；聪慧"},
    "明": {"pinyin": "míng", "meaning": "聪明；明亮"},
    "巧": {"pinyin": "qiǎo", "meaning": "巧妙；技巧"},
    
    # 更多品质词汇
    "品": {"pinyin": "pǐn", "meaning": "品质；品尝"},
    "质": {"pinyin": "zhì", "meaning": "品质；物质"},
    "德": {"pinyin": "dé", "meaning": "品德；道德"},
    "道": {"pinyin": "dào", "meaning": "道德；道路"},
    "善": {"pinyin": "shàn", "meaning": "善良；善于"},
    "良": {"pinyin": "liáng", "meaning": "善良；良好"},
    "恶": {"pinyin": "è", "meaning": "恶劣；邪恶"},
    "坏": {"pinyin": "huài", "meaning": "坏人；损坏"},
    "正": {"pinyin": "zhèng", "meaning": "正直；正确"},
    "直": {"pinyin": "zhí", "meaning": "正直；直线"},
    
    # 更多健康词汇
    "健": {"pinyin": "jiàn", "meaning": "健康；健壮"},
    "康": {"pinyin": "kāng", "meaning": "健康；安康"},
    "壮": {"pinyin": "zhuàng", "meaning": "健壮；强壮"},
    "强": {"pinyin": "qiáng", "meaning": "强壮；强大"},
    "弱": {"pinyin": "ruò", "meaning": "弱小；虚弱"},
    "病": {"pinyin": "bìng", "meaning": "生病；疾病"},
    "疾": {"pinyin": "jí", "meaning": "疾病；急速"},
    "症": {"pinyin": "zhèng", "meaning": "症状；病症"},
    "状": {"pinyin": "zhuàng", "meaning": "症状；状态"},
    "态": {"pinyin": "tài", "meaning": "状态；态度"},
    
    # 更多运动词汇
    "运": {"pinyin": "yùn", "meaning": "运动；运输"},
    "动": {"pinyin": "dòng", "meaning": "运动；活动"},
    "锻": {"pinyin": "duàn", "meaning": "锻炼；锻造"},
    "炼": {"pinyin": "liàn", "meaning": "锻炼；炼钢"},
    "练": {"pinyin": "liàn", "meaning": "练习；训练"},
    "操": {"pinyin": "cāo", "meaning": "体操；操作"},
    "作": {"pinyin": "zuò", "meaning": "操作；工作"},
    "活": {"pinyin": "huó", "meaning": "活动；生活"},
    "跃": {"pinyin": "yuè", "meaning": "跳跃；活跃"},
    "蹦": {"pinyin": "bèng", "meaning": "蹦跳；活蹦"},
    
    # 更多娱乐词汇
    "娱": {"pinyin": "yú", "meaning": "娱乐；娱乐"},
    "乐": {"pinyin": "lè", "meaning": "娱乐；快乐"},
    "趣": {"pinyin": "qù", "meaning": "有趣；兴趣"},
    "味": {"pinyin": "wèi", "meaning": "趣味；味道"},
    "兴": {"pinyin": "xìng", "meaning": "兴趣；高兴"},
    "致": {"pinyin": "zhì", "meaning": "兴致；致意"},
    "劲": {"pinyin": "jìn", "meaning": "干劲；力劲"},
    "精": {"pinyin": "jīng", "meaning": "精神；精力"},
    "神": {"pinyin": "shén", "meaning": "精神；神仙"},
    "爽": {"pinyin": "shuǎng", "meaning": "爽快；凉爽"},
    
    # 更多社交词汇
    "社": {"pinyin": "shè", "meaning": "社交；社会"},
    "交": {"pinyin": "jiāo", "meaning": "社交；交流"},
    "流": {"pinyin": "liú", "meaning": "交流；流水"},
    "通": {"pinyin": "tōng", "meaning": "沟通；通过"},
    "沟": {"pinyin": "gōu", "meaning": "沟通；水沟"},
    "联": {"pinyin": "lián", "meaning": "联系；联合"},
    "系": {"pinyin": "xì", "meaning": "联系；系统"},
    "络": {"pinyin": "luò", "meaning": "网络；联络"},
    "网": {"pinyin": "wǎng", "meaning": "网络；渔网"},
    "际": {"pinyin": "jì", "meaning": "国际；交际"},
    
    # 更多礼貌词汇
    "礼": {"pinyin": "lǐ", "meaning": "礼貌；礼物"},
    "貌": {"pinyin": "mào", "meaning": "礼貌；相貌"},
    "相": {"pinyin": "xiāng", "meaning": "相貌；相互"},
    "互": {"pinyin": "hù", "meaning": "相互；互相"},
    "尊": {"pinyin": "zūn", "meaning": "尊重；尊敬"},
    "重": {"pinyin": "zhòng", "meaning": "尊重；重要"},
    "敬": {"pinyin": "jìng", "meaning": "尊敬；敬爱"},
    "爱": {"pinyin": "ài", "meaning": "敬爱；喜爱"},
    "谢": {"pinyin": "xiè", "meaning": "感谢；谢谢"},
    "恩": {"pinyin": "ēn", "meaning": "感恩；恩情"},
}

def batch_update_characters_15():
    """第十五批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_15_CHARACTERS.items():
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
    print("开始第十五批批量更新一级汉字数据...")
    success = batch_update_characters_15()
    if success:
        print("第十五批批量更新完成！")
    else:
        print("第十五批批量更新失败！")
