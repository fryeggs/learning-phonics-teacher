#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第五十三批（最终批）批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第五十三批（最终批）常用汉字数据
BATCH_53_CHARACTERS = {
    # 最后的85个一级汉字
    "缉": {"pinyin": "jī", "meaning": "缉捕；搜缉"},
    "缔": {"pinyin": "dì", "meaning": "缔结；缔造"},
    "缕": {"pinyin": "lǚ", "meaning": "缕缕；丝缕"},
    "骚": {"pinyin": "sāo", "meaning": "骚扰；骚动"},
    "瑟": {"pinyin": "sè", "meaning": "瑟瑟；乐器"},
    "瑞": {"pinyin": "ruì", "meaning": "瑞雪；祥瑞"},
    "瑰": {"pinyin": "guī", "meaning": "瑰丽；珍贵"},
    "瑙": {"pinyin": "nǎo", "meaning": "玛瑙；宝石"},
    "魂": {"pinyin": "hún", "meaning": "魂魄；灵魂"},
    "塌": {"pinyin": "tā", "meaning": "塌陷；倒塌"},
    "聘": {"pinyin": "pìn", "meaning": "聘请；招聘"},
    "斟": {"pinyin": "zhēn", "meaning": "斟酌；斟酒"},
    "靶": {"pinyin": "bǎ", "meaning": "靶子；目标"},
    "墓": {"pinyin": "mù", "meaning": "墓地；坟墓"},
    "蓬": {"pinyin": "péng", "meaning": "蓬勃；蓬松"},
    "蓄": {"pinyin": "xù", "meaning": "蓄积；储蓄"},
    "蒲": {"pinyin": "pú", "meaning": "蒲草；蒲扇"},
    "蓉": {"pinyin": "róng", "meaning": "芙蓉；花名"},
    "蒙": {"pinyin": "méng", "meaning": "蒙古；蒙蔽"},
    "蒸": {"pinyin": "zhēng", "meaning": "蒸汽；蒸发"},
    "椿": {"pinyin": "chūn", "meaning": "椿树；香椿"},
    "禁": {"pinyin": "jìn", "meaning": "禁止；禁令"},
    "楷": {"pinyin": "kǎi", "meaning": "楷书；楷模"},
    "榄": {"pinyin": "lǎn", "meaning": "橄榄；果实"},
    "概": {"pinyin": "gài", "meaning": "概念；大概"},
    "赖": {"pinyin": "lài", "meaning": "依赖；赖账"},
    "酪": {"pinyin": "lào", "meaning": "奶酪；乳酪"},
    "酬": {"pinyin": "chóu", "meaning": "酬劳；报酬"},
    "辐": {"pinyin": "fú", "meaning": "辐射；辐条"},
    "辑": {"pinyin": "jí", "meaning": "辑录；编辑"},
    "频": {"pinyin": "pín", "meaning": "频率；频繁"},
    "鉴": {"pinyin": "jiàn", "meaning": "鉴别；借鉴"},
    "瞄": {"pinyin": "miáo", "meaning": "瞄准；瞄视"},
    "鄙": {"pinyin": "bǐ", "meaning": "鄙视；鄙陋"},
    "盟": {"pinyin": "méng", "meaning": "盟约；联盟"},
    "歇": {"pinyin": "xiē", "meaning": "歇息；休歇"},
    "畸": {"pinyin": "jī", "meaning": "畸形；奇异"},
    "跷": {"pinyin": "qiāo", "meaning": "跷跷板；翘"},
    "跺": {"pinyin": "duò", "meaning": "跺脚；踏"},
    "跪": {"pinyin": "guì", "meaning": "跪下；下跪"},
    "跤": {"pinyin": "jiāo", "meaning": "摔跤；跌跤"},
    "遣": {"pinyin": "qiǎn", "meaning": "遣送；派遣"},
    "蜈": {"pinyin": "wú", "meaning": "蜈蚣；虫名"},
    "蜗": {"pinyin": "wō", "meaning": "蜗牛；软体动物"},
    "蜕": {"pinyin": "tuì", "meaning": "蜕变；脱皮"},
    "署": {"pinyin": "shǔ", "meaning": "署名；部署"},
    "罪": {"pinyin": "zuì", "meaning": "罪恶；犯罪"},
    "罩": {"pinyin": "zhào", "meaning": "罩子；笼罩"},
    "蜀": {"pinyin": "shǔ", "meaning": "蜀国；四川"},
    "锚": {"pinyin": "máo", "meaning": "锚链；船锚"},
    "锥": {"pinyin": "zhuī", "meaning": "锥子；圆锥"},
    "锦": {"pinyin": "jǐn", "meaning": "锦缎；锦绣"},
    "键": {"pinyin": "jiàn", "meaning": "键盘；关键"},
    "锰": {"pinyin": "měng", "meaning": "锰钢；化学元素"},
    "辞": {"pinyin": "cí", "meaning": "辞职；辞典"},
    "稚": {"pinyin": "zhì", "meaning": "稚嫩；幼稚"},
    "稠": {"pinyin": "chóu", "meaning": "稠密；浓稠"},
    "颓": {"pinyin": "tuí", "meaning": "颓废；颓丧"},
    "筹": {"pinyin": "chóu", "meaning": "筹备；筹款"},
    "签": {"pinyin": "qiān", "meaning": "签名；签字"},
    "催": {"pinyin": "cuī", "meaning": "催促；催化"},
    "躲": {"pinyin": "duǒ", "meaning": "躲藏；躲避"},
    "魁": {"pinyin": "kuí", "meaning": "魁首；魁梧"},
    "衙": {"pinyin": "yá", "meaning": "衙门；官署"},
    "腻": {"pinyin": "nì", "meaning": "腻烦；油腻"},
    "腥": {"pinyin": "xīng", "meaning": "腥味；血腥"},
    "腮": {"pinyin": "sāi", "meaning": "腮帮；面颊"},
    "腺": {"pinyin": "xiàn", "meaning": "腺体；分泌腺"},
    "鹏": {"pinyin": "péng", "meaning": "大鹏；鸟名"},
    "腾": {"pinyin": "téng", "meaning": "腾飞；腾跃"},
    "鲍": {"pinyin": "bào", "meaning": "鲍鱼；海鲜"},
    "猿": {"pinyin": "yuán", "meaning": "猿猴；类人猿"},
    "颖": {"pinyin": "yǐng", "meaning": "颖悟；聪颖"},
    "煞": {"pinyin": "shà", "meaning": "煞气；煞费"},
    "雏": {"pinyin": "chú", "meaning": "雏鸟；幼雏"},
    "馍": {"pinyin": "mó", "meaning": "馍馍；馒头"},
    "馏": {"pinyin": "liú", "meaning": "蒸馏；馏分"},
    "禀": {"pinyin": "bǐng", "meaning": "禀报；禀赋"},
    "痹": {"pinyin": "bì", "meaning": "痹症；麻痹"},
    "廓": {"pinyin": "kuò", "meaning": "廓清；轮廓"},
    "痴": {"pinyin": "chī", "meaning": "痴呆；痴迷"},
    "痰": {"pinyin": "tán", "meaning": "痰液；咳痰"},
    "靖": {"pinyin": "jìng", "meaning": "靖国；安靖"},
    "韵": {"pinyin": "yùn", "meaning": "韵律；韵味"},
    "誊": {"pinyin": "téng", "meaning": "誊写；誊录"},
}

def batch_update_characters_53():
    """第五十三批（最终批）批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_53_CHARACTERS.items():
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
        print(f"\n🎉 最终统计:")
        print(f"一级汉字总数: {result[0]}")
        print(f"有拼音的: {result[1]}")
        print(f"有含义的: {result[2]}")
        print(f"完成度: {result[1]/result[0]*100:.1f}%")
        
        # 检查是否还有未完成的汉字
        cursor.execute('''
        SELECT COUNT(*) FROM characters 
        WHERE level = 1 AND (pinyin IS NULL OR pinyin = '' OR meaning IS NULL OR meaning = '')
        ''')
        remaining = cursor.fetchone()[0]
        print(f"剩余未完成: {remaining} 个")
        
        if remaining == 0:
            print("\n🎊 恭喜！所有一级汉字的拼音和含义数据已全部补充完成！")
        
        conn.close()
        
    except Exception as e:
        print(f"更新失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("开始第五十三批（最终批）批量更新一级汉字数据...")
    success = batch_update_characters_53()
    if success:
        print("第五十三批（最终批）批量更新完成！")
    else:
        print("第五十三批（最终批）批量更新失败！")
