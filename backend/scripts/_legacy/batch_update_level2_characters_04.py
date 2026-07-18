#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第四批批量补充二级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第四批二级汉字数据（常用汉字）
BATCH_L2_04_CHARACTERS = {
    # 常用二级汉字
    "鲜": {"pinyin": "xiān", "meaning": "新鲜；鲜美"},
    "疑": {"pinyin": "yí", "meaning": "疑问；怀疑"},
    "孵": {"pinyin": "fū", "meaning": "孵化；孵蛋"},
    "馒": {"pinyin": "mán", "meaning": "馒头；面食"},
    "裹": {"pinyin": "guǒ", "meaning": "包裹；裹住"},
    "敲": {"pinyin": "qiāo", "meaning": "敲打；敲门"},
    "豪": {"pinyin": "háo", "meaning": "豪华；英豪"},
    "膏": {"pinyin": "gāo", "meaning": "膏药；脂膏"},
    "遮": {"pinyin": "zhē", "meaning": "遮挡；遮蔽"},
    "腐": {"pinyin": "fǔ", "meaning": "腐烂；豆腐"},
    "瘩": {"pinyin": "da", "meaning": "疙瘩；肿块"},
    "瘟": {"pinyin": "wēn", "meaning": "瘟疫；传染病"},
    "瘦": {"pinyin": "shòu", "meaning": "瘦弱；消瘦"},
    "辣": {"pinyin": "là", "meaning": "辣椒；辛辣"},
    "彰": {"pinyin": "zhāng", "meaning": "彰显；表彰"},
    "竭": {"pinyin": "jié", "meaning": "竭尽；枯竭"},
    "端": {"pinyin": "duān", "meaning": "端正；端点"},
    "旗": {"pinyin": "qí", "meaning": "旗帜；国旗"},
    "精": {"pinyin": "jīng", "meaning": "精神；精确"},
    "粹": {"pinyin": "cuì", "meaning": "精粹；纯粹"},
    "歉": {"pinyin": "qiàn", "meaning": "歉意；道歉"},
    "弊": {"pinyin": "bì", "meaning": "弊端；弊病"},
    "熄": {"pinyin": "xī", "meaning": "熄灭；熄火"},
    "熔": {"pinyin": "róng", "meaning": "熔化；熔炉"},
    "煽": {"pinyin": "shān", "meaning": "煽动；煽风"},
    "潇": {"pinyin": "xiāo", "meaning": "潇洒；潇湘"},
    "漆": {"pinyin": "qī", "meaning": "油漆；涂漆"},
    "漱": {"pinyin": "shù", "meaning": "漱口；漱洗"},
    "漂": {"pinyin": "piāo", "meaning": "漂浮；漂亮"},
    "漫": {"pinyin": "màn", "meaning": "漫长；漫画"},
    "滴": {"pinyin": "dī", "meaning": "水滴；滴水"},
    "漾": {"pinyin": "yàng", "meaning": "荡漾；波漾"},
    "演": {"pinyin": "yǎn", "meaning": "演出；表演"},
    "漏": {"pinyin": "lòu", "meaning": "漏水；遗漏"},
    "慢": {"pinyin": "màn", "meaning": "慢速；缓慢"},
    "慷": {"pinyin": "kāng", "meaning": "慷慨；大方"},
    "寨": {"pinyin": "zhài", "meaning": "山寨；村寨"},
    "赛": {"pinyin": "sài", "meaning": "比赛；竞赛"},
    "寡": {"pinyin": "guǎ", "meaning": "寡妇；稀少"},
    "察": {"pinyin": "chá", "meaning": "观察；察看"},
    "蜜": {"pinyin": "mì", "meaning": "蜂蜜；甜蜜"},
    "寥": {"pinyin": "liáo", "meaning": "寥寥；稀少"},
    "肇": {"pinyin": "zhào", "meaning": "肇始；开始"},
    "褐": {"pinyin": "hè", "meaning": "褐色；棕色"},
    "褪": {"pinyin": "tuì", "meaning": "褪色；退去"},
    "隧": {"pinyin": "suì", "meaning": "隧道；地道"},
    "嫩": {"pinyin": "nèn", "meaning": "嫩绿；幼嫩"},
    "翠": {"pinyin": "cuì", "meaning": "翠绿；翡翠"},
    "熊": {"pinyin": "xióng", "meaning": "熊猫；狗熊"},
    "凳": {"pinyin": "dèng", "meaning": "凳子；板凳"},
    "骡": {"pinyin": "luó", "meaning": "骡子；牲畜"},
    "缩": {"pinyin": "suō", "meaning": "缩小；收缩"},
    "慧": {"pinyin": "huì", "meaning": "智慧；聪慧"},
    "撵": {"pinyin": "niǎn", "meaning": "撵走；驱赶"},
    "撕": {"pinyin": "sī", "meaning": "撕破；撕裂"},
    "撒": {"pinyin": "sā", "meaning": "撒播；撒谎"},
    "撩": {"pinyin": "liáo", "meaning": "撩拨；挑逗"},
    "趣": {"pinyin": "qù", "meaning": "趣味；兴趣"},
    "趟": {"pinyin": "tàng", "meaning": "趟水；一趟"},
    "撑": {"pinyin": "chēng", "meaning": "撑开；支撑"},
    "撮": {"pinyin": "cuō", "meaning": "撮合；一撮"},
    "撬": {"pinyin": "qiào", "meaning": "撬开；撬动"},
    "播": {"pinyin": "bō", "meaning": "播放；播种"},
    "擒": {"pinyin": "qín", "meaning": "擒获；捕擒"},
    "撞": {"pinyin": "zhuàng", "meaning": "撞击；碰撞"},
    "撤": {"pinyin": "chè", "meaning": "撤退；撤销"},
    "增": {"pinyin": "zēng", "meaning": "增加；增长"},
    "撰": {"pinyin": "zhuàn", "meaning": "撰写；编撰"},
    "聪": {"pinyin": "cōng", "meaning": "聪明；聪慧"},
    "鞋": {"pinyin": "xié", "meaning": "鞋子；皮鞋"},
    "鞍": {"pinyin": "ān", "meaning": "马鞍；鞍座"},
    "蕉": {"pinyin": "jiāo", "meaning": "香蕉；芭蕉"},
    "蕊": {"pinyin": "ruǐ", "meaning": "花蕊；花心"},
    "蔬": {"pinyin": "shū", "meaning": "蔬菜；青菜"},
    "蕴": {"pinyin": "yùn", "meaning": "蕴含；蕴藏"},
    "横": {"pinyin": "héng", "meaning": "横向；横行"},
    "槽": {"pinyin": "cáo", "meaning": "水槽；槽子"},
    "樱": {"pinyin": "yīng", "meaning": "樱花；樱桃"},
    "橡": {"pinyin": "xiàng", "meaning": "橡树；橡胶"},
    "樟": {"pinyin": "zhāng", "meaning": "樟树；樟脑"},
    "橄": {"pinyin": "gǎn", "meaning": "橄榄；果实"},
    "敷": {"pinyin": "fū", "meaning": "敷药；敷衍"},
    "豌": {"pinyin": "wān", "meaning": "豌豆；蔬菜"},
    "飘": {"pinyin": "piāo", "meaning": "飘扬；飘浮"},
    "醋": {"pinyin": "cù", "meaning": "醋酸；食醋"},
    "醇": {"pinyin": "chún", "meaning": "醇厚；纯正"},
    "醉": {"pinyin": "zuì", "meaning": "醉酒；陶醉"},
    "磕": {"pinyin": "kē", "meaning": "磕碰；磕头"},
    "磊": {"pinyin": "lěi", "meaning": "磊落；光明"},
    "磅": {"pinyin": "bàng", "meaning": "磅秤；重量"},
    "碾": {"pinyin": "niǎn", "meaning": "碾压；碾米"},
    "震": {"pinyin": "zhèn", "meaning": "震动；地震"},
    "霄": {"pinyin": "xiāo", "meaning": "云霄；九霄"},
    "霉": {"pinyin": "méi", "meaning": "霉菌；发霉"},
    "瞒": {"pinyin": "mán", "meaning": "瞒骗；隐瞒"},
    "题": {"pinyin": "tí", "meaning": "题目；问题"},
    "暴": {"pinyin": "bào", "meaning": "暴力；暴雨"},
    "瞎": {"pinyin": "xiā", "meaning": "瞎子；盲目"},
    "影": {"pinyin": "yǐng", "meaning": "影子；电影"},
    "踢": {"pinyin": "tī", "meaning": "踢球；踢腿"},
    "踏": {"pinyin": "tà", "meaning": "踏步；踏实"},
    "踩": {"pinyin": "cǎi", "meaning": "踩踏；踩水"},
    "踪": {"pinyin": "zōng", "meaning": "踪迹；跟踪"},
    "蝶": {"pinyin": "dié", "meaning": "蝴蝶；蝶泳"},
    "蝴": {"pinyin": "hú", "meaning": "蝴蝶；昆虫"},
    "蝠": {"pinyin": "fú", "meaning": "蝙蝠；动物"},
    "蝎": {"pinyin": "xiē", "meaning": "蝎子；毒虫"},
    "蝌": {"pinyin": "kē", "meaning": "蝌蚪；幼蛙"},
    "蝗": {"pinyin": "huáng", "meaning": "蝗虫；害虫"},
    "蝙": {"pinyin": "biān", "meaning": "蝙蝠；动物"},
    "嘿": {"pinyin": "hēi", "meaning": "嘿嘿；感叹"},
    "嘻": {"pinyin": "xī", "meaning": "嘻嘻；笑声"},
    "嘱": {"pinyin": "zhǔ", "meaning": "嘱咐；叮嘱"},
    "嘲": {"pinyin": "cháo", "meaning": "嘲笑；讥讽"},
    "嘴": {"pinyin": "zuǐ", "meaning": "嘴巴；口"},
}

def batch_update_level2_characters_04():
    """第四批批量更新二级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_L2_04_CHARACTERS.items():
            # 检查汉字是否存在于二级汉字中
            cursor.execute(
                "SELECT id FROM characters WHERE character = ? AND level = 2",
                (character,)
            )
            result = cursor.fetchone()
            
            if result:
                # 检查是否已有数据
                cursor.execute(
                    "SELECT pinyin, meaning FROM characters WHERE character = ? AND level = 2",
                    (character,)
                )
                existing = cursor.fetchone()
                
                if not existing[0] or not existing[1]:  # 如果拼音或含义为空
                    # 更新拼音和含义
                    cursor.execute(
                        "UPDATE characters SET pinyin = ?, meaning = ? WHERE character = ? AND level = 2",
                        (data["pinyin"], data["meaning"], character)
                    )
                    updated_count += 1
                    print(f"更新: {character} - {data['pinyin']} - {data['meaning']}")
        
        # 提交更改
        conn.commit()
        print(f"\n成功更新了 {updated_count} 个二级汉字的数据")
        
        # 检查更新后的统计
        cursor.execute('''
        SELECT 
            COUNT(*) as total,
            COUNT(CASE WHEN pinyin IS NOT NULL AND pinyin != '' THEN 1 END) as has_pinyin,
            COUNT(CASE WHEN meaning IS NOT NULL AND meaning != '' THEN 1 END) as has_meaning
        FROM characters 
        WHERE level = 2
        ''')
        
        result = cursor.fetchone()
        print(f"\n二级汉字更新后统计:")
        print(f"二级汉字总数: {result[0]}")
        print(f"有拼音的: {result[1]}")
        print(f"有含义的: {result[2]}")
        print(f"完成度: {result[1]/result[0]*100:.1f}%")
        
        conn.close()
        
    except Exception as e:
        print(f"更新失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("开始第四批批量更新二级汉字数据...")
    success = batch_update_level2_characters_04()
    if success:
        print("第四批二级汉字批量更新完成！")
    else:
        print("第四批二级汉字批量更新失败！")
