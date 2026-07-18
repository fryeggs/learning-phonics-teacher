#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第二十二批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第二十二批常用汉字数据
BATCH_22_CHARACTERS = {
    # 更多基础汉字
    "案": {"pinyin": "àn", "meaning": "档案；方案"},
    "卷": {"pinyin": "juàn", "meaning": "卷宗；试卷"},
    "宗": {"pinyin": "zōng", "meaning": "卷宗；宗教"},
    "教": {"pinyin": "jiào", "meaning": "宗教；教育"},
    "育": {"pinyin": "yù", "meaning": "教育；养育"},
    "培": {"pinyin": "péi", "meaning": "培育；培养"},
    "养": {"pinyin": "yǎng", "meaning": "培养；养成"},
    "训": {"pinyin": "xùn", "meaning": "训练；教训"},
    "练": {"pinyin": "liàn", "meaning": "训练；练习"},
    "习": {"pinyin": "xí", "meaning": "练习；学习"},
    
    # 更多学习词汇
    "学": {"pinyin": "xué", "meaning": "学习；学校"},
    "校": {"pinyin": "xiào", "meaning": "学校；校园"},
    "园": {"pinyin": "yuán", "meaning": "校园；花园"},
    "班": {"pinyin": "bān", "meaning": "班级；上班"},
    "级": {"pinyin": "jí", "meaning": "班级；等级"},
    "组": {"pinyin": "zǔ", "meaning": "小组；组织"},
    "队": {"pinyin": "duì", "meaning": "队伍；排队"},
    "员": {"pinyin": "yuán", "meaning": "队员；成员"},
    "长": {"pinyin": "zhǎng", "meaning": "队长；班长"},
    "师": {"pinyin": "shī", "meaning": "老师；师父"},
    
    # 更多职业词汇
    "父": {"pinyin": "fù", "meaning": "师父；父亲"},
    "母": {"pinyin": "mǔ", "meaning": "母亲；字母"},
    "亲": {"pinyin": "qīn", "meaning": "父亲；亲人"},
    "人": {"pinyin": "rén", "meaning": "亲人；人类"},
    "类": {"pinyin": "lèi", "meaning": "人类；种类"},
    "族": {"pinyin": "zú", "meaning": "民族；种族"},
    "民": {"pinyin": "mín", "meaning": "民族；人民"},
    "众": {"pinyin": "zhòng", "meaning": "民众；群众"},
    "群": {"pinyin": "qún", "meaning": "群众；群体"},
    "体": {"pinyin": "tǐ", "meaning": "群体；身体"},
    
    # 更多身体词汇
    "身": {"pinyin": "shēn", "meaning": "身体；身高"},
    "躯": {"pinyin": "qū", "meaning": "身躯；躯体"},
    "肢": {"pinyin": "zhī", "meaning": "肢体；四肢"},
    "骨": {"pinyin": "gǔ", "meaning": "骨头；骨骼"},
    "骼": {"pinyin": "gé", "meaning": "骨骼；骨架"},
    "架": {"pinyin": "jià", "meaning": "骨架；架子"},
    "肉": {"pinyin": "ròu", "meaning": "肌肉；肉类"},
    "肌": {"pinyin": "jī", "meaning": "肌肉；肌肤"},
    "肤": {"pinyin": "fū", "meaning": "肌肤；皮肤"},
    "皮": {"pinyin": "pí", "meaning": "皮肤；皮革"},
    
    # 更多器官词汇
    "脑": {"pinyin": "nǎo", "meaning": "大脑；头脑"},
    "心": {"pinyin": "xīn", "meaning": "心脏；心情"},
    "脏": {"pinyin": "zàng", "meaning": "心脏；脏器"},
    "肺": {"pinyin": "fèi", "meaning": "肺部；肺炎"},
    "肝": {"pinyin": "gān", "meaning": "肝脏；肝胆"},
    "胆": {"pinyin": "dǎn", "meaning": "肝胆；胆量"},
    "胃": {"pinyin": "wèi", "meaning": "胃部；胃口"},
    "肠": {"pinyin": "cháng", "meaning": "肠胃；肠道"},
    "肾": {"pinyin": "shèn", "meaning": "肾脏；肾虚"},
    "血": {"pinyin": "xuè", "meaning": "血液；血管"},
    
    # 更多血液词汇
    "液": {"pinyin": "yè", "meaning": "血液；液体"},
    "管": {"pinyin": "guǎn", "meaning": "血管；管理"},
    "脉": {"pinyin": "mài", "meaning": "血脉；脉搏"},
    "搏": {"pinyin": "bó", "meaning": "脉搏；搏斗"},
    "跳": {"pinyin": "tiào", "meaning": "心跳；跳跃"},
    "跃": {"pinyin": "yuè", "meaning": "跳跃；活跃"},
    "蹦": {"pinyin": "bèng", "meaning": "蹦跳；蹦床"},
    "床": {"pinyin": "chuáng", "meaning": "蹦床；床铺"},
    "铺": {"pinyin": "pù", "meaning": "床铺；店铺"},
    "被": {"pinyin": "bèi", "meaning": "被子；被动"},
    
    # 更多床上用品
    "褥": {"pinyin": "rù", "meaning": "褥子；床褥"},
    "枕": {"pinyin": "zhěn", "meaning": "枕头；枕边"},
    "席": {"pinyin": "xí", "meaning": "席子；座席"},
    "毯": {"pinyin": "tǎn", "meaning": "毛毯；地毯"},
    "毡": {"pinyin": "zhān", "meaning": "毛毡；毡帽"},
    "帽": {"pinyin": "mào", "meaning": "毡帽；帽子"},
    "巾": {"pinyin": "jīn", "meaning": "毛巾；手巾"},
    "帕": {"pinyin": "pà", "meaning": "手帕；头帕"},
    "围": {"pinyin": "wéi", "meaning": "围巾；围绕"},
    "套": {"pinyin": "tào", "meaning": "套装；手套"},
    
    # 更多服装词汇
    "装": {"pinyin": "zhuāng", "meaning": "套装；服装"},
    "服": {"pinyin": "fú", "meaning": "服装；服务"},
    "衣": {"pinyin": "yī", "meaning": "衣服；衣裳"},
    "裳": {"pinyin": "shang", "meaning": "衣裳；霓裳"},
    "袍": {"pinyin": "páo", "meaning": "长袍；袍子"},
    "袖": {"pinyin": "xiù", "meaning": "袖子；袖口"},
    "领": {"pinyin": "lǐng", "meaning": "衣领；领导"},
    "襟": {"pinyin": "jīn", "meaning": "衣襟；襟怀"},
    "怀": {"pinyin": "huái", "meaning": "襟怀；怀抱"},
    "胸": {"pinyin": "xiōng", "meaning": "胸怀；胸部"},
    
    # 更多胸部词汇
    "膛": {"pinyin": "táng", "meaning": "胸膛；膛音"},
    "腔": {"pinyin": "qiāng", "meaning": "胸腔；腔调"},
    "调": {"pinyin": "diào", "meaning": "腔调；调节"},
    "节": {"pinyin": "jié", "meaning": "调节；节日"},
    "制": {"pinyin": "zhì", "meaning": "节制；制作"},
    "约": {"pinyin": "yuē", "meaning": "节约；约定"},
    "定": {"pinyin": "dìng", "meaning": "约定；一定"},
    "俭": {"pinyin": "jiǎn", "meaning": "节俭；俭朴"},
    "朴": {"pinyin": "pǔ", "meaning": "俭朴；朴素"},
    "素": {"pinyin": "sù", "meaning": "朴素；素质"},
    
    # 更多品质词汇
    "质": {"pinyin": "zhì", "meaning": "素质；物质"},
    "品": {"pinyin": "pǐn", "meaning": "品质；品尝"},
    "德": {"pinyin": "dé", "meaning": "品德；道德"},
    "道": {"pinyin": "dào", "meaning": "道德；道路"},
    "德": {"pinyin": "dé", "meaning": "道德；品德"},
    "善": {"pinyin": "shàn", "meaning": "善良；善于"},
    "良": {"pinyin": "liáng", "meaning": "善良；良好"},
    "恶": {"pinyin": "è", "meaning": "善恶；邪恶"},
    "邪": {"pinyin": "xié", "meaning": "邪恶；邪门"},
    "正": {"pinyin": "zhèng", "meaning": "正邪；正确"},
    
    # 更多正确词汇
    "确": {"pinyin": "què", "meaning": "正确；确实"},
    "实": {"pinyin": "shí", "meaning": "确实；真实"},
    "真": {"pinyin": "zhēn", "meaning": "真实；真的"},
    "假": {"pinyin": "jiǎ", "meaning": "真假；假的"},
    "伪": {"pinyin": "wěi", "meaning": "虚伪；伪造"},
    "造": {"pinyin": "zào", "meaning": "伪造；制造"},
    "诈": {"pinyin": "zhà", "meaning": "欺诈；诈骗"},
    "骗": {"pinyin": "piàn", "meaning": "诈骗；骗人"},
    "欺": {"pinyin": "qī", "meaning": "欺骗；欺负"},
    "负": {"pinyin": "fù", "meaning": "欺负；负责"},
    
    # 更多负责词汇
    "责": {"pinyin": "zé", "meaning": "负责；责任"},
    "任": {"pinyin": "rèn", "meaning": "责任；担任"},
    "担": {"pinyin": "dān", "meaning": "担任；担心"},
    "承": {"pinyin": "chéng", "meaning": "承担；承认"},
    "认": {"pinyin": "rèn", "meaning": "承认；认识"},
    "识": {"pinyin": "shí", "meaning": "认识；知识"},
    "知": {"pinyin": "zhī", "meaning": "知识；知道"},
    "晓": {"pinyin": "xiǎo", "meaning": "知晓；拂晓"},
    "拂": {"pinyin": "fú", "meaning": "拂晓；拂拭"},
    "拭": {"pinyin": "shì", "meaning": "拂拭；擦拭"},
    
    # 更多擦拭词汇
    "擦": {"pinyin": "cā", "meaning": "擦拭；摩擦"},
    "摩": {"pinyin": "mó", "meaning": "摩擦；摩托"},
    "托": {"pinyin": "tuō", "meaning": "摩托；托付"},
    "付": {"pinyin": "fù", "meaning": "托付；付出"},
    "出": {"pinyin": "chū", "meaning": "付出；出来"},
    "入": {"pinyin": "rù", "meaning": "出入；进入"},
    "进": {"pinyin": "jìn", "meaning": "进入；前进"},
    "退": {"pinyin": "tuì", "meaning": "进退；后退"},
    "返": {"pinyin": "fǎn", "meaning": "返回；往返"},
    "回": {"pinyin": "huí", "meaning": "返回；回来"},
    
    # 更多回来词汇
    "归": {"pinyin": "guī", "meaning": "归来；归还"},
    "还": {"pinyin": "huán", "meaning": "归还；还有"},
    "复": {"pinyin": "fù", "meaning": "恢复；重复"},
    "恢": {"pinyin": "huī", "meaning": "恢复；恢宏"},
    "宏": {"pinyin": "hóng", "meaning": "恢宏；宏大"},
    "伟": {"pinyin": "wěi", "meaning": "伟大；伟人"},
    "大": {"pinyin": "dà", "meaning": "伟大；大小"},
    "小": {"pinyin": "xiǎo", "meaning": "大小；小的"},
    "微": {"pinyin": "wēi", "meaning": "微小；微笑"},
    "笑": {"pinyin": "xiào", "meaning": "微笑；笑容"},
}

def batch_update_characters_22():
    """第二十二批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_22_CHARACTERS.items():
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
    print("开始第二十二批批量更新一级汉字数据...")
    success = batch_update_characters_22()
    if success:
        print("第二十二批批量更新完成！")
    else:
        print("第二十二批批量更新失败！")
