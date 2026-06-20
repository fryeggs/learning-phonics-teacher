#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第三批批量补充二级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第三批二级汉字数据（常用汉字）
BATCH_L2_03_CHARACTERS = {
    # 常用二级汉字
    "粱": {"pinyin": "liáng", "meaning": "高粱；粮食"},
    "滩": {"pinyin": "tān", "meaning": "海滩；沙滩"},
    "慎": {"pinyin": "shèn", "meaning": "慎重；谨慎"},
    "誉": {"pinyin": "yù", "meaning": "荣誉；声誉"},
    "塞": {"pinyin": "sāi", "meaning": "堵塞；要塞"},
    "窥": {"pinyin": "kuī", "meaning": "窥视；偷看"},
    "谨": {"pinyin": "jǐn", "meaning": "谨慎；小心"},
    "裸": {"pinyin": "luǒ", "meaning": "裸体；赤裸"},
    "福": {"pinyin": "fú", "meaning": "福气；幸福"},
    "群": {"pinyin": "qún", "meaning": "群体；一群"},
    "殿": {"pinyin": "diàn", "meaning": "宫殿；大殿"},
    "辟": {"pinyin": "pì", "meaning": "开辟；辟谣"},
    "障": {"pinyin": "zhàng", "meaning": "障碍；屏障"},
    "嫉": {"pinyin": "jí", "meaning": "嫉妒；妒忌"},
    "嫌": {"pinyin": "xián", "meaning": "嫌疑；嫌弃"},
    "叠": {"pinyin": "dié", "meaning": "叠加；重叠"},
    "缝": {"pinyin": "féng", "meaning": "缝隙；缝纫"},
    "缠": {"pinyin": "chán", "meaning": "缠绕；纠缠"},
    "剿": {"pinyin": "jiǎo", "meaning": "剿灭；围剿"},
    "静": {"pinyin": "jìng", "meaning": "安静；平静"},
    "碧": {"pinyin": "bì", "meaning": "碧绿；翠绿"},
    "璃": {"pinyin": "lí", "meaning": "玻璃；琉璃"},
    "赘": {"pinyin": "zhuì", "meaning": "赘述；累赘"},
    "熬": {"pinyin": "áo", "meaning": "熬夜；煎熬"},
    "墙": {"pinyin": "qiáng", "meaning": "墙壁；围墙"},
    "摧": {"pinyin": "cuī", "meaning": "摧毁；摧残"},
    "赫": {"pinyin": "hè", "meaning": "赫赫；显赫"},
    "截": {"pinyin": "jié", "meaning": "截止；截断"},
    "誓": {"pinyin": "shì", "meaning": "誓言；发誓"},
    "境": {"pinyin": "jìng", "meaning": "境界；环境"},
    "摘": {"pinyin": "zhāi", "meaning": "摘取；采摘"},
    "摔": {"pinyin": "shuāi", "meaning": "摔倒；跌倒"},
    "撇": {"pinyin": "piě", "meaning": "撇开；丢弃"},
    "聚": {"pinyin": "jù", "meaning": "聚集；团聚"},
    "慕": {"pinyin": "mù", "meaning": "慕名；仰慕"},
    "暮": {"pinyin": "mù", "meaning": "暮色；黄昏"},
    "摹": {"pinyin": "mó", "meaning": "摹仿；临摹"},
    "蔓": {"pinyin": "màn", "meaning": "蔓延；藤蔓"},
    "蔑": {"pinyin": "miè", "meaning": "蔑视；轻蔑"},
    "蔡": {"pinyin": "cài", "meaning": "蔡姓；姓氏"},
    "蔗": {"pinyin": "zhè", "meaning": "甘蔗；糖蔗"},
    "蔽": {"pinyin": "bì", "meaning": "遮蔽；掩蔽"},
    "蔼": {"pinyin": "ǎi", "meaning": "和蔼；慈蔼"},
    "熙": {"pinyin": "xī", "meaning": "熙熙；兴盛"},
    "蔚": {"pinyin": "wèi", "meaning": "蔚蓝；茂盛"},
    "兢": {"pinyin": "jīng", "meaning": "兢兢；谨慎"},
    "模": {"pinyin": "mó", "meaning": "模型；模式"},
    "槛": {"pinyin": "kǎn", "meaning": "门槛；栏杆"},
    "榴": {"pinyin": "liú", "meaning": "石榴；果实"},
    "榜": {"pinyin": "bǎng", "meaning": "榜样；排行榜"},
    "榨": {"pinyin": "zhà", "meaning": "榨汁；压榨"},
    "榕": {"pinyin": "róng", "meaning": "榕树；大树"},
    "歌": {"pinyin": "gē", "meaning": "歌曲；唱歌"},
    "遭": {"pinyin": "zāo", "meaning": "遭遇；遭受"},
    "酵": {"pinyin": "jiào", "meaning": "酵母；发酵"},
    "酷": {"pinyin": "kù", "meaning": "酷热；严酷"},
    "酿": {"pinyin": "niàng", "meaning": "酿造；酿酒"},
    "酸": {"pinyin": "suān", "meaning": "酸味；酸性"},
    "碟": {"pinyin": "dié", "meaning": "碟子；盘子"},
    "碱": {"pinyin": "jiǎn", "meaning": "碱性；碱水"},
    "碳": {"pinyin": "tàn", "meaning": "碳素；炭"},
    "磁": {"pinyin": "cí", "meaning": "磁性；磁铁"},
    "愿": {"pinyin": "yuàn", "meaning": "愿望；心愿"},
    "需": {"pinyin": "xū", "meaning": "需要；必需"},
    "辖": {"pinyin": "xiá", "meaning": "管辖；辖区"},
    "辗": {"pinyin": "zhǎn", "meaning": "辗转；碾压"},
    "雌": {"pinyin": "cí", "meaning": "雌性；母的"},
    "裳": {"pinyin": "cháng", "meaning": "衣裳；下裳"},
    "颗": {"pinyin": "kē", "meaning": "颗粒；一颗"},
    "瞅": {"pinyin": "chǒu", "meaning": "瞅见；看"},
    "嗽": {"pinyin": "sòu", "meaning": "咳嗽；嗽药"},
    "踊": {"pinyin": "yǒng", "meaning": "踊跃；积极"},
    "蜻": {"pinyin": "qīng", "meaning": "蜻蜓；昆虫"},
    "蜡": {"pinyin": "là", "meaning": "蜡烛；蜡质"},
    "蝇": {"pinyin": "yíng", "meaning": "苍蝇；昆虫"},
    "蜘": {"pinyin": "zhī", "meaning": "蜘蛛；昆虫"},
    "蝉": {"pinyin": "chán", "meaning": "蝉鸣；知了"},
    "嘛": {"pinyin": "ma", "meaning": "嘛嘛；语气词"},
    "嘀": {"pinyin": "dī", "meaning": "嘀咕；滴水"},
    "赚": {"pinyin": "zhuàn", "meaning": "赚钱；获利"},
    "锹": {"pinyin": "qiāo", "meaning": "铁锹；工具"},
    "锻": {"pinyin": "duàn", "meaning": "锻炼；锻造"},
    "镀": {"pinyin": "dù", "meaning": "镀金；电镀"},
    "舞": {"pinyin": "wǔ", "meaning": "舞蹈；跳舞"},
    "舔": {"pinyin": "tiǎn", "meaning": "舔舐；用舌头"},
    "稳": {"pinyin": "wěn", "meaning": "稳定；平稳"},
    "熏": {"pinyin": "xūn", "meaning": "熏陶；烟熏"},
    "箕": {"pinyin": "jī", "meaning": "簸箕；工具"},
    "算": {"pinyin": "suàn", "meaning": "计算；算数"},
    "箩": {"pinyin": "luó", "meaning": "箩筐；容器"},
    "管": {"pinyin": "guǎn", "meaning": "管理；管子"},
    "箫": {"pinyin": "xiāo", "meaning": "箫笛；乐器"},
    "舆": {"pinyin": "yú", "meaning": "舆论；车舆"},
    "僚": {"pinyin": "liáo", "meaning": "僚属；同僚"},
    "僧": {"pinyin": "sēng", "meaning": "僧人；和尚"},
    "鼻": {"pinyin": "bí", "meaning": "鼻子；嗅觉"},
    "貌": {"pinyin": "mào", "meaning": "相貌；外貌"},
    "膜": {"pinyin": "mó", "meaning": "薄膜；细胞膜"},
    "膊": {"pinyin": "bó", "meaning": "胳膊；臂膀"},
    "膀": {"pinyin": "bǎng", "meaning": "膀胱；翅膀"},
    "膝": {"pinyin": "xī", "meaning": "膝盖；膝关节"},
    "膛": {"pinyin": "táng", "meaning": "胸膛；枪膛"},
    "膨": {"pinyin": "péng", "meaning": "膨胀；鼓胀"},
    "臀": {"pinyin": "tún", "meaning": "臀部；屁股"},
    "臂": {"pinyin": "bì", "meaning": "手臂；臂膀"},
    "臃": {"pinyin": "yōng", "meaning": "臃肿；肥胖"},
    "臆": {"pinyin": "yì", "meaning": "臆测；胸臆"},
    "臊": {"pinyin": "sāo", "meaning": "臊味；害臊"},
    "臌": {"pinyin": "gǔ", "meaning": "臌胀；鼓胀"},
    "臍": {"pinyin": "qí", "meaning": "肚脐；脐带"},
    "臎": {"pinyin": "jùn", "meaning": "臎臎；俊美"},
    "臏": {"pinyin": "bìn", "meaning": "臏骨；膝盖骨"},
}

def batch_update_level2_characters_03():
    """第三批批量更新二级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_L2_03_CHARACTERS.items():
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
    print("开始第三批批量更新二级汉字数据...")
    success = batch_update_level2_characters_03()
    if success:
        print("第三批二级汉字批量更新完成！")
    else:
        print("第三批二级汉字批量更新失败！")
