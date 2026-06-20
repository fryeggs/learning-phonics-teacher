#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第四十七批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第四十七批常用汉字数据
BATCH_47_CHARACTERS = {
    # 实际存在的一级汉字
    "促": {"pinyin": "cù", "meaning": "促进；催促"},
    "俄": {"pinyin": "é", "meaning": "俄国；俄罗斯"},
    "侮": {"pinyin": "wǔ", "meaning": "侮辱；欺侮"},
    "鬼": {"pinyin": "guǐ", "meaning": "鬼怪；魔鬼"},
    "侵": {"pinyin": "qīn", "meaning": "侵犯；入侵"},
    "禹": {"pinyin": "yǔ", "meaning": "大禹；治水"},
    "侯": {"pinyin": "hóu", "meaning": "侯爵；王侯"},
    "徊": {"pinyin": "huái", "meaning": "徘徊；来回"},
    "衍": {"pinyin": "yǎn", "meaning": "衍生；繁衍"},
    "叙": {"pinyin": "xù", "meaning": "叙述；叙说"},
    "逃": {"pinyin": "táo", "meaning": "逃跑；逃避"},
    "胚": {"pinyin": "pēi", "meaning": "胚胎；幼体"},
    "胧": {"pinyin": "lóng", "meaning": "朦胧；模糊"},
    "胞": {"pinyin": "bāo", "meaning": "细胞；同胞"},
    "勉": {"pinyin": "miǎn", "meaning": "勉强；勉励"},
    "独": {"pinyin": "dú", "meaning": "独立；单独"},
    "狰": {"pinyin": "zhēng", "meaning": "狰狞；凶恶"},
    "狡": {"pinyin": "jiǎo", "meaning": "狡猾；狡诈"},
    "狱": {"pinyin": "yù", "meaning": "监狱；牢狱"},
    "狠": {"pinyin": "hěn", "meaning": "狠心；凶狠"},
    "饵": {"pinyin": "ěr", "meaning": "饵料；鱼饵"},
    "饶": {"pinyin": "ráo", "meaning": "饶恕；富饶"},
    "蚀": {"pinyin": "shí", "meaning": "腐蚀；侵蚀"},
    "饺": {"pinyin": "jiǎo", "meaning": "饺子；水饺"},
    "峦": {"pinyin": "luán", "meaning": "山峦；群山"},
    "将": {"pinyin": "jiāng", "meaning": "将来；将军"},
    "奖": {"pinyin": "jiǎng", "meaning": "奖励；奖品"},
    "迹": {"pinyin": "jì", "meaning": "痕迹；足迹"},
    "疮": {"pinyin": "chuāng", "meaning": "疮疤；伤口"},
    "疯": {"pinyin": "fēng", "meaning": "疯狂；发疯"},
    "疫": {"pinyin": "yì", "meaning": "疫情；瘟疫"},
    "疤": {"pinyin": "bā", "meaning": "疤痕；伤疤"},
    "姿": {"pinyin": "zī", "meaning": "姿态；姿势"},
    "闺": {"pinyin": "guī", "meaning": "闺房；闺女"},
    "闽": {"pinyin": "mǐn", "meaning": "闽南；福建"},
    "阀": {"pinyin": "fá", "meaning": "阀门；开关"},
    "叛": {"pinyin": "pàn", "meaning": "叛逆；背叛"},
    "籽": {"pinyin": "zǐ", "meaning": "种籽；籽粒"},
    "娄": {"pinyin": "lóu", "meaning": "娄底；地名"},
    "逆": {"pinyin": "nì", "meaning": "逆转；相反"},
    "兹": {"pinyin": "zī", "meaning": "兹事；此事"},
    "炸": {"pinyin": "zhà", "meaning": "爆炸；油炸"},
    "烁": {"pinyin": "shuò", "meaning": "闪烁；发光"},
    "炮": {"pinyin": "pào", "meaning": "大炮；炮弹"},
    "炫": {"pinyin": "xuàn", "meaning": "炫耀；炫目"},
    "剃": {"pinyin": "tì", "meaning": "剃头；刮除"},
    "洼": {"pinyin": "wā", "meaning": "洼地；低洼"},
    "洪": {"pinyin": "hóng", "meaning": "洪水；洪流"},
    "洒": {"pinyin": "sǎ", "meaning": "洒水；撒播"},
    "浇": {"pinyin": "jiāo", "meaning": "浇水；浇灌"},
    "派": {"pinyin": "pài", "meaning": "派遣；学派"},
    "洽": {"pinyin": "qià", "meaning": "洽谈；融洽"},
    "洛": {"pinyin": "luò", "meaning": "洛阳；河名"},
    "浏": {"pinyin": "liú", "meaning": "浏览；清澈"},
    "津": {"pinyin": "jīn", "meaning": "津贴；渡口"},
    "恒": {"pinyin": "héng", "meaning": "恒心；持久"},
    "恬": {"pinyin": "tián", "meaning": "恬静；安静"},
    "宣": {"pinyin": "xuān", "meaning": "宣布；宣传"},
    "宦": {"pinyin": "huàn", "meaning": "宦官；官员"},
    "宪": {"pinyin": "xiàn", "meaning": "宪法；法律"},
    "窃": {"pinyin": "qiè", "meaning": "窃取；偷盗"},
    "诫": {"pinyin": "jiè", "meaning": "告诫；警告"},
    "冠": {"pinyin": "guān", "meaning": "冠军；帽子"},
    "诬": {"pinyin": "wū", "meaning": "诬陷；诬告"},
    "袄": {"pinyin": "ǎo", "meaning": "棉袄；外衣"},
    "诱": {"pinyin": "yòu", "meaning": "诱惑；引诱"},
    "诲": {"pinyin": "huì", "meaning": "教诲；指导"},
    "诵": {"pinyin": "sòng", "meaning": "诵读；背诵"},
    "垦": {"pinyin": "kěn", "meaning": "开垦；耕种"},
    "既": {"pinyin": "jì", "meaning": "既然；已经"},
    "屏": {"pinyin": "píng", "meaning": "屏幕；屏障"},
    "屎": {"pinyin": "shǐ", "meaning": "屎尿；粪便"},
    "费": {"pinyin": "fèi", "meaning": "费用；花费"},
    "陡": {"pinyin": "dǒu", "meaning": "陡峭；突然"},
    "逊": {"pinyin": "xùn", "meaning": "逊色；谦逊"},
    "陨": {"pinyin": "yǔn", "meaning": "陨石；坠落"},
    "险": {"pinyin": "xiǎn", "meaning": "危险；险要"},
    "姻": {"pinyin": "yīn", "meaning": "姻缘；婚姻"},
    "娇": {"pinyin": "jiāo", "meaning": "娇嫩；娇美"},
    "姚": {"pinyin": "yáo", "meaning": "姚明；姓氏"},
    "娜": {"pinyin": "nà", "meaning": "娜娜；美好"},
    "癸": {"pinyin": "guǐ", "meaning": "癸水；天干"},
    "蚤": {"pinyin": "zǎo", "meaning": "跳蚤；虫子"},
    "垒": {"pinyin": "lěi", "meaning": "垒球；堡垒"},
    "绒": {"pinyin": "róng", "meaning": "绒毛；毛绒"},
    "骄": {"pinyin": "jiāo", "meaning": "骄傲；自豪"},
    "绘": {"pinyin": "huì", "meaning": "绘画；描绘"},
    "绚": {"pinyin": "xuàn", "meaning": "绚丽；美丽"},
    "绝": {"pinyin": "jué", "meaning": "绝对；断绝"},
    "绞": {"pinyin": "jiǎo", "meaning": "绞刑；缠绕"},
    "骇": {"pinyin": "hài", "meaning": "骇人；惊骇"},
    "耕": {"pinyin": "gēng", "meaning": "耕种；耕田"},
    "耘": {"pinyin": "yún", "meaning": "耘田；除草"},
    "耗": {"pinyin": "hào", "meaning": "耗费；消耗"},
    "耙": {"pinyin": "pá", "meaning": "耙子；农具"},
    "艳": {"pinyin": "yàn", "meaning": "艳丽；美艳"},
    "泰": {"pinyin": "tài", "meaning": "泰山；安泰"},
    "秦": {"pinyin": "qín", "meaning": "秦朝；秦国"},
    "匿": {"pinyin": "nì", "meaning": "匿名；隐藏"},
    "蚕": {"pinyin": "cán", "meaning": "蚕丝；养蚕"},
}

def batch_update_characters_47():
    """第四十七批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_47_CHARACTERS.items():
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
    print("开始第四十七批批量更新一级汉字数据...")
    success = batch_update_characters_47()
    if success:
        print("第四十七批批量更新完成！")
    else:
        print("第四十七批批量更新失败！")
