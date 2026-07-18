#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十九批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第十九批常用汉字数据
BATCH_19_CHARACTERS = {
    # 更多基础汉字
    "向": {"pinyin": "xiàng", "meaning": "方向；朝向"},
    "朝": {"pinyin": "cháo", "meaning": "朝向；早朝"},
    "背": {"pinyin": "bèi", "meaning": "背向；背部"},
    "面": {"pinyin": "miàn", "meaning": "面向；脸面"},
    "脸": {"pinyin": "liǎn", "meaning": "脸面；面孔"},
    "孔": {"pinyin": "kǒng", "meaning": "面孔；孔洞"},
    "洞": {"pinyin": "dòng", "meaning": "孔洞；山洞"},
    "穴": {"pinyin": "xué", "meaning": "洞穴；穴位"},
    "位": {"pinyin": "wèi", "meaning": "穴位；位置"},
    "置": {"pinyin": "zhì", "meaning": "位置；放置"},
    
    # 更多动词
    "放": {"pinyin": "fàng", "meaning": "放置；释放"},
    "释": {"pinyin": "shì", "meaning": "释放；解释"},
    "解": {"pinyin": "jiě", "meaning": "解释；解决"},
    "束": {"pinyin": "shù", "meaning": "束缚；一束"},
    "缚": {"pinyin": "fù", "meaning": "束缚；捆缚"},
    "捆": {"pinyin": "kǔn", "meaning": "捆缚；捆绑"},
    "绑": {"pinyin": "bǎng", "meaning": "捆绑；绑架"},
    "架": {"pinyin": "jià", "meaning": "绑架；架子"},
    "搭": {"pinyin": "dā", "meaning": "搭架；搭配"},
    "建": {"pinyin": "jiàn", "meaning": "搭建；建设"},
    
    # 更多建设词汇
    "设": {"pinyin": "shè", "meaning": "建设；设置"},
    "施": {"pinyin": "shī", "meaning": "施工；实施"},
    "工": {"pinyin": "gōng", "meaning": "施工；工作"},
    "程": {"pinyin": "chéng", "meaning": "工程；过程"},
    "过": {"pinyin": "guò", "meaning": "过程；经过"},
    "经": {"pinyin": "jīng", "meaning": "经过；经验"},
    "验": {"pinyin": "yàn", "meaning": "经验；试验"},
    "历": {"pinyin": "lì", "meaning": "经历；历史"},
    "遭": {"pinyin": "zāo", "meaning": "遭遇；遭受"},
    "遇": {"pinyin": "yù", "meaning": "遭遇；机遇"},
    
    # 更多遭遇词汇
    "受": {"pinyin": "shòu", "meaning": "遭受；接受"},
    "承": {"pinyin": "chéng", "meaning": "承受；承担"},
    "担": {"pinyin": "dān", "meaning": "承担；担心"},
    "负": {"pinyin": "fù", "meaning": "负担；负责"},
    "责": {"pinyin": "zé", "meaning": "负责；责任"},
    "任": {"pinyin": "rèn", "meaning": "责任；担任"},
    "务": {"pinyin": "wù", "meaning": "任务；事务"},
    "职": {"pinyin": "zhí", "meaning": "职务；职业"},
    "业": {"pinyin": "yè", "meaning": "职业；事业"},
    "岗": {"pinyin": "gǎng", "meaning": "岗位；站岗"},
    
    # 更多工作词汇
    "位": {"pinyin": "wèi", "meaning": "岗位；位置"},
    "班": {"pinyin": "bān", "meaning": "上班；班级"},
    "级": {"pinyin": "jí", "meaning": "班级；等级"},
    "组": {"pinyin": "zǔ", "meaning": "小组；组织"},
    "织": {"pinyin": "zhī", "meaning": "组织；编织"},
    "团": {"pinyin": "tuán", "meaning": "团体；团结"},
    "体": {"pinyin": "tǐ", "meaning": "团体；身体"},
    "队": {"pinyin": "duì", "meaning": "队伍；排队"},
    "伍": {"pinyin": "wǔ", "meaning": "队伍；五"},
    "群": {"pinyin": "qún", "meaning": "群体；一群"},
    
    # 更多集体词汇
    "集": {"pinyin": "jí", "meaning": "集体；收集"},
    "聚": {"pinyin": "jù", "meaning": "聚集；聚会"},
    "会": {"pinyin": "huì", "meaning": "聚会；会议"},
    "议": {"pinyin": "yì", "meaning": "会议；议论"},
    "论": {"pinyin": "lùn", "meaning": "议论；理论"},
    "谈": {"pinyin": "tán", "meaning": "谈论；谈话"},
    "话": {"pinyin": "huà", "meaning": "谈话；说话"},
    "说": {"pinyin": "shuō", "meaning": "说话；说明"},
    "明": {"pinyin": "míng", "meaning": "说明；明白"},
    "白": {"pinyin": "bái", "meaning": "明白；白色"},
    
    # 更多颜色词汇
    "色": {"pinyin": "sè", "meaning": "颜色；色彩"},
    "彩": {"pinyin": "cǎi", "meaning": "色彩；彩色"},
    "红": {"pinyin": "hóng", "meaning": "红色；红旗"},
    "绿": {"pinyin": "lǜ", "meaning": "绿色；绿叶"},
    "蓝": {"pinyin": "lán", "meaning": "蓝色；蓝天"},
    "黄": {"pinyin": "huáng", "meaning": "黄色；黄金"},
    "紫": {"pinyin": "zǐ", "meaning": "紫色；紫花"},
    "粉": {"pinyin": "fěn", "meaning": "粉色；面粉"},
    "橙": {"pinyin": "chéng", "meaning": "橙色；橙子"},
    "棕": {"pinyin": "zōng", "meaning": "棕色；棕榈"},
    
    # 更多自然词汇
    "榈": {"pinyin": "lǘ", "meaning": "棕榈；椰榈"},
    "椰": {"pinyin": "yē", "meaning": "椰子；椰树"},
    "桐": {"pinyin": "tóng", "meaning": "梧桐；桐树"},
    "梧": {"pinyin": "wú", "meaning": "梧桐；梧叶"},
    "叶": {"pinyin": "yè", "meaning": "梧叶；树叶"},
    "枝": {"pinyin": "zhī", "meaning": "树枝；枝条"},
    "条": {"pinyin": "tiáo", "meaning": "枝条；条件"},
    "干": {"pinyin": "gàn", "meaning": "树干；干燥"},
    "根": {"pinyin": "gēn", "meaning": "树根；根本"},
    "本": {"pinyin": "běn", "meaning": "根本；本来"},
    
    # 更多基本词汇
    "来": {"pinyin": "lái", "meaning": "本来；来到"},
    "去": {"pinyin": "qù", "meaning": "来去；去年"},
    "年": {"pinyin": "nián", "meaning": "去年；今年"},
    "今": {"pinyin": "jīn", "meaning": "今年；今天"},
    "昨": {"pinyin": "zuó", "meaning": "昨天；昨日"},
    "日": {"pinyin": "rì", "meaning": "昨日；日子"},
    "明": {"pinyin": "míng", "meaning": "明天；明日"},
    "后": {"pinyin": "hòu", "meaning": "以后；后面"},
    "前": {"pinyin": "qián", "meaning": "以前；前面"},
    "先": {"pinyin": "xiān", "meaning": "先前；首先"},
    
    # 更多时间词汇
    "首": {"pinyin": "shǒu", "meaning": "首先；首都"},
    "都": {"pinyin": "dū", "meaning": "首都；都市"},
    "市": {"pinyin": "shì", "meaning": "都市；市场"},
    "场": {"pinyin": "chǎng", "meaning": "市场；广场"},
    "广": {"pinyin": "guǎng", "meaning": "广场；广大"},
    "阔": {"pinyin": "kuò", "meaning": "广阔；宽阔"},
    "宽": {"pinyin": "kuān", "meaning": "宽阔；宽度"},
    "窄": {"pinyin": "zhǎi", "meaning": "宽窄；狭窄"},
    "狭": {"pinyin": "xiá", "meaning": "狭窄；狭小"},
    "小": {"pinyin": "xiǎo", "meaning": "狭小；小的"},
    
    # 更多大小词汇
    "大": {"pinyin": "dà", "meaning": "大小；大的"},
    "巨": {"pinyin": "jù", "meaning": "巨大；巨人"},
    "微": {"pinyin": "wēi", "meaning": "微小；微笑"},
    "细": {"pinyin": "xì", "meaning": "细小；细心"},
    "粗": {"pinyin": "cū", "meaning": "粗细；粗糙"},
    "糙": {"pinyin": "cāo", "meaning": "粗糙；糙米"},
    "米": {"pinyin": "mǐ", "meaning": "糙米；大米"},
    "麦": {"pinyin": "mài", "meaning": "小麦；麦子"},
    "豆": {"pinyin": "dòu", "meaning": "豆子；大豆"},
    "谷": {"pinyin": "gǔ", "meaning": "谷物；山谷"},
    
    # 更多食物词汇
    "物": {"pinyin": "wù", "meaning": "谷物；食物"},
    "食": {"pinyin": "shí", "meaning": "食物；吃食"},
    "粮": {"pinyin": "liáng", "meaning": "粮食；口粮"},
    "饭": {"pinyin": "fàn", "meaning": "米饭；吃饭"},
    "面": {"pinyin": "miàn", "meaning": "面条；面粉"},
    "粉": {"pinyin": "fěn", "meaning": "面粉；粉末"},
    "末": {"pinyin": "mò", "meaning": "粉末；末尾"},
    "尾": {"pinyin": "wěi", "meaning": "末尾；尾巴"},
    "巴": {"pinyin": "bā", "meaning": "尾巴；巴掌"},
    "掌": {"pinyin": "zhǎng", "meaning": "巴掌；手掌"},
    
    # 更多身体词汇
    "手": {"pinyin": "shǒu", "meaning": "手掌；双手"},
    "臂": {"pinyin": "bì", "meaning": "手臂；臂膀"},
    "膀": {"pinyin": "bǎng", "meaning": "臂膀；肩膀"},
    "肩": {"pinyin": "jiān", "meaning": "肩膀；肩负"},
    "负": {"pinyin": "fù", "meaning": "肩负；负担"},
    "背": {"pinyin": "bèi", "meaning": "背负；背部"},
    "腰": {"pinyin": "yāo", "meaning": "腰部；腰带"},
    "带": {"pinyin": "dài", "meaning": "腰带；带来"},
    "腿": {"pinyin": "tuǐ", "meaning": "腿部；大腿"},
    "脚": {"pinyin": "jiǎo", "meaning": "脚部；脚步"},
    
    # 更多步行词汇
    "步": {"pinyin": "bù", "meaning": "脚步；步行"},
    "行": {"pinyin": "xíng", "meaning": "步行；行走"},
    "走": {"pinyin": "zǒu", "meaning": "行走；走路"},
    "路": {"pinyin": "lù", "meaning": "走路；道路"},
    "道": {"pinyin": "dào", "meaning": "道路；知道"},
    "径": {"pinyin": "jìng", "meaning": "小径；路径"},
    "途": {"pinyin": "tú", "meaning": "途径；路途"},
    "程": {"pinyin": "chéng", "meaning": "路程；过程"},
    "距": {"pinyin": "jù", "meaning": "距离；相距"},
    "离": {"pinyin": "lí", "meaning": "距离；离开"},
}

def batch_update_characters_19():
    """第十九批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_19_CHARACTERS.items():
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
    print("开始第十九批批量更新一级汉字数据...")
    success = batch_update_characters_19()
    if success:
        print("第十九批批量更新完成！")
    else:
        print("第十九批批量更新失败！")
