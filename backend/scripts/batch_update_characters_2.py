#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第二批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第二批常用汉字数据
BATCH_2_CHARACTERS = {
    # 更多基础汉字
    "土": {"pinyin": "tǔ", "meaning": "土地；泥土"},
    "木": {"pinyin": "mù", "meaning": "木头；树木"},
    "金": {"pinyin": "jīn", "meaning": "金子；金属"},
    "竹": {"pinyin": "zhú", "meaning": "竹子；竹类"},
    "丝": {"pinyin": "sī", "meaning": "丝绸；丝线"},
    "麻": {"pinyin": "má", "meaning": "麻；麻布"},
    "棉": {"pinyin": "mián", "meaning": "棉花；棉布"},
    "布": {"pinyin": "bù", "meaning": "布料；布匹"},
    "线": {"pinyin": "xiàn", "meaning": "线；线条"},
    "绳": {"pinyin": "shéng", "meaning": "绳子；绳索"},
    
    # 更多数字和量词
    "百": {"pinyin": "bǎi", "meaning": "一百；很多"},
    "千": {"pinyin": "qiān", "meaning": "一千；很多"},
    "万": {"pinyin": "wàn", "meaning": "一万；很多"},
    "亿": {"pinyin": "yì", "meaning": "一亿；很多"},
    "零": {"pinyin": "líng", "meaning": "零；没有"},
    "第": {"pinyin": "dì", "meaning": "第一；序数"},
    "次": {"pinyin": "cì", "meaning": "次数；一次"},
    "遍": {"pinyin": "biàn", "meaning": "一遍；全部"},
    "回": {"pinyin": "huí", "meaning": "回来；一回"},
    "趟": {"pinyin": "tàng", "meaning": "一趟；来回"},
    
    # 更多时间词汇
    "秒": {"pinyin": "miǎo", "meaning": "秒钟；很短"},
    "刻": {"pinyin": "kè", "meaning": "一刻；时刻"},
    "点": {"pinyin": "diǎn", "meaning": "点钟；一点"},
    "钟": {"pinyin": "zhōng", "meaning": "钟表；时钟"},
    "表": {"pinyin": "biǎo", "meaning": "手表；表格"},
    "早": {"pinyin": "zǎo", "meaning": "早晨；很早"},
    "晚": {"pinyin": "wǎn", "meaning": "晚上；很晚"},
    "夜": {"pinyin": "yè", "meaning": "夜晚；黑夜"},
    "昼": {"pinyin": "zhòu", "meaning": "白天；白昼"},
    "晨": {"pinyin": "chén", "meaning": "早晨；清晨"},
    
    # 更多方位和位置
    "里": {"pinyin": "lǐ", "meaning": "里面；距离"},
    "外": {"pinyin": "wài", "meaning": "外面；外国"},
    "内": {"pinyin": "nèi", "meaning": "里面；内部"},
    "边": {"pinyin": "biān", "meaning": "边缘；旁边"},
    "侧": {"pinyin": "cè", "meaning": "侧面；旁侧"},
    "角": {"pinyin": "jiǎo", "meaning": "角落；角度"},
    "处": {"pinyin": "chù", "meaning": "地方；处所"},
    "所": {"pinyin": "suǒ", "meaning": "地方；所在"},
    "场": {"pinyin": "chǎng", "meaning": "场所；广场"},
    "地": {"pinyin": "dì", "meaning": "地方；土地"},
    
    # 更多动作词汇
    "拿": {"pinyin": "ná", "meaning": "拿；取"},
    "放": {"pinyin": "fàng", "meaning": "放；放置"},
    "给": {"pinyin": "gěi", "meaning": "给；给予"},
    "要": {"pinyin": "yào", "meaning": "要；需要"},
    "用": {"pinyin": "yòng", "meaning": "使用；用"},
    "做": {"pinyin": "zuò", "meaning": "做；制作"},
    "造": {"pinyin": "zào", "meaning": "制造；建造"},
    "建": {"pinyin": "jiàn", "meaning": "建设；建造"},
    "修": {"pinyin": "xiū", "meaning": "修理；修建"},
    "破": {"pinyin": "pò", "meaning": "破坏；破碎"},
    "洗": {"pinyin": "xǐ", "meaning": "洗；清洗"},
    "刷": {"pinyin": "shuā", "meaning": "刷；刷洗"},
    "擦": {"pinyin": "cā", "meaning": "擦；擦拭"},
    "扫": {"pinyin": "sǎo", "meaning": "扫；清扫"},
    "拖": {"pinyin": "tuō", "meaning": "拖；拖拉"},
    
    # 更多形容词
    "美": {"pinyin": "měi", "meaning": "美丽；美好"},
    "丑": {"pinyin": "chǒu", "meaning": "丑陋；难看"},
    "胖": {"pinyin": "pàng", "meaning": "胖；肥胖"},
    "瘦": {"pinyin": "shòu", "meaning": "瘦；瘦弱"},
    "强": {"pinyin": "qiáng", "meaning": "强壮；强大"},
    "弱": {"pinyin": "ruò", "meaning": "弱小；虚弱"},
    "粗": {"pinyin": "cū", "meaning": "粗；粗糙"},
    "细": {"pinyin": "xì", "meaning": "细；细小"},
    "厚": {"pinyin": "hòu", "meaning": "厚；厚实"},
    "薄": {"pinyin": "báo", "meaning": "薄；单薄"},
    "深": {"pinyin": "shēn", "meaning": "深；深度"},
    "浅": {"pinyin": "qiǎn", "meaning": "浅；浅显"},
    "宽": {"pinyin": "kuān", "meaning": "宽；宽阔"},
    "窄": {"pinyin": "zhǎi", "meaning": "窄；狭窄"},
    "远": {"pinyin": "yuǎn", "meaning": "远；遥远"},
    "近": {"pinyin": "jìn", "meaning": "近；接近"},
    
    # 更多颜色
    "紫": {"pinyin": "zǐ", "meaning": "紫色；紫的"},
    "粉": {"pinyin": "fěn", "meaning": "粉色；粉红"},
    "灰": {"pinyin": "huī", "meaning": "灰色；灰的"},
    "棕": {"pinyin": "zōng", "meaning": "棕色；褐色"},
    "橙": {"pinyin": "chéng", "meaning": "橙色；橘色"},
    "青": {"pinyin": "qīng", "meaning": "青色；蓝绿"},
    "银": {"pinyin": "yín", "meaning": "银色；银子"},
    "铜": {"pinyin": "tóng", "meaning": "铜色；铜"},
    "亮": {"pinyin": "liàng", "meaning": "亮；明亮"},
    "暗": {"pinyin": "àn", "meaning": "暗；黑暗"},
    
    # 更多动物
    "鸡": {"pinyin": "jī", "meaning": "鸡；公鸡"},
    "鸭": {"pinyin": "yā", "meaning": "鸭子；鸭"},
    "鹅": {"pinyin": "é", "meaning": "鹅；大鹅"},
    "兔": {"pinyin": "tù", "meaning": "兔子；小兔"},
    "鼠": {"pinyin": "shǔ", "meaning": "老鼠；鼠类"},
    "蛇": {"pinyin": "shé", "meaning": "蛇；毒蛇"},
    "龙": {"pinyin": "lóng", "meaning": "龙；神龙"},
    "凤": {"pinyin": "fèng", "meaning": "凤凰；神鸟"},
    "蜂": {"pinyin": "fēng", "meaning": "蜜蜂；蜂蜜"},
    "蝶": {"pinyin": "dié", "meaning": "蝴蝶；彩蝶"},
    "虫": {"pinyin": "chóng", "meaning": "虫子；昆虫"},
    "蚁": {"pinyin": "yǐ", "meaning": "蚂蚁；工蚁"},
    "蛙": {"pinyin": "wā", "meaning": "青蛙；蛙类"},
    "龟": {"pinyin": "guī", "meaning": "乌龟；龟类"},
    "蟹": {"pinyin": "xiè", "meaning": "螃蟹；蟹类"},
    
    # 更多植物
    "松": {"pinyin": "sōng", "meaning": "松树；松木"},
    "柏": {"pinyin": "bǎi", "meaning": "柏树；柏木"},
    "柳": {"pinyin": "liǔ", "meaning": "柳树；柳条"},
    "桃": {"pinyin": "táo", "meaning": "桃子；桃树"},
    "李": {"pinyin": "lǐ", "meaning": "李子；李树"},
    "梨": {"pinyin": "lí", "meaning": "梨子；梨树"},
    "枣": {"pinyin": "zǎo", "meaning": "枣子；枣树"},
    "葡": {"pinyin": "pú", "meaning": "葡萄；葡萄树"},
    "萄": {"pinyin": "táo", "meaning": "葡萄；果实"},
    "瓜": {"pinyin": "guā", "meaning": "瓜；西瓜"},
    "豆": {"pinyin": "dòu", "meaning": "豆子；豆类"},
    "芽": {"pinyin": "yá", "meaning": "芽；嫩芽"},
    "苗": {"pinyin": "miáo", "meaning": "苗；幼苗"},
    "秧": {"pinyin": "yāng", "meaning": "秧苗；稻秧"},
    "稻": {"pinyin": "dào", "meaning": "稻子；水稻"},
    
    # 更多食物
    "粮": {"pinyin": "liáng", "meaning": "粮食；谷物"},
    "谷": {"pinyin": "gǔ", "meaning": "谷物；五谷"},
    "麦": {"pinyin": "mài", "meaning": "麦子；小麦"},
    "豆": {"pinyin": "dòu", "meaning": "豆子；豆类"},
    "薯": {"pinyin": "shǔ", "meaning": "薯类；红薯"},
    "芋": {"pinyin": "yù", "meaning": "芋头；芋类"},
    "萝": {"pinyin": "luó", "meaning": "萝卜；胡萝卜"},
    "卜": {"pinyin": "bo", "meaning": "萝卜；卜"},
    "葱": {"pinyin": "cōng", "meaning": "葱；大葱"},
    "蒜": {"pinyin": "suàn", "meaning": "蒜；大蒜"},
    "姜": {"pinyin": "jiāng", "meaning": "姜；生姜"},
    "椒": {"pinyin": "jiāo", "meaning": "辣椒；胡椒"},
    "醋": {"pinyin": "cù", "meaning": "醋；酸醋"},
    "酱": {"pinyin": "jiàng", "meaning": "酱；调料"},
    "料": {"pinyin": "liào", "meaning": "材料；调料"},
    
    # 更多工具
    "针": {"pinyin": "zhēn", "meaning": "针；缝针"},
    "线": {"pinyin": "xiàn", "meaning": "线；丝线"},
    "剪": {"pinyin": "jiǎn", "meaning": "剪刀；剪切"},
    "尺": {"pinyin": "chǐ", "meaning": "尺子；长度"},
    "规": {"pinyin": "guī", "meaning": "规则；圆规"},
    "钉": {"pinyin": "dīng", "meaning": "钉子；钉住"},
    "钩": {"pinyin": "gōu", "meaning": "钩子；钩住"},
    "绳": {"pinyin": "shéng", "meaning": "绳子；绳索"},
    "网": {"pinyin": "wǎng", "meaning": "网；网络"},
    "篮": {"pinyin": "lán", "meaning": "篮子；篮筐"},
    "桶": {"pinyin": "tǒng", "meaning": "桶；水桶"},
    "盆": {"pinyin": "pén", "meaning": "盆；脸盆"},
    "碗": {"pinyin": "wǎn", "meaning": "碗；饭碗"},
    "盘": {"pinyin": "pán", "meaning": "盘子；盘"},
    "杯": {"pinyin": "bēi", "meaning": "杯子；茶杯"},
    
    # 更多建筑和家具
    "墙": {"pinyin": "qiáng", "meaning": "墙壁；围墙"},
    "顶": {"pinyin": "dīng", "meaning": "屋顶；顶部"},
    "底": {"pinyin": "dǐ", "meaning": "底部；底下"},
    "层": {"pinyin": "céng", "meaning": "层；楼层"},
    "阶": {"pinyin": "jiē", "meaning": "台阶；阶梯"},
    "梯": {"pinyin": "tī", "meaning": "梯子；楼梯"},
    "柱": {"pinyin": "zhù", "meaning": "柱子；支柱"},
    "梁": {"pinyin": "liáng", "meaning": "梁；房梁"},
    "瓦": {"pinyin": "wǎ", "meaning": "瓦片；屋瓦"},
    "砖": {"pinyin": "zhuān", "meaning": "砖；砖块"},
    "石": {"pinyin": "shí", "meaning": "石头；岩石"},
    "沙": {"pinyin": "shā", "meaning": "沙子；沙土"},
    "泥": {"pinyin": "ní", "meaning": "泥土；泥巴"},
    "灰": {"pinyin": "huī", "meaning": "灰；石灰"},
    "漆": {"pinyin": "qī", "meaning": "油漆；涂漆"},
}

def batch_update_characters_2():
    """第二批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_2_CHARACTERS.items():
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
    print("开始第二批批量更新一级汉字数据...")
    success = batch_update_characters_2()
    if success:
        print("第二批批量更新完成！")
    else:
        print("第二批批量更新失败！")
