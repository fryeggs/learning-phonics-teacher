#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第三十六批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第三十六批常用汉字数据（基于最新缺失列表）
BATCH_36_CHARACTERS = {
    # 基于缺失列表的汉字
    "驮": {"pinyin": "tuó", "meaning": "驮运；背负"},
    "纤": {"pinyin": "xiān", "meaning": "纤维；细小"},
    "驯": {"pinyin": "xùn", "meaning": "驯服；驯化"},
    "驰": {"pinyin": "chí", "meaning": "驰骋；奔驰"},
    "纫": {"pinyin": "rèn", "meaning": "纫线；缝纫"},
    "巡": {"pinyin": "xún", "meaning": "巡逻；巡视"},
    "玛": {"pinyin": "mǎ", "meaning": "玛瑙；宝石"},
    "吞": {"pinyin": "tūn", "meaning": "吞咽；吞食"},
    "违": {"pinyin": "wéi", "meaning": "违反；违背"},
    "址": {"pinyin": "zhǐ", "meaning": "地址；住址"},
    
    # 更多基础汉字
    "贡": {"pinyin": "gòng", "meaning": "贡献；进贡"},
    "坝": {"pinyin": "bà", "meaning": "堤坝；水坝"},
    "赤": {"pinyin": "chì", "meaning": "赤色；红色"},
    "孝": {"pinyin": "xiào", "meaning": "孝顺；孝敬"},
    "坎": {"pinyin": "kǎn", "meaning": "坎坷；土坑"},
    "均": {"pinyin": "jūn", "meaning": "均匀；平均"},
    "坟": {"pinyin": "fén", "meaning": "坟墓；坟地"},
    "坑": {"pinyin": "kēng", "meaning": "坑洞；陷坑"},
    "壳": {"pinyin": "ké", "meaning": "外壳；贝壳"},
    "劫": {"pinyin": "jié", "meaning": "劫难；抢劫"},
    
    # 植物类汉字
    "芙": {"pinyin": "fú", "meaning": "芙蓉；荷花"},
    "芜": {"pinyin": "wú", "meaning": "芜杂；荒芜"},
    "苇": {"pinyin": "wěi", "meaning": "芦苇；苇草"},
    "芹": {"pinyin": "qín", "meaning": "芹菜；水芹"},
    "芥": {"pinyin": "jiè", "meaning": "芥菜；芥末"},
    "芬": {"pinyin": "fēn", "meaning": "芬芳；香气"},
    "苍": {"pinyin": "cāng", "meaning": "苍老；苍天"},
    "芳": {"pinyin": "fāng", "meaning": "芳香；芳名"},
    "芦": {"pinyin": "lú", "meaning": "芦苇；芦荟"},
    "芯": {"pinyin": "xīn", "meaning": "芯片；花芯"},
    
    # 更多植物
    "克": {"pinyin": "kè", "meaning": "克服；克制"},
    "芭": {"pinyin": "bā", "meaning": "芭蕉；芭蕾"},
    "苏": {"pinyin": "sū", "meaning": "苏醒；江苏"},
    "杆": {"pinyin": "gǎn", "meaning": "杆子；旗杆"},
    "杠": {"pinyin": "gàng", "meaning": "杠杆；单杠"},
    "杜": {"pinyin": "dù", "meaning": "杜绝；杜鹃"},
    "杖": {"pinyin": "zhàng", "meaning": "拐杖；手杖"},
    "杉": {"pinyin": "shān", "meaning": "杉树；水杉"},
    "甫": {"pinyin": "fǔ", "meaning": "甫一；刚刚"},
    "匣": {"pinyin": "xiá", "meaning": "匣子；盒子"},
    
    # 时间类汉字
    "更": {"pinyin": "gēng", "meaning": "更新；更加"},
    "吾": {"pinyin": "wú", "meaning": "吾人；我们"},
    "两": {"pinyin": "liǎng", "meaning": "两个；两边"},
    "酉": {"pinyin": "yǒu", "meaning": "酉时；地支"},
    "歼": {"pinyin": "jiān", "meaning": "歼灭；消灭"},
    "轩": {"pinyin": "xuān", "meaning": "轩昂；车轩"},
    "卤": {"pinyin": "lǔ", "meaning": "卤水；盐卤"},
    "肖": {"pinyin": "xiào", "meaning": "肖像；相似"},
    "旱": {"pinyin": "hàn", "meaning": "旱灾；干旱"},
    "盯": {"pinyin": "dīng", "meaning": "盯着；注视"},
    
    # 声音类汉字
    "呈": {"pinyin": "chéng", "meaning": "呈现；呈报"},
    "吴": {"pinyin": "wú", "meaning": "吴国；姓氏"},
    "吱": {"pinyin": "zhī", "meaning": "吱声；响声"},
    "吠": {"pinyin": "fèi", "meaning": "吠叫；狗叫"},
    "呕": {"pinyin": "ǒu", "meaning": "呕吐；恶心"},
    "旷": {"pinyin": "kuàng", "meaning": "旷野；空旷"},
    "呀": {"pinyin": "ya", "meaning": "呀！；感叹"},
    "吨": {"pinyin": "dūn", "meaning": "吨位；重量"},
    "邮": {"pinyin": "yóu", "meaning": "邮件；邮局"},
    "呐": {"pinyin": "nà", "meaning": "呐喊；呼喊"},
    
    # 更多声音
    "吩": {"pinyin": "fēn", "meaning": "吩咐；嘱咐"},
    "呛": {"pinyin": "qiàng", "meaning": "呛水；呛咳"},
    "吻": {"pinyin": "wěn", "meaning": "吻别；亲吻"},
    "吹": {"pinyin": "chuī", "meaning": "吹风；吹奏"},
    "呜": {"pinyin": "wū", "meaning": "呜咽；呜呼"},
    "吭": {"pinyin": "kēng", "meaning": "吭声；出声"},
    "吧": {"pinyin": "ba", "meaning": "吧台；语气"},
    "邑": {"pinyin": "yì", "meaning": "邑人；城邑"},
    "吼": {"pinyin": "hǒu", "meaning": "吼叫；怒吼"},
    "囤": {"pinyin": "tún", "meaning": "囤积；储存"},
    
    # 动作类汉字
    "吮": {"pinyin": "shǔn", "meaning": "吮吸；吸吮"},
    "岖": {"pinyin": "qū", "meaning": "崎岖；不平"},
    "帐": {"pinyin": "zhàng", "meaning": "帐篷；账目"},
    "牡": {"pinyin": "mǔ", "meaning": "牡丹；雄性"},
    "秃": {"pinyin": "tū", "meaning": "秃头；光秃"},
    "秀": {"pinyin": "xiù", "meaning": "秀丽；优秀"},
    "私": {"pinyin": "sī", "meaning": "私人；私有"},
    "每": {"pinyin": "měi", "meaning": "每天；每个"},
    "佐": {"pinyin": "zuǒ", "meaning": "佐料；辅佐"},
    "佑": {"pinyin": "yòu", "meaning": "佑护；保佑"},
    
    # 人物类汉字
    "伸": {"pinyin": "shēn", "meaning": "伸展；伸手"},
    "佃": {"pinyin": "diàn", "meaning": "佃户；佃租"},
    "伶": {"pinyin": "líng", "meaning": "伶俐；聪明"},
    "佣": {"pinyin": "yōng", "meaning": "佣人；雇佣"},
    "皂": {"pinyin": "zào", "meaning": "肥皂；黑色"},
    "伺": {"pinyin": "sì", "meaning": "伺候；服侍"},
    "囱": {"pinyin": "cōng", "meaning": "烟囱；通风"},
    "余": {"pinyin": "yú", "meaning": "余下；剩余"},
    "妥": {"pinyin": "tuǒ", "meaning": "妥当；妥协"},
    "含": {"pinyin": "hán", "meaning": "含有；包含"},
    
    # 身体类汉字
    "邻": {"pinyin": "lín", "meaning": "邻居；相邻"},
    "肛": {"pinyin": "gāng", "meaning": "肛门；直肠"},
    "肚": {"pinyin": "dù", "meaning": "肚子；腹部"},
    "甸": {"pinyin": "diàn", "meaning": "甸子；草原"},
    "免": {"pinyin": "miǎn", "meaning": "免费；避免"},
    "狂": {"pinyin": "kuáng", "meaning": "狂野；疯狂"},
    "狈": {"pinyin": "bèi", "meaning": "狼狈；困顿"},
    "删": {"pinyin": "shān", "meaning": "删除；删改"},
    "彤": {"pinyin": "tóng", "meaning": "彤云；红色"},
    "卵": {"pinyin": "luǎn", "meaning": "卵子；蛋"},
    
    # 医疗类汉字
    "灸": {"pinyin": "jiǔ", "meaning": "针灸；艾灸"},
    "刨": {"pinyin": "páo", "meaning": "刨子；刨削"},
    "迎": {"pinyin": "yíng", "meaning": "迎接；欢迎"},
    "饮": {"pinyin": "yǐn", "meaning": "饮水；饮食"},
    "冻": {"pinyin": "dòng", "meaning": "冻结；冰冻"},
    "亩": {"pinyin": "mǔ", "meaning": "亩产；土地"},
    "吝": {"pinyin": "lìn", "meaning": "吝啬；小气"},
    "庐": {"pinyin": "lú", "meaning": "庐山；茅庐"},
    "辛": {"pinyin": "xīn", "meaning": "辛苦；辛辣"},
    "冶": {"pinyin": "yě", "meaning": "冶炼；冶金"},
    
    # 时间类汉字
    "闰": {"pinyin": "rùn", "meaning": "闰年；闰月"},
    "兑": {"pinyin": "duì", "meaning": "兑换；兑现"},
    "灶": {"pinyin": "zào", "meaning": "灶台；厨灶"},
    "灼": {"pinyin": "zhuó", "meaning": "灼热；烧灼"},
    "汪": {"pinyin": "wāng", "meaning": "汪洋；水汪"},
    "沐": {"pinyin": "mù", "meaning": "沐浴；洗沐"},
    "沛": {"pinyin": "pèi", "meaning": "沛然；充沛"},
    "汰": {"pinyin": "tài", "meaning": "汰换；淘汰"},
    "沥": {"pinyin": "lì", "meaning": "沥青；滴沥"},
    "沦": {"pinyin": "lún", "meaning": "沦陷；沦落"},
}

def batch_update_characters_36():
    """第三十六批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_36_CHARACTERS.items():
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
        print(f"完成度: {result[1]/result[0]*100:.1f}%")
        
        conn.close()
        
    except Exception as e:
        print(f"更新失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("开始第三十六批批量更新一级汉字数据...")
    success = batch_update_characters_36()
    if success:
        print("第三十六批批量更新完成！")
    else:
        print("第三十六批批量更新失败！")
