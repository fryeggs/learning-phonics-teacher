#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第五十二批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第五十二批常用汉字数据
BATCH_52_CHARACTERS = {
    # 实际存在的一级汉字
    "跋": {"pinyin": "bá", "meaning": "跋涉；跋扈"},
    "跛": {"pinyin": "bǒ", "meaning": "跛脚；瘸腿"},
    "蜒": {"pinyin": "yán", "meaning": "蜿蜒；弯曲"},
    "蛤": {"pinyin": "gé", "meaning": "蛤蜊；贝类"},
    "鹃": {"pinyin": "juān", "meaning": "杜鹃；鸟名"},
    "赋": {"pinyin": "fù", "meaning": "赋予；诗赋"},
    "赌": {"pinyin": "dǔ", "meaning": "赌博；打赌"},
    "赎": {"pinyin": "shú", "meaning": "赎回；赎罪"},
    "赔": {"pinyin": "péi", "meaning": "赔偿；赔钱"},
    "铸": {"pinyin": "zhù", "meaning": "铸造；铸成"},
    "销": {"pinyin": "xiāo", "meaning": "销售；销毁"},
    "锁": {"pinyin": "suǒ", "meaning": "锁门；门锁"},
    "锄": {"pinyin": "chú", "meaning": "锄头；除草"},
    "锈": {"pinyin": "xiù", "meaning": "生锈；锈蚀"},
    "甥": {"pinyin": "shēng", "meaning": "外甥；甥女"},
    "氮": {"pinyin": "dàn", "meaning": "氮气；化学元素"},
    "氯": {"pinyin": "lǜ", "meaning": "氯气；化学元素"},
    "剩": {"pinyin": "shèng", "meaning": "剩余；剩下"},
    "稍": {"pinyin": "shāo", "meaning": "稍微；稍等"},
    "税": {"pinyin": "shuì", "meaning": "税收；纳税"},
    "筐": {"pinyin": "kuāng", "meaning": "筐子；篮筐"},
    "策": {"pinyin": "cè", "meaning": "策略；政策"},
    "筛": {"pinyin": "shāi", "meaning": "筛子；筛选"},
    "筒": {"pinyin": "tǒng", "meaning": "筒子；圆筒"},
    "筋": {"pinyin": "jīn", "meaning": "筋骨；肌腱"},
    "筝": {"pinyin": "zhēng", "meaning": "古筝；乐器"},
    "傲": {"pinyin": "ào", "meaning": "傲慢；骄傲"},
    "堡": {"pinyin": "bǎo", "meaning": "城堡；堡垒"},
    "焦": {"pinyin": "jiāo", "meaning": "焦急；焦点"},
    "傍": {"pinyin": "bàng", "meaning": "傍晚；依傍"},
    "储": {"pinyin": "chǔ", "meaning": "储存；储备"},
    "皓": {"pinyin": "hào", "meaning": "皓月；洁白"},
    "皖": {"pinyin": "wǎn", "meaning": "皖南；安徽"},
    "粤": {"pinyin": "yuè", "meaning": "粤语；广东"},
    "奥": {"pinyin": "ào", "meaning": "奥秘；深奥"},
    "舒": {"pinyin": "shū", "meaning": "舒服；舒展"},
    "逾": {"pinyin": "yú", "meaning": "逾越；超过"},
    "腊": {"pinyin": "là", "meaning": "腊月；腊肉"},
    "脾": {"pinyin": "pí", "meaning": "脾气；脾脏"},
    "腋": {"pinyin": "yè", "meaning": "腋下；胳肢窝"},
    "鲁": {"pinyin": "lǔ", "meaning": "鲁莽；山东"},
    "猩": {"pinyin": "xīng", "meaning": "猩猩；动物"},
    "猬": {"pinyin": "wèi", "meaning": "刺猬；动物"},
    "猾": {"pinyin": "huá", "meaning": "狡猾；奸猾"},
    "馈": {"pinyin": "kuì", "meaning": "馈赠；赠送"},
    "馋": {"pinyin": "chán", "meaning": "馋嘴；贪吃"},
    "蛮": {"pinyin": "mán", "meaning": "蛮横；野蛮"},
    "敦": {"pinyin": "dūn", "meaning": "敦厚；敦煌"},
    "斌": {"pinyin": "bīn", "meaning": "文武斌斌"},
    "痘": {"pinyin": "dòu", "meaning": "痘疹；天花"},
    "痢": {"pinyin": "lì", "meaning": "痢疾；腹泻"},
    "痪": {"pinyin": "huàn", "meaning": "瘫痪；麻痹"},
    "竣": {"pinyin": "jùn", "meaning": "竣工；完成"},
    "翔": {"pinyin": "xiáng", "meaning": "翔实；飞翔"},
    "羡": {"pinyin": "xiàn", "meaning": "羡慕；艳羡"},
    "粪": {"pinyin": "fèn", "meaning": "粪便；肥料"},
    "奠": {"pinyin": "diàn", "meaning": "奠基；祭奠"},
    "遂": {"pinyin": "suì", "meaning": "遂愿；于是"},
    "曾": {"pinyin": "céng", "meaning": "曾经；曾祖"},
    "滞": {"pinyin": "zhì", "meaning": "滞留；停滞"},
    "湘": {"pinyin": "xiāng", "meaning": "湘江；湖南"},
    "渣": {"pinyin": "zhā", "meaning": "渣滓；废渣"},
    "渤": {"pinyin": "bó", "meaning": "渤海；海名"},
    "渺": {"pinyin": "miǎo", "meaning": "渺小；渺茫"},
    "渴": {"pinyin": "kě", "meaning": "渴望；口渴"},
    "溃": {"pinyin": "kuì", "meaning": "溃败；溃烂"},
    "溅": {"pinyin": "jiàn", "meaning": "溅起；飞溅"},
    "湃": {"pinyin": "pài", "meaning": "澎湃；汹涌"},
    "渝": {"pinyin": "yú", "meaning": "渝州；重庆"},
    "渡": {"pinyin": "dù", "meaning": "渡河；渡过"},
    "滋": {"pinyin": "zī", "meaning": "滋润；滋养"},
    "渲": {"pinyin": "xuàn", "meaning": "渲染；烘托"},
    "溉": {"pinyin": "gài", "meaning": "灌溉；浇灌"},
    "慌": {"pinyin": "huāng", "meaning": "慌张；惊慌"},
    "惰": {"pinyin": "duò", "meaning": "惰性；懒惰"},
    "惶": {"pinyin": "huáng", "meaning": "惶恐；惊惶"},
    "寓": {"pinyin": "yù", "meaning": "寓意；公寓"},
    "窜": {"pinyin": "cuàn", "meaning": "窜逃；乱窜"},
    "窝": {"pinyin": "wō", "meaning": "窝藏；鸟窝"},
    "窖": {"pinyin": "jiào", "meaning": "地窖；酒窖"},
    "窘": {"pinyin": "jiǒng", "meaning": "窘迫；困窘"},
    "雇": {"pinyin": "gù", "meaning": "雇佣；雇员"},
    "裕": {"pinyin": "yù", "meaning": "富裕；宽裕"},
    "禅": {"pinyin": "chán", "meaning": "禅宗；禅定"},
    "禄": {"pinyin": "lù", "meaning": "禄位；俸禄"},
    "谣": {"pinyin": "yáo", "meaning": "谣言；民谣"},
    "谤": {"pinyin": "bàng", "meaning": "诽谤；中伤"},
    "谦": {"pinyin": "qiān", "meaning": "谦虚；谦让"},
    "犀": {"pinyin": "xī", "meaning": "犀牛；动物"},
    "属": {"pinyin": "shǔ", "meaning": "属于；属性"},
    "屡": {"pinyin": "lǚ", "meaning": "屡次；多次"},
    "隙": {"pinyin": "xì", "meaning": "缝隙；空隙"},
    "隘": {"pinyin": "ài", "meaning": "隘口；狭隘"},
    "媒": {"pinyin": "méi", "meaning": "媒体；媒人"},
    "絮": {"pinyin": "xù", "meaning": "絮叨；棉絮"},
    "嫂": {"pinyin": "sǎo", "meaning": "嫂子；兄嫂"},
    "媚": {"pinyin": "mèi", "meaning": "媚态；妩媚"},
    "婿": {"pinyin": "xù", "meaning": "女婿；夫婿"},
    "缅": {"pinyin": "miǎn", "meaning": "缅怀；缅甸"},
    "缆": {"pinyin": "lǎn", "meaning": "缆绳；电缆"},
}

def batch_update_characters_52():
    """第五十二批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_52_CHARACTERS.items():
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
    print("开始第五十二批批量更新一级汉字数据...")
    success = batch_update_characters_52()
    if success:
        print("第五十二批批量更新完成！")
    else:
        print("第五十二批批量更新失败！")
