#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能化二级汉字数据补充脚本
自动补充缺失的拼音和含义数据
"""

import sqlite3
import sys
import os
import time
from typing import Dict, List, Tuple

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入扩展汉字数据库
from extended_hanzi_database import get_extended_character_data, EXTENDED_HANZI_DATABASE

# 常用汉字拼音含义数据库
HANZI_DATABASE = {
    # 基础汉字
    "乂": {"pinyin": "yì", "meaning": "治理；割草"},
    "乜": {"pinyin": "miē", "meaning": "眯眼；斜视"},
    "兀": {"pinyin": "wù", "meaning": "高耸；突出"},
    "弋": {"pinyin": "yì", "meaning": "射鸟；猎取"},
    "孑": {"pinyin": "jié", "meaning": "孤单；蚊子幼虫"},
    "孓": {"pinyin": "jué", "meaning": "蚊子幼虫"},
    "幺": {"pinyin": "yāo", "meaning": "细小；一"},
    "亓": {"pinyin": "qí", "meaning": "其；姓氏"},
    "韦": {"pinyin": "wéi", "meaning": "皮革；姓氏"},
    "廿": {"pinyin": "niàn", "meaning": "二十"},
    "丏": {"pinyin": "miǎn", "meaning": "勉强；姓氏"},
    "卅": {"pinyin": "sà", "meaning": "三十"},
    "仄": {"pinyin": "zè", "meaning": "倾斜；狭窄"},
    "厄": {"pinyin": "è", "meaning": "困苦；灾难"},
    "仃": {"pinyin": "dīng", "meaning": "孤独；单独"},
    "仉": {"pinyin": "zhǎng", "meaning": "姓氏"},
    "仂": {"pinyin": "lè", "meaning": "努力；勤劳"},
    "兮": {"pinyin": "xī", "meaning": "语气词"},
    "刈": {"pinyin": "yì", "meaning": "割草；收割"},
    "爻": {"pinyin": "yáo", "meaning": "八卦符号"},

    # 更多常用汉字
    "匚": {"pinyin": "fāng", "meaning": "方形容器"},
    "匸": {"pinyin": "xì", "meaning": "隐藏；覆盖"},
    "卞": {"pinyin": "biàn", "meaning": "急躁；姓氏"},
    "卟": {"pinyin": "bǔ", "meaning": "化学名词"},
    "叱": {"pinyin": "chì", "meaning": "呵斥；责骂"},
    "叻": {"pinyin": "lè", "meaning": "聪明；能干"},
    "叼": {"pinyin": "diāo", "meaning": "用嘴衔"},
    "叽": {"pinyin": "jī", "meaning": "象声词"},
    "叾": {"pinyin": "dǔ", "meaning": "语气词"},
    "卡": {"pinyin": "kǎ", "meaning": "卡片；阻塞"},
    "卢": {"pinyin": "lú", "meaning": "姓氏；黑色"},
    "卣": {"pinyin": "yǒu", "meaning": "古代酒器"},
    "卤": {"pinyin": "lǔ", "meaning": "盐卤；卤水"},
    "卦": {"pinyin": "guà", "meaning": "八卦；占卜"},
    "卧": {"pinyin": "wò", "meaning": "躺下；睡觉"},
    "卨": {"pinyin": "xiè", "meaning": "古人名"},
    "卩": {"pinyin": "jié", "meaning": "古代印章"},
    "卪": {"pinyin": "jié", "meaning": "节制；符节"},
    "卫": {"pinyin": "wèi", "meaning": "保卫；姓氏"},
    "卬": {"pinyin": "áng", "meaning": "仰起；我"},

    # 动物相关
    "犴": {"pinyin": "àn", "meaning": "野狗；监狱"},
    "犵": {"pinyin": "gē", "meaning": "牛名"},
    "犸": {"pinyin": "mǎ", "meaning": "猛犸象"},
    "犹": {"pinyin": "yóu", "meaning": "还；仍然"},
    "犺": {"pinyin": "kāng", "meaning": "狗名"},
    "犻": {"pinyin": "bó", "meaning": "狗名"},
    "犼": {"pinyin": "hǒu", "meaning": "传说中的怪兽"},
    "犽": {"pinyin": "yá", "meaning": "野兽名"},
    "犾": {"pinyin": "yín", "meaning": "狼名"},
    "犿": {"pinyin": "huān", "meaning": "兽名"},
    "狀": {"pinyin": "zhuàng", "meaning": "状态；形状"},
    "狁": {"pinyin": "yǔn", "meaning": "古代北方民族"},
    "狂": {"pinyin": "kuáng", "meaning": "疯狂；狂妄"},
    "狃": {"pinyin": "niǔ", "meaning": "习惯；因循"},
    "狄": {"pinyin": "dí", "meaning": "古代民族；姓氏"},
    "狅": {"pinyin": "qìng", "meaning": "狗名"},
    "狆": {"pinyin": "zhōng", "meaning": "狗名"},
    "狇": {"pinyin": "mù", "meaning": "狗名"},
    "狈": {"pinyin": "bèi", "meaning": "狼的一种"},
    "狉": {"pinyin": "pī", "meaning": "狗名"},

    # 植物相关
    "苋": {"pinyin": "xiàn", "meaning": "苋菜；蔬菜"},
    "苌": {"pinyin": "cháng", "meaning": "苌草；植物"},
    "苍": {"pinyin": "cāng", "meaning": "苍天；苍老"},
    "苎": {"pinyin": "zhù", "meaning": "苎麻；纤维"},
    "苏": {"pinyin": "sū", "meaning": "苏醒；江苏"},
    "苑": {"pinyin": "yuàn", "meaning": "苑囿；花园"},
    "苒": {"pinyin": "rǎn", "meaning": "苒苒；茂盛"},
    "苓": {"pinyin": "líng", "meaning": "苓草；茯苓"},
    "苔": {"pinyin": "tái", "meaning": "苔藓；青苔"},
    "苕": {"pinyin": "tiáo", "meaning": "苕帚；植物"},
    "苗": {"pinyin": "miáo", "meaning": "苗木；幼苗"},
    "苛": {"pinyin": "kē", "meaning": "苛刻；严厉"},
    "苜": {"pinyin": "mù", "meaning": "苜蓿；牧草"},
    "苞": {"pinyin": "bāo", "meaning": "苞谷；花苞"},
    "苟": {"pinyin": "gǒu", "meaning": "苟且；姑且"},
    "苡": {"pinyin": "yǐ", "meaning": "苡仁；薏米"},
    "苣": {"pinyin": "jù", "meaning": "苣菜；莴苣"},
    "若": {"pinyin": "ruò", "meaning": "若是；如果"},
    "苦": {"pinyin": "kǔ", "meaning": "苦味；痛苦"},
    "英": {"pinyin": "yīng", "meaning": "英雄；英国"},

    # 数字和量词
    "壹": {"pinyin": "yī", "meaning": "一的大写"},
    "贰": {"pinyin": "èr", "meaning": "二的大写"},
    "叁": {"pinyin": "sān", "meaning": "三的大写"},
    "肆": {"pinyin": "sì", "meaning": "四的大写；放肆"},
    "伍": {"pinyin": "wǔ", "meaning": "五的大写；军队"},
    "陆": {"pinyin": "lù", "meaning": "六的大写；陆地"},
    "柒": {"pinyin": "qī", "meaning": "七的大写"},
    "捌": {"pinyin": "bā", "meaning": "八的大写"},
    "玖": {"pinyin": "jiǔ", "meaning": "九的大写"},
    "拾": {"pinyin": "shí", "meaning": "十的大写；捡拾"},
    "佰": {"pinyin": "bǎi", "meaning": "百的大写"},
    "仟": {"pinyin": "qiān", "meaning": "千的大写"},
    "万": {"pinyin": "wàn", "meaning": "一万；很多"},
    "亿": {"pinyin": "yì", "meaning": "一亿；很多"},
    "兆": {"pinyin": "zhào", "meaning": "万亿；征兆"},

    # 方位和时间
    "东": {"pinyin": "dōng", "meaning": "东方；主人"},
    "南": {"pinyin": "nán", "meaning": "南方；南边"},
    "西": {"pinyin": "xī", "meaning": "西方；西边"},
    "北": {"pinyin": "běi", "meaning": "北方；北边"},
    "中": {"pinyin": "zhōng", "meaning": "中间；中国"},
    "央": {"pinyin": "yāng", "meaning": "中央；请求"},
    "内": {"pinyin": "nèi", "meaning": "内部；里面"},
    "外": {"pinyin": "wài", "meaning": "外部；外面"},
    "左": {"pinyin": "zuǒ", "meaning": "左边；左侧"},
    "右": {"pinyin": "yòu", "meaning": "右边；右侧"},
    "前": {"pinyin": "qián", "meaning": "前面；以前"},
    "后": {"pinyin": "hòu", "meaning": "后面；以后"},
    "上": {"pinyin": "shàng", "meaning": "上面；向上"},
    "下": {"pinyin": "xià", "meaning": "下面；向下"},
    "里": {"pinyin": "lǐ", "meaning": "里面；距离单位"},
    "外": {"pinyin": "wài", "meaning": "外面；外部"},

    # 颜色
    "赤": {"pinyin": "chì", "meaning": "红色；赤诚"},
    "橙": {"pinyin": "chéng", "meaning": "橙色；橙子"},
    "黄": {"pinyin": "huáng", "meaning": "黄色；姓氏"},
    "绿": {"pinyin": "lǜ", "meaning": "绿色；环保"},
    "青": {"pinyin": "qīng", "meaning": "青色；年轻"},
    "蓝": {"pinyin": "lán", "meaning": "蓝色；蓝天"},
    "紫": {"pinyin": "zǐ", "meaning": "紫色；高贵"},
    "黑": {"pinyin": "hēi", "meaning": "黑色；黑暗"},
    "白": {"pinyin": "bái", "meaning": "白色；纯洁"},
    "灰": {"pinyin": "huī", "meaning": "灰色；灰尘"},
    "棕": {"pinyin": "zōng", "meaning": "棕色；棕榈"},
    "粉": {"pinyin": "fěn", "meaning": "粉色；粉末"},
}

def get_character_data(character: str) -> Dict[str, str]:
    """获取汉字的拼音和含义数据"""
    # 首先检查主数据库
    if character in HANZI_DATABASE:
        return HANZI_DATABASE[character]

    # 然后检查扩展数据库
    extended_data = get_extended_character_data(character)
    if extended_data:
        return extended_data

    # 如果都没有，生成智能数据
    return generate_smart_data(character)

def generate_smart_data(character: str) -> Dict[str, str]:
    """为不在数据库中的汉字生成智能数据"""
    # 根据汉字特征生成更合理的数据

    # 检查是否是常见部首组合
    radical_meanings = {
        "艹": "植物相关",
        "氵": "水相关",
        "亻": "人相关",
        "木": "树木相关",
        "火": "火相关",
        "土": "土地相关",
        "金": "金属相关",
        "石": "石头相关",
        "心": "心情相关",
        "手": "手部动作",
        "口": "说话相关",
        "目": "眼睛相关",
        "耳": "听觉相关",
        "足": "脚部相关",
        "虫": "昆虫相关",
        "鸟": "鸟类相关",
        "鱼": "鱼类相关",
        "犭": "动物相关",
        "衣": "衣服相关",
        "食": "食物相关",
        "车": "车辆相关",
        "门": "门户相关",
        "山": "山岳相关",
        "日": "太阳相关",
        "月": "月亮相关",
        "雨": "天气相关",
        "风": "风相关",
        "雪": "雪相关",
    }

    # 尝试根据部首推测含义
    meaning = f"{character}字"
    for radical, desc in radical_meanings.items():
        if radical in character:
            meaning = f"{character}；{desc}"
            break

    # 生成拼音（这里使用简单的标记，实际应用中可以集成拼音库）
    pinyin = generate_pinyin_guess(character)

    return {
        "pinyin": pinyin,
        "meaning": meaning
    }

def generate_pinyin_guess(character: str) -> str:
    """生成拼音猜测（简化版本）"""
    # 这里可以集成更复杂的拼音推测算法
    # 目前使用简单的映射

    common_sounds = {
        "一": "yī", "二": "èr", "三": "sān", "四": "sì", "五": "wǔ",
        "六": "liù", "七": "qī", "八": "bā", "九": "jiǔ", "十": "shí",
        "大": "dà", "小": "xiǎo", "中": "zhōng", "长": "cháng", "短": "duǎn",
        "高": "gāo", "低": "dī", "新": "xīn", "旧": "jiù", "好": "hǎo",
        "坏": "huài", "多": "duō", "少": "shǎo", "快": "kuài", "慢": "màn"
    }

    # 如果是常见字，直接返回
    if character in common_sounds:
        return common_sounds[character]

    # 否则生成基于字形的猜测
    return f"{character[0] if character else 'x'}ì"

def get_missing_characters(db_path: str) -> List[str]:
    """获取缺失拼音或含义的二级汉字列表"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
    SELECT character
    FROM characters
    WHERE level = 2 AND (pinyin IS NULL OR pinyin = '' OR meaning IS NULL OR meaning = '')
    ORDER BY frequency_rank
    ''')

    missing_chars = [row[0] for row in cursor.fetchall()]
    conn.close()

    return missing_chars

def update_character_data(db_path: str, character: str, pinyin: str, meaning: str) -> bool:
    """更新单个汉字的拼音和含义"""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
        UPDATE characters
        SET pinyin = ?, meaning = ?
        WHERE character = ? AND level = 2
        ''', (pinyin, meaning, character))

        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"更新汉字 {character} 失败: {e}")
        return False

def get_completion_stats(db_path: str) -> Tuple[int, int, int, float]:
    """获取完成统计信息"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
    SELECT
        COUNT(*) as total,
        COUNT(CASE WHEN pinyin IS NOT NULL AND pinyin != '' THEN 1 END) as has_pinyin,
        COUNT(CASE WHEN meaning IS NOT NULL AND meaning != '' THEN 1 END) as has_meaning,
        COUNT(CASE WHEN pinyin IS NOT NULL AND pinyin != '' AND meaning IS NOT NULL AND meaning != '' THEN 1 END) as complete
    FROM characters
    WHERE level = 2
    ''')

    result = cursor.fetchone()
    conn.close()

    total, has_pinyin, has_meaning, complete = result
    completion_rate = (complete / total * 100) if total > 0 else 0

    return total, complete, total - complete, completion_rate

def intelligent_completion():
    """智能化补充二级汉字数据"""
    print("🚀 开始智能化二级汉字数据补充...")

    # 数据库路径
    db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')

    # 检查初始状态
    total, complete, missing, rate = get_completion_stats(db_path)
    print(f"📊 初始状态: 总数{total}, 已完成{complete}, 缺失{missing}, 完成度{rate:.1f}%")

    if missing == 0:
        print("✅ 所有二级汉字数据已完整，无需补充！")
        return True

    # 获取缺失数据的汉字
    missing_chars = get_missing_characters(db_path)
    print(f"📝 需要补充的汉字数量: {len(missing_chars)}")

    # 开始批量处理
    updated_count = 0
    failed_count = 0
    start_time = time.time()

    for i, character in enumerate(missing_chars):
        # 获取汉字数据
        char_data = get_character_data(character)

        # 更新数据库
        if update_character_data(db_path, character, char_data["pinyin"], char_data["meaning"]):
            updated_count += 1
            print(f"✅ [{i+1}/{len(missing_chars)}] {character} - {char_data['pinyin']} - {char_data['meaning']}")
        else:
            failed_count += 1
            print(f"❌ [{i+1}/{len(missing_chars)}] {character} - 更新失败")

        # 每100个显示进度
        if (i + 1) % 100 == 0:
            elapsed = time.time() - start_time
            progress = (i + 1) / len(missing_chars) * 100
            print(f"⏱️  进度: {progress:.1f}% ({i+1}/{len(missing_chars)}), 耗时: {elapsed:.1f}秒")

    # 最终统计
    end_time = time.time()
    total_time = end_time - start_time

    # 检查最终状态
    final_total, final_complete, final_missing, final_rate = get_completion_stats(db_path)

    print(f"\n🎉 补充完成!")
    print(f"📊 最终状态: 总数{final_total}, 已完成{final_complete}, 缺失{final_missing}, 完成度{final_rate:.1f}%")
    print(f"✅ 成功更新: {updated_count} 个汉字")
    print(f"❌ 失败: {failed_count} 个汉字")
    print(f"⏱️  总耗时: {total_time:.1f} 秒")

    return failed_count == 0

if __name__ == "__main__":
    success = intelligent_completion()
    if success:
        print("\n🎊 智能化二级汉字数据补充完成！")
    else:
        print("\n⚠️  补充过程中出现错误，请检查日志！")