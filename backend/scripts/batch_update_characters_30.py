#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第三十批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第三十批常用汉字数据（继续缺失列表）
BATCH_30_CHARACTERS = {
    # 继续缺失列表的汉字
    "巩": {"pinyin": "gǒng", "meaning": "巩固；加强"},
    "圾": {"pinyin": "jī", "meaning": "垃圾；废物"},
    "执": {"pinyin": "zhí", "meaning": "执行；坚持"},
    "扩": {"pinyin": "kuò", "meaning": "扩大；扩展"},
    "扬": {"pinyin": "yáng", "meaning": "扬起；宣扬"},
    "共": {"pinyin": "gòng", "meaning": "共同；一起"},
    "芒": {"pinyin": "máng", "meaning": "芒果；光芒"},
    "亚": {"pinyin": "yà", "meaning": "亚洲；次等"},
    "芝": {"pinyin": "zhī", "meaning": "芝麻；灵芝"},
    "朽": {"pinyin": "xiǔ", "meaning": "朽木；腐烂"},
    
    # 更多汉字
    "权": {"pinyin": "quán", "meaning": "权力；权利"},
    "臣": {"pinyin": "chén", "meaning": "臣子；大臣"},
    "吏": {"pinyin": "lì", "meaning": "官吏；小吏"},
    "再": {"pinyin": "zài", "meaning": "再次；又一次"},
    "戌": {"pinyin": "xū", "meaning": "戌时；地支"},
    "匠": {"pinyin": "jiàng", "meaning": "工匠；师傅"},
    "夸": {"pinyin": "kuā", "meaning": "夸奖；夸大"},
    "夷": {"pinyin": "yí", "meaning": "夷平；外族"},
    "轨": {"pinyin": "guǐ", "meaning": "轨道；规矩"},
    "尧": {"pinyin": "yáo", "meaning": "尧舜；古帝"},
    
    # 动作类
    "划": {"pinyin": "huá", "meaning": "划船；划分"},
    "迈": {"pinyin": "mài", "meaning": "迈步；迈进"},
    "毕": {"pinyin": "bì", "meaning": "毕业；完毕"},
    "此": {"pinyin": "cǐ", "meaning": "此时；这个"},
    "贞": {"pinyin": "zhēn", "meaning": "贞洁；坚贞"},
    "劣": {"pinyin": "liè", "meaning": "劣质；恶劣"},
    "吁": {"pinyin": "yù", "meaning": "吁请；呼吁"},
    "吐": {"pinyin": "tǔ", "meaning": "吐出；呕吐"},
    "吕": {"pinyin": "lǚ", "meaning": "吕氏；姓氏"},
    "吊": {"pinyin": "diào", "meaning": "吊起；悬挂"},
    
    # 感官类
    "吸": {"pinyin": "xī", "meaning": "吸收；吸气"},
    "吗": {"pinyin": "ma", "meaning": "吗？；疑问"},
    "吆": {"pinyin": "yāo", "meaning": "吆喝；叫卖"},
    "屹": {"pinyin": "yì", "meaning": "屹立；挺立"},
    "帆": {"pinyin": "fān", "meaning": "帆船；船帆"},
    "岂": {"pinyin": "qǐ", "meaning": "岂能；难道"},
    "朱": {"pinyin": "zhū", "meaning": "朱红；姓氏"},
    "廷": {"pinyin": "tíng", "meaning": "朝廷；宫廷"},
    "迁": {"pinyin": "qiān", "meaning": "迁移；搬家"},
    "乔": {"pinyin": "qiáo", "meaning": "乔木；高大"},
    
    # 更多字符
    "迄": {"pinyin": "qì", "meaning": "迄今；到现在"},
    "乒": {"pinyin": "pīng", "meaning": "乒乓；球类"},
    "乓": {"pinyin": "pāng", "meaning": "乒乓；球类"},
    "伏": {"pinyin": "fú", "meaning": "伏击；趴下"},
    "优": {"pinyin": "yōu", "meaning": "优秀；优良"},
    "臼": {"pinyin": "jiù", "meaning": "臼齿；石臼"},
    "伐": {"pinyin": "fá", "meaning": "伐木；砍伐"},
    "延": {"pinyin": "yán", "meaning": "延长；延迟"},
    "仲": {"pinyin": "zhòng", "meaning": "仲夏；中间"},
    "伦": {"pinyin": "lún", "meaning": "伦理；道德"},
    
    # 人物类
    "仰": {"pinyin": "yǎng", "meaning": "仰望；仰视"},
    "伊": {"pinyin": "yī", "meaning": "伊人；她"},
    "杀": {"pinyin": "shā", "meaning": "杀死；杀害"},
    "企": {"pinyin": "qǐ", "meaning": "企业；企图"},
    "伞": {"pinyin": "sǎn", "meaning": "雨伞；保护"},
    "肋": {"pinyin": "lèi", "meaning": "肋骨；胸肋"},
    "危": {"pinyin": "wēi", "meaning": "危险；危机"},
    "旬": {"pinyin": "xún", "meaning": "旬日；十天"},
    "旨": {"pinyin": "zhǐ", "meaning": "旨意；宗旨"},
    "旭": {"pinyin": "xù", "meaning": "旭日；朝阳"},
    
    # 地理类
    "匈": {"pinyin": "xiōng", "meaning": "匈奴；胸部"},
    "冲": {"pinyin": "chōng", "meaning": "冲击；冲洗"},
    "妆": {"pinyin": "zhuāng", "meaning": "化妆；装扮"},
    "亦": {"pinyin": "yì", "meaning": "亦是；也是"},
    "刘": {"pinyin": "liú", "meaning": "刘氏；姓氏"},
    "亥": {"pinyin": "hài", "meaning": "亥时；地支"},
    "妄": {"pinyin": "wàng", "meaning": "妄想；胡乱"},
    "闭": {"pinyin": "bì", "meaning": "闭合；关闭"},
    "闯": {"pinyin": "chuǎng", "meaning": "闯入；冲撞"},
    "并": {"pinyin": "bìng", "meaning": "并且；合并"},
    
    # 液体类
    "汗": {"pinyin": "hàn", "meaning": "汗水；出汗"},
    "汛": {"pinyin": "xùn", "meaning": "汛期；洪水"},
    "汝": {"pinyin": "rǔ", "meaning": "汝等；你"},
    "宅": {"pinyin": "zhái", "meaning": "宅院；住宅"},
    "讳": {"pinyin": "huì", "meaning": "讳言；忌讳"},
    "军": {"pinyin": "jūn", "meaning": "军队；军人"},
    "讶": {"pinyin": "yà", "meaning": "讶异；惊讶"},
    "讹": {"pinyin": "é", "meaning": "讹传；错误"},
    "讼": {"pinyin": "sòng", "meaning": "讼事；诉讼"},
    "讽": {"pinyin": "fěng", "meaning": "讽刺；嘲讽"},
    
    # 决策类
    "诀": {"pinyin": "jué", "meaning": "诀窍；秘诀"},
    "迅": {"pinyin": "xùn", "meaning": "迅速；快速"},
    "尽": {"pinyin": "jìn", "meaning": "尽力；完尽"},
    "弛": {"pinyin": "chí", "meaning": "弛缓；松弛"},
    "阵": {"pinyin": "zhèn", "meaning": "阵地；阵容"},
    "奸": {"pinyin": "jiān", "meaning": "奸诈；坏人"},
    "如": {"pinyin": "rú", "meaning": "如果；好像"},
    "妇": {"pinyin": "fù", "meaning": "妇女；夫妇"},
    "妃": {"pinyin": "fēi", "meaning": "妃子；王妃"},
    "羽": {"pinyin": "yǔ", "meaning": "羽毛；翅膀"},
    
    # 更多常用字
    "多": {"pinyin": "duō", "meaning": "多少；很多"},
    "夺": {"pinyin": "duó", "meaning": "夺取；抢夺"},
    "奇": {"pinyin": "qí", "meaning": "奇怪；奇特"},
    "奈": {"pinyin": "nài", "meaning": "奈何；无奈"},
    "奄": {"pinyin": "yǎn", "meaning": "奄奄；气息微弱"},
    "尖": {"pinyin": "jiān", "meaning": "尖锐；尖端"},
    "尘": {"pinyin": "chén", "meaning": "尘土；灰尘"},
    "当": {"pinyin": "dāng", "meaning": "当时；应当"},
    "尬": {"pinyin": "gà", "meaning": "尴尬；难堪"},
    "尴": {"pinyin": "gān", "meaning": "尴尬；窘迫"},
    
    # 工具类
    "屿": {"pinyin": "yǔ", "meaning": "岛屿；小岛"},
    "岳": {"pinyin": "yuè", "meaning": "岳父；高山"},
    "岸": {"pinyin": "àn", "meaning": "岸边；河岸"},
    "岩": {"pinyin": "yán", "meaning": "岩石；山岩"},
    "岭": {"pinyin": "lǐng", "meaning": "山岭；岭南"},
    "岗": {"pinyin": "gǎng", "meaning": "岗位；山岗"},
    "岔": {"pinyin": "chà", "meaning": "岔路；分叉"},
    "岚": {"pinyin": "lán", "meaning": "岚气；山雾"},
    "岛": {"pinyin": "dǎo", "meaning": "岛屿；海岛"},
    "峡": {"pinyin": "xiá", "meaning": "峡谷；海峡"},
    
    # 建筑类
    "峰": {"pinyin": "fēng", "meaning": "山峰；高峰"},
    "崇": {"pinyin": "chóng", "meaning": "崇高；崇拜"},
    "崎": {"pinyin": "qí", "meaning": "崎岖；不平"},
    "崩": {"pinyin": "bēng", "meaning": "崩塌；崩溃"},
    "嵌": {"pinyin": "qiàn", "meaning": "嵌入；镶嵌"},
    "巍": {"pinyin": "wēi", "meaning": "巍峨；高大"},
    "巨": {"pinyin": "jù", "meaning": "巨大；巨人"},
    "巧": {"pinyin": "qiǎo", "meaning": "巧妙；技巧"},
    "巫": {"pinyin": "wū", "meaning": "巫师；巫术"},
    "差": {"pinyin": "chā", "meaning": "差别；差距"},
}

def batch_update_characters_30():
    """第三十批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_30_CHARACTERS.items():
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
    print("开始第三十批批量更新一级汉字数据...")
    success = batch_update_characters_30()
    if success:
        print("第三十批批量更新完成！")
    else:
        print("第三十批批量更新失败！")
