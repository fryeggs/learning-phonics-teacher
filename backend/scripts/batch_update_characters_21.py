#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第二十一批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第二十一批常用汉字数据
BATCH_21_CHARACTERS = {
    # 更多基础汉字
    "春": {"pinyin": "chūn", "meaning": "春天；春季"},
    "夏": {"pinyin": "xià", "meaning": "夏天；夏季"},
    "秋": {"pinyin": "qiū", "meaning": "秋天；秋季"},
    "冬": {"pinyin": "dōng", "meaning": "冬天；冬季"},
    "季": {"pinyin": "jì", "meaning": "季节；四季"},
    "节": {"pinyin": "jié", "meaning": "季节；节日"},
    "暖": {"pinyin": "nuǎn", "meaning": "温暖；暖和"},
    "热": {"pinyin": "rè", "meaning": "炎热；热情"},
    "凉": {"pinyin": "liáng", "meaning": "凉爽；凉快"},
    "冷": {"pinyin": "lěng", "meaning": "寒冷；冷淡"},
    
    # 更多天气词汇
    "寒": {"pinyin": "hán", "meaning": "寒冷；严寒"},
    "冰": {"pinyin": "bīng", "meaning": "冰雪；结冰"},
    "雪": {"pinyin": "xuě", "meaning": "冰雪；下雪"},
    "霜": {"pinyin": "shuāng", "meaning": "霜冻；白霜"},
    "露": {"pinyin": "lù", "meaning": "露水；露珠"},
    "雾": {"pinyin": "wù", "meaning": "雾气；迷雾"},
    "云": {"pinyin": "yún", "meaning": "云朵；白云"},
    "朵": {"pinyin": "duǒ", "meaning": "云朵；花朵"},
    "阴": {"pinyin": "yīn", "meaning": "阴天；阴暗"},
    "晴": {"pinyin": "qíng", "meaning": "晴天；晴朗"},
    
    # 更多天空词汇
    "朗": {"pinyin": "lǎng", "meaning": "晴朗；开朗"},
    "开": {"pinyin": "kāi", "meaning": "开朗；开心"},
    "心": {"pinyin": "xīn", "meaning": "开心；心情"},
    "情": {"pinyin": "qíng", "meaning": "心情；感情"},
    "绪": {"pinyin": "xù", "meaning": "情绪；思绪"},
    "思": {"pinyin": "sī", "meaning": "思绪；思考"},
    "虑": {"pinyin": "lǜ", "meaning": "思虑；考虑"},
    "想": {"pinyin": "xiǎng", "meaning": "思想；想念"},
    "念": {"pinyin": "niàn", "meaning": "想念；念书"},
    "忆": {"pinyin": "yì", "meaning": "回忆；记忆"},
    
    # 更多记忆词汇
    "记": {"pinyin": "jì", "meaning": "记忆；记录"},
    "录": {"pinyin": "lù", "meaning": "记录；录音"},
    "音": {"pinyin": "yīn", "meaning": "录音；声音"},
    "响": {"pinyin": "xiǎng", "meaning": "响声；响亮"},
    "亮": {"pinyin": "liàng", "meaning": "响亮；明亮"},
    "暗": {"pinyin": "àn", "meaning": "明暗；黑暗"},
    "黑": {"pinyin": "hēi", "meaning": "黑暗；黑色"},
    "白": {"pinyin": "bái", "meaning": "黑白；白色"},
    "灰": {"pinyin": "huī", "meaning": "灰色；灰尘"},
    "彩": {"pinyin": "cǎi", "meaning": "彩色；色彩"},
    
    # 更多颜色词汇
    "红": {"pinyin": "hóng", "meaning": "红色；红旗"},
    "绿": {"pinyin": "lǜ", "meaning": "绿色；绿叶"},
    "蓝": {"pinyin": "lán", "meaning": "蓝色；蓝天"},
    "黄": {"pinyin": "huáng", "meaning": "黄色；黄金"},
    "紫": {"pinyin": "zǐ", "meaning": "紫色；紫花"},
    "粉": {"pinyin": "fěn", "meaning": "粉色；面粉"},
    "橙": {"pinyin": "chéng", "meaning": "橙色；橙子"},
    "棕": {"pinyin": "zōng", "meaning": "棕色；棕榈"},
    "银": {"pinyin": "yín", "meaning": "银色；银子"},
    "金": {"pinyin": "jīn", "meaning": "金色；黄金"},
    
    # 更多金属词汇
    "铜": {"pinyin": "tóng", "meaning": "铜器；青铜"},
    "铁": {"pinyin": "tiě", "meaning": "铁器；钢铁"},
    "钢": {"pinyin": "gāng", "meaning": "钢铁；钢笔"},
    "铝": {"pinyin": "lǚ", "meaning": "铝合金；铝箔"},
    "锌": {"pinyin": "xīn", "meaning": "锌片；锌合金"},
    "锡": {"pinyin": "xī", "meaning": "锡纸；锡器"},
    "铅": {"pinyin": "qiān", "meaning": "铅笔；铅丝"},
    "汞": {"pinyin": "gǒng", "meaning": "水银；汞柱"},
    "镍": {"pinyin": "niè", "meaning": "镍币；镍合金"},
    "钛": {"pinyin": "tài", "meaning": "钛合金；钛金"},
    
    # 更多材料词汇
    "塑": {"pinyin": "sù", "meaning": "塑料；塑造"},
    "料": {"pinyin": "liào", "meaning": "塑料；材料"},
    "胶": {"pinyin": "jiāo", "meaning": "胶水；橡胶"},
    "橡": {"pinyin": "xiàng", "meaning": "橡胶；橡树"},
    "皮": {"pinyin": "pí", "meaning": "皮革；皮肤"},
    "革": {"pinyin": "gé", "meaning": "皮革；革命"},
    "布": {"pinyin": "bù", "meaning": "布料；分布"},
    "丝": {"pinyin": "sī", "meaning": "丝绸；蚕丝"},
    "绸": {"pinyin": "chóu", "meaning": "丝绸；绸缎"},
    "缎": {"pinyin": "duàn", "meaning": "绸缎；缎子"},
    
    # 更多织物词汇
    "棉": {"pinyin": "mián", "meaning": "棉花；棉布"},
    "麻": {"pinyin": "má", "meaning": "麻布；芝麻"},
    "毛": {"pinyin": "máo", "meaning": "毛线；毛发"},
    "线": {"pinyin": "xiàn", "meaning": "毛线；线条"},
    "纱": {"pinyin": "shā", "meaning": "纱布；纱线"},
    "网": {"pinyin": "wǎng", "meaning": "纱网；网络"},
    "绳": {"pinyin": "shéng", "meaning": "绳子；绳索"},
    "索": {"pinyin": "suǒ", "meaning": "绳索；索取"},
    "链": {"pinyin": "liàn", "meaning": "链子；项链"},
    "环": {"pinyin": "huán", "meaning": "环节；环境"},
    
    # 更多连接词汇
    "扣": {"pinyin": "kòu", "meaning": "纽扣；扣子"},
    "钮": {"pinyin": "niǔ", "meaning": "纽扣；按钮"},
    "按": {"pinyin": "àn", "meaning": "按钮；按压"},
    "压": {"pinyin": "yā", "meaning": "按压；压力"},
    "挤": {"pinyin": "jǐ", "meaning": "挤压；拥挤"},
    "拥": {"pinyin": "yōng", "meaning": "拥挤；拥抱"},
    "抱": {"pinyin": "bào", "meaning": "拥抱；怀抱"},
    "怀": {"pinyin": "huái", "meaning": "怀抱；怀念"},
    "搂": {"pinyin": "lǒu", "meaning": "搂抱；搂住"},
    "抓": {"pinyin": "zhuā", "meaning": "抓住；抓取"},
    
    # 更多抓取词汇
    "握": {"pinyin": "wò", "meaning": "握住；把握"},
    "把": {"pinyin": "bǎ", "meaning": "把握；把手"},
    "拿": {"pinyin": "ná", "meaning": "拿取；拿住"},
    "取": {"pinyin": "qǔ", "meaning": "拿取；取得"},
    "捡": {"pinyin": "jiǎn", "meaning": "捡起；拾捡"},
    "拾": {"pinyin": "shí", "meaning": "拾捡；拾起"},
    "捞": {"pinyin": "lāo", "meaning": "捞取；打捞"},
    "捕": {"pinyin": "bǔ", "meaning": "捕捉；捕鱼"},
    "捉": {"pinyin": "zhuō", "meaning": "捕捉；捉住"},
    "抢": {"pinyin": "qiǎng", "meaning": "抢夺；抢救"},
    
    # 更多抢夺词汇
    "夺": {"pinyin": "duó", "meaning": "抢夺；夺取"},
    "争": {"pinyin": "zhēng", "meaning": "争夺；争取"},
    "抗": {"pinyin": "kàng", "meaning": "抗争；抵抗"},
    "抵": {"pinyin": "dǐ", "meaning": "抵抗；抵达"},
    "挡": {"pinyin": "dǎng", "meaning": "阻挡；挡住"},
    "阻": {"pinyin": "zǔ", "meaning": "阻挡；阻止"},
    "拦": {"pinyin": "lán", "meaning": "拦截；拦住"},
    "截": {"pinyin": "jié", "meaning": "拦截；截止"},
    "堵": {"pinyin": "dǔ", "meaning": "堵塞；堵住"},
    "塞": {"pinyin": "sāi", "meaning": "堵塞；塞子"},
    
    # 更多堵塞词汇
    "卡": {"pinyin": "kǎ", "meaning": "卡住；卡片"},
    "夹": {"pinyin": "jiā", "meaning": "夹住；夹子"},
    "钳": {"pinyin": "qián", "meaning": "钳子；钳制"},
    "制": {"pinyin": "zhì", "meaning": "钳制；制作"},
    "控": {"pinyin": "kòng", "meaning": "控制；遥控"},
    "管": {"pinyin": "guǎn", "meaning": "管制；管理"},
    "理": {"pinyin": "lǐ", "meaning": "管理；道理"},
    "治": {"pinyin": "zhì", "meaning": "治理；治疗"},
    "疗": {"pinyin": "liáo", "meaning": "治疗；疗法"},
    "法": {"pinyin": "fǎ", "meaning": "疗法；方法"},
    
    # 更多方法词汇
    "方": {"pinyin": "fāng", "meaning": "方法；方向"},
    "式": {"pinyin": "shì", "meaning": "方式；样式"},
    "途": {"pinyin": "tú", "meaning": "途径；路途"},
    "径": {"pinyin": "jìng", "meaning": "途径；小径"},
    "道": {"pinyin": "dào", "meaning": "道路；知道"},
    "路": {"pinyin": "lù", "meaning": "道路；走路"},
    "线": {"pinyin": "xiàn", "meaning": "路线；线条"},
    "程": {"pinyin": "chéng", "meaning": "路程；过程"},
    "序": {"pinyin": "xù", "meaning": "程序；顺序"},
    "步": {"pinyin": "bù", "meaning": "步骤；脚步"},
    
    # 更多步骤词汇
    "骤": {"pinyin": "zhòu", "meaning": "步骤；骤然"},
    "阶": {"pinyin": "jiē", "meaning": "阶段；台阶"},
    "段": {"pinyin": "duàn", "meaning": "阶段；段落"},
    "层": {"pinyin": "céng", "meaning": "层次；楼层"},
    "次": {"pinyin": "cì", "meaning": "层次；次数"},
    "级": {"pinyin": "jí", "meaning": "等级；年级"},
    "等": {"pinyin": "děng", "meaning": "等级；等待"},
    "类": {"pinyin": "lèi", "meaning": "等类；种类"},
    "别": {"pinyin": "bié", "meaning": "类别；特别"},
    "档": {"pinyin": "dàng", "meaning": "档次；档案"},
}

def batch_update_characters_21():
    """第二十一批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_21_CHARACTERS.items():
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
    print("开始第二十一批批量更新一级汉字数据...")
    success = batch_update_characters_21()
    if success:
        print("第二十一批批量更新完成！")
    else:
        print("第二十一批批量更新失败！")
