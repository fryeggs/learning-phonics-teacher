#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第四批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第四批常用汉字数据
BATCH_4_CHARACTERS = {
    # 更多基础汉字
    "和": {"pinyin": "hé", "meaning": "和谐；和平"},
    "与": {"pinyin": "yǔ", "meaning": "和；给予"},
    "及": {"pinyin": "jí", "meaning": "以及；到达"},
    "或": {"pinyin": "huò", "meaning": "或者；也许"},
    "但": {"pinyin": "dàn", "meaning": "但是；只是"},
    "而": {"pinyin": "ér", "meaning": "而且；然而"},
    "且": {"pinyin": "qiě", "meaning": "而且；暂且"},
    "若": {"pinyin": "ruò", "meaning": "如果；好像"},
    "则": {"pinyin": "zé", "meaning": "则；规则"},
    "因": {"pinyin": "yīn", "meaning": "因为；原因"},
    
    # 更多动词
    "是": {"pinyin": "shì", "meaning": "是；正确"},
    "有": {"pinyin": "yǒu", "meaning": "有；拥有"},
    "在": {"pinyin": "zài", "meaning": "在；存在"},
    "为": {"pinyin": "wéi", "meaning": "为了；成为"},
    "到": {"pinyin": "dào", "meaning": "到达；到了"},
    "从": {"pinyin": "cóng", "meaning": "从；跟从"},
    "向": {"pinyin": "xiàng", "meaning": "向；朝向"},
    "往": {"pinyin": "wǎng", "meaning": "往；前往"},
    "过": {"pinyin": "guò", "meaning": "过去；经过"},
    "进": {"pinyin": "jìn", "meaning": "进入；前进"},
    
    # 更多形容词
    "真": {"pinyin": "zhēn", "meaning": "真实；真的"},
    "假": {"pinyin": "jiǎ", "meaning": "假的；虚假"},
    "对": {"pinyin": "duì", "meaning": "对的；正确"},
    "错": {"pinyin": "cuò", "meaning": "错误；不对"},
    "正": {"pinyin": "zhèng", "meaning": "正确；正直"},
    "反": {"pinyin": "fǎn", "meaning": "相反；反对"},
    "同": {"pinyin": "tóng", "meaning": "相同；一起"},
    "异": {"pinyin": "yì", "meaning": "不同；奇异"},
    "单": {"pinyin": "dān", "meaning": "单独；简单"},
    "双": {"pinyin": "shuāng", "meaning": "双；一对"},
    
    # 更多数字和量词
    "零": {"pinyin": "líng", "meaning": "零；没有"},
    "壹": {"pinyin": "yī", "meaning": "一（大写）"},
    "贰": {"pinyin": "èr", "meaning": "二（大写）"},
    "叁": {"pinyin": "sān", "meaning": "三（大写）"},
    "肆": {"pinyin": "sì", "meaning": "四（大写）"},
    "伍": {"pinyin": "wǔ", "meaning": "五（大写）"},
    "陆": {"pinyin": "liù", "meaning": "六（大写）"},
    "柒": {"pinyin": "qī", "meaning": "七（大写）"},
    "捌": {"pinyin": "bā", "meaning": "八（大写）"},
    "玖": {"pinyin": "jiǔ", "meaning": "九（大写）"},
    
    # 更多职业和身份
    "师": {"pinyin": "shī", "meaning": "老师；师傅"},
    "生": {"pinyin": "shēng", "meaning": "学生；生命"},
    "员": {"pinyin": "yuán", "meaning": "员工；成员"},
    "长": {"pinyin": "zhǎng", "meaning": "长官；成长"},
    "官": {"pinyin": "guān", "meaning": "官员；政府"},
    "民": {"pinyin": "mín", "meaning": "人民；民众"},
    "兵": {"pinyin": "bīng", "meaning": "士兵；军人"},
    "警": {"pinyin": "jǐng", "meaning": "警察；警告"},
    "医": {"pinyin": "yī", "meaning": "医生；医疗"},
    "护": {"pinyin": "hù", "meaning": "护士；保护"},
    
    # 更多学科和知识
    "文": {"pinyin": "wén", "meaning": "文字；文化"},
    "理": {"pinyin": "lǐ", "meaning": "道理；物理"},
    "史": {"pinyin": "shǐ", "meaning": "历史；史书"},
    "地": {"pinyin": "dì", "meaning": "地理；土地"},
    "数": {"pinyin": "shù", "meaning": "数学；数字"},
    "语": {"pinyin": "yǔ", "meaning": "语言；说话"},
    "英": {"pinyin": "yīng", "meaning": "英语；英雄"},
    "音": {"pinyin": "yīn", "meaning": "音乐；声音"},
    "体": {"pinyin": "tǐ", "meaning": "体育；身体"},
    "美": {"pinyin": "měi", "meaning": "美术；美丽"},
    
    # 更多生活用品
    "床": {"pinyin": "chuáng", "meaning": "床；睡觉"},
    "被": {"pinyin": "bèi", "meaning": "被子；被动"},
    "枕": {"pinyin": "zhěn", "meaning": "枕头；枕着"},
    "毯": {"pinyin": "tǎn", "meaning": "毯子；地毯"},
    "席": {"pinyin": "xí", "meaning": "席子；座席"},
    "帘": {"pinyin": "lián", "meaning": "窗帘；门帘"},
    "灯": {"pinyin": "dēng", "meaning": "灯；照明"},
    "扇": {"pinyin": "shàn", "meaning": "扇子；电扇"},
    "镜": {"pinyin": "jìng", "meaning": "镜子；眼镜"},
    "梳": {"pinyin": "shū", "meaning": "梳子；梳头"},
    
    # 更多厨房用品
    "锅": {"pinyin": "guō", "meaning": "锅；炒锅"},
    "勺": {"pinyin": "sháo", "meaning": "勺子；汤勺"},
    "铲": {"pinyin": "chǎn", "meaning": "铲子；锅铲"},
    "刀": {"pinyin": "dāo", "meaning": "刀；菜刀"},
    "叉": {"pinyin": "chā", "meaning": "叉子；分叉"},
    "筷": {"pinyin": "kuài", "meaning": "筷子；快"},
    "瓶": {"pinyin": "píng", "meaning": "瓶子；水瓶"},
    "罐": {"pinyin": "guàn", "meaning": "罐子；罐头"},
    "壶": {"pinyin": "hú", "meaning": "茶壶；水壶"},
    "缸": {"pinyin": "gāng", "meaning": "水缸；鱼缸"},
    
    # 更多交通工具
    "车": {"pinyin": "chē", "meaning": "汽车；车辆"},
    "船": {"pinyin": "chuán", "meaning": "船；轮船"},
    "机": {"pinyin": "jī", "meaning": "飞机；机器"},
    "艇": {"pinyin": "tǐng", "meaning": "小艇；游艇"},
    "舟": {"pinyin": "zhōu", "meaning": "小船；舟船"},
    "筏": {"pinyin": "fá", "meaning": "竹筏；木筏"},
    "轿": {"pinyin": "jiào", "meaning": "轿车；花轿"},
    "货": {"pinyin": "huò", "meaning": "货车；货物"},
    "客": {"pinyin": "kè", "meaning": "客车；客人"},
    "班": {"pinyin": "bān", "meaning": "班车；班级"},
    
    # 更多地理词汇
    "省": {"pinyin": "shěng", "meaning": "省；节省"},
    "市": {"pinyin": "shì", "meaning": "城市；市场"},
    "县": {"pinyin": "xiàn", "meaning": "县；县城"},
    "镇": {"pinyin": "zhèn", "meaning": "镇；城镇"},
    "村": {"pinyin": "cūn", "meaning": "村庄；农村"},
    "乡": {"pinyin": "xiāng", "meaning": "乡村；家乡"},
    "区": {"pinyin": "qū", "meaning": "区域；地区"},
    "州": {"pinyin": "zhōu", "meaning": "州；九州"},
    "府": {"pinyin": "fǔ", "meaning": "府；政府"},
    "都": {"pinyin": "dū", "meaning": "都市；首都"},
    
    # 更多建筑词汇
    "宫": {"pinyin": "gōng", "meaning": "宫殿；皇宫"},
    "殿": {"pinyin": "diàn", "meaning": "殿堂；宫殿"},
    "庙": {"pinyin": "miào", "meaning": "庙宇；寺庙"},
    "寺": {"pinyin": "sì", "meaning": "寺院；寺庙"},
    "塔": {"pinyin": "tǎ", "meaning": "塔；宝塔"},
    "亭": {"pinyin": "tíng", "meaning": "亭子；凉亭"},
    "阁": {"pinyin": "gé", "meaning": "阁楼；楼阁"},
    "台": {"pinyin": "tái", "meaning": "台子；舞台"},
    "坛": {"pinyin": "tán", "meaning": "祭坛；坛子"},
    "坊": {"pinyin": "fāng", "meaning": "坊间；作坊"},
    
    # 更多自然词汇
    "江": {"pinyin": "jiāng", "meaning": "江河；长江"},
    "河": {"pinyin": "hé", "meaning": "河流；黄河"},
    "湖": {"pinyin": "hú", "meaning": "湖泊；湖水"},
    "海": {"pinyin": "hǎi", "meaning": "海洋；大海"},
    "洋": {"pinyin": "yáng", "meaning": "海洋；太平洋"},
    "池": {"pinyin": "chí", "meaning": "池塘；水池"},
    "塘": {"pinyin": "táng", "meaning": "池塘；鱼塘"},
    "井": {"pinyin": "jǐng", "meaning": "水井；井口"},
    "泉": {"pinyin": "quán", "meaning": "泉水；温泉"},
    "溪": {"pinyin": "xī", "meaning": "小溪；溪流"},
    
    # 更多植物词汇
    "松": {"pinyin": "sōng", "meaning": "松树；松木"},
    "柏": {"pinyin": "bǎi", "meaning": "柏树；柏木"},
    "柳": {"pinyin": "liǔ", "meaning": "柳树；柳条"},
    "槐": {"pinyin": "huái", "meaning": "槐树；国槐"},
    "梧": {"pinyin": "wú", "meaning": "梧桐；梧桐树"},
    "桐": {"pinyin": "tóng", "meaning": "桐树；梧桐"},
    "榆": {"pinyin": "yú", "meaning": "榆树；榆木"},
    "杨": {"pinyin": "yáng", "meaning": "杨树；白杨"},
    "桦": {"pinyin": "huà", "meaning": "桦树；白桦"},
    "枫": {"pinyin": "fēng", "meaning": "枫树；枫叶"},
    
    # 更多动物词汇
    "虎": {"pinyin": "hǔ", "meaning": "老虎；虎威"},
    "狼": {"pinyin": "láng", "meaning": "狼；野狼"},
    "熊": {"pinyin": "xióng", "meaning": "熊；狗熊"},
    "鹿": {"pinyin": "lù", "meaning": "鹿；梅花鹿"},
    "象": {"pinyin": "xiàng", "meaning": "大象；象牙"},
    "猴": {"pinyin": "hóu", "meaning": "猴子；猴"},
    "狐": {"pinyin": "hú", "meaning": "狐狸；狐"},
    "豹": {"pinyin": "bào", "meaning": "豹子；花豹"},
    "狮": {"pinyin": "shī", "meaning": "狮子；狮王"},
    "豺": {"pinyin": "chái", "meaning": "豺狼；豺"},
    
    # 更多鸟类词汇
    "鹰": {"pinyin": "yīng", "meaning": "老鹰；雄鹰"},
    "雁": {"pinyin": "yàn", "meaning": "大雁；雁群"},
    "燕": {"pinyin": "yàn", "meaning": "燕子；小燕"},
    "鸽": {"pinyin": "gē", "meaning": "鸽子；和平鸽"},
    "鹤": {"pinyin": "hè", "meaning": "仙鹤；白鹤"},
    "鹊": {"pinyin": "què", "meaning": "喜鹊；鹊桥"},
    "鸦": {"pinyin": "yā", "meaning": "乌鸦；鸦片"},
    "鹦": {"pinyin": "yīng", "meaning": "鹦鹉；鹦哥"},
    "鹉": {"pinyin": "wǔ", "meaning": "鹦鹉；鹉"},
    "凤": {"pinyin": "fèng", "meaning": "凤凰；神鸟"},
    
    # 更多昆虫词汇
    "蜂": {"pinyin": "fēng", "meaning": "蜜蜂；蜂蜜"},
    "蝶": {"pinyin": "dié", "meaning": "蝴蝶；彩蝶"},
    "蛾": {"pinyin": "é", "meaning": "飞蛾；蛾子"},
    "蜻": {"pinyin": "qīng", "meaning": "蜻蜓；蜻"},
    "蜓": {"pinyin": "tíng", "meaning": "蜻蜓；蜓"},
    "蚊": {"pinyin": "wén", "meaning": "蚊子；蚊虫"},
    "蝇": {"pinyin": "yíng", "meaning": "苍蝇；蝇"},
    "蚂": {"pinyin": "mǎ", "meaning": "蚂蚁；蚂"},
    "蚱": {"pinyin": "zhà", "meaning": "蚱蜢；蚱"},
    "蜢": {"pinyin": "měng", "meaning": "蚱蜢；蜢"},
}

def batch_update_characters_4():
    """第四批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_4_CHARACTERS.items():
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
    print("开始第四批批量更新一级汉字数据...")
    success = batch_update_characters_4()
    if success:
        print("第四批批量更新完成！")
    else:
        print("第四批批量更新失败！")
