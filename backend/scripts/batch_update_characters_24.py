#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第二十四批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第二十四批常用汉字数据
BATCH_24_CHARACTERS = {
    # 更多基础汉字
    "待": {"pinyin": "dài", "meaning": "对待；等待"},
    "遇": {"pinyin": "yù", "meaning": "遇到；机遇"},
    "遭": {"pinyin": "zāo", "meaning": "遭遇；遭受"},
    "受": {"pinyin": "shòu", "meaning": "遭受；接受"},
    "享": {"pinyin": "xiǎng", "meaning": "享受；享福"},
    "福": {"pinyin": "fú", "meaning": "享福；幸福"},
    "幸": {"pinyin": "xìng", "meaning": "幸福；幸运"},
    "运": {"pinyin": "yùn", "meaning": "幸运；运动"},
    "命": {"pinyin": "mìng", "meaning": "命运；生命"},
    "运": {"pinyin": "yùn", "meaning": "命运；运气"},
    
    # 更多运气词汇
    "气": {"pinyin": "qì", "meaning": "运气；天气"},
    "势": {"pinyin": "shì", "meaning": "气势；形势"},
    "形": {"pinyin": "xíng", "meaning": "形势；形状"},
    "状": {"pinyin": "zhuàng", "meaning": "形状；状态"},
    "态": {"pinyin": "tài", "meaning": "状态；态度"},
    "度": {"pinyin": "dù", "meaning": "态度；温度"},
    "温": {"pinyin": "wēn", "meaning": "温度；温暖"},
    "暖": {"pinyin": "nuǎn", "meaning": "温暖；暖和"},
    "热": {"pinyin": "rè", "meaning": "炎热；热情"},
    "情": {"pinyin": "qíng", "meaning": "热情；感情"},
    
    # 更多感情词汇
    "感": {"pinyin": "gǎn", "meaning": "感情；感觉"},
    "觉": {"pinyin": "jué", "meaning": "感觉；觉得"},
    "得": {"pinyin": "dé", "meaning": "觉得；得到"},
    "到": {"pinyin": "dào", "meaning": "得到；到达"},
    "达": {"pinyin": "dá", "meaning": "到达；表达"},
    "表": {"pinyin": "biǎo", "meaning": "表达；手表"},
    "示": {"pinyin": "shì", "meaning": "表示；显示"},
    "显": {"pinyin": "xiǎn", "meaning": "显示；明显"},
    "露": {"pinyin": "lù", "meaning": "显露；露水"},
    "现": {"pinyin": "xiàn", "meaning": "出现；现在"},
    
    # 更多出现词汇
    "出": {"pinyin": "chū", "meaning": "出现；出来"},
    "入": {"pinyin": "rù", "meaning": "出入；进入"},
    "进": {"pinyin": "jìn", "meaning": "进入；前进"},
    "退": {"pinyin": "tuì", "meaning": "进退；后退"},
    "前": {"pinyin": "qián", "meaning": "前进；前面"},
    "后": {"pinyin": "hòu", "meaning": "前后；后面"},
    "左": {"pinyin": "zuǒ", "meaning": "左右；左边"},
    "右": {"pinyin": "yòu", "meaning": "左右；右边"},
    "上": {"pinyin": "shàng", "meaning": "上下；上面"},
    "下": {"pinyin": "xià", "meaning": "上下；下面"},
    
    # 更多方位词汇
    "东": {"pinyin": "dōng", "meaning": "东西；东方"},
    "西": {"pinyin": "xī", "meaning": "东西；西方"},
    "南": {"pinyin": "nán", "meaning": "南北；南方"},
    "北": {"pinyin": "běi", "meaning": "南北；北方"},
    "中": {"pinyin": "zhōng", "meaning": "中间；中国"},
    "央": {"pinyin": "yāng", "meaning": "中央；央求"},
    "求": {"pinyin": "qiú", "meaning": "央求；要求"},
    "要": {"pinyin": "yào", "meaning": "要求；需要"},
    "需": {"pinyin": "xū", "meaning": "需要；必需"},
    "必": {"pinyin": "bì", "meaning": "必需；必须"},
    
    # 更多必须词汇
    "须": {"pinyin": "xū", "meaning": "必须；胡须"},
    "应": {"pinyin": "yīng", "meaning": "应该；回应"},
    "该": {"pinyin": "gāi", "meaning": "应该；该当"},
    "当": {"pinyin": "dāng", "meaning": "应当；当时"},
    "宜": {"pinyin": "yí", "meaning": "适宜；便宜"},
    "适": {"pinyin": "shì", "meaning": "适宜；适合"},
    "合": {"pinyin": "hé", "meaning": "适合；合作"},
    "配": {"pinyin": "pèi", "meaning": "配合；搭配"},
    "搭": {"pinyin": "dā", "meaning": "搭配；搭建"},
    "组": {"pinyin": "zǔ", "meaning": "组合；小组"},
    
    # 更多组合词汇
    "织": {"pinyin": "zhī", "meaning": "组织；编织"},
    "编": {"pinyin": "biān", "meaning": "编织；编写"},
    "排": {"pinyin": "pái", "meaning": "排列；排队"},
    "列": {"pinyin": "liè", "meaning": "排列；列车"},
    "序": {"pinyin": "xù", "meaning": "顺序；序言"},
    "顺": {"pinyin": "shùn", "meaning": "顺序；顺利"},
    "利": {"pinyin": "lì", "meaning": "顺利；利益"},
    "便": {"pinyin": "biàn", "meaning": "方便；便宜"},
    "易": {"pinyin": "yì", "meaning": "容易；简易"},
    "简": {"pinyin": "jiǎn", "meaning": "简单；简易"},
    
    # 更多简单词汇
    "单": {"pinyin": "dān", "meaning": "简单；单独"},
    "复": {"pinyin": "fù", "meaning": "复杂；重复"},
    "杂": {"pinyin": "zá", "meaning": "复杂；杂乱"},
    "乱": {"pinyin": "luàn", "meaning": "杂乱；混乱"},
    "混": {"pinyin": "hùn", "meaning": "混乱；混合"},
    "清": {"pinyin": "qīng", "meaning": "清楚；清洁"},
    "楚": {"pinyin": "chǔ", "meaning": "清楚；楚国"},
    "明": {"pinyin": "míng", "meaning": "明白；明亮"},
    "白": {"pinyin": "bái", "meaning": "明白；白色"},
    "糊": {"pinyin": "hú", "meaning": "糊涂；糊状"},
    
    # 更多糊涂词汇
    "涂": {"pinyin": "tú", "meaning": "糊涂；涂抹"},
    "迷": {"pinyin": "mí", "meaning": "迷惑；迷路"},
    "惑": {"pinyin": "huò", "meaning": "迷惑；疑惑"},
    "疑": {"pinyin": "yí", "meaning": "疑惑；怀疑"},
    "怀": {"pinyin": "huái", "meaning": "怀疑；怀念"},
    "确": {"pinyin": "què", "meaning": "确定；确实"},
    "定": {"pinyin": "dìng", "meaning": "确定；一定"},
    "肯": {"pinyin": "kěn", "meaning": "肯定；肯干"},
    "否": {"pinyin": "fǒu", "meaning": "肯否；是否"},
    "是": {"pinyin": "shì", "meaning": "是否；是的"},
    
    # 更多是否词汇
    "非": {"pinyin": "fēi", "meaning": "是非；不是"},
    "不": {"pinyin": "bù", "meaning": "不是；不对"},
    "对": {"pinyin": "duì", "meaning": "不对；对错"},
    "错": {"pinyin": "cuò", "meaning": "对错；错误"},
    "误": {"pinyin": "wù", "meaning": "错误；误会"},
    "会": {"pinyin": "huì", "meaning": "误会；会议"},
    "议": {"pinyin": "yì", "meaning": "会议；议论"},
    "论": {"pinyin": "lùn", "meaning": "议论；理论"},
    "理": {"pinyin": "lǐ", "meaning": "理论；道理"},
    "道": {"pinyin": "dào", "meaning": "道理；道路"},
    
    # 更多道理词汇
    "理": {"pinyin": "lǐ", "meaning": "道理；处理"},
    "处": {"pinyin": "chù", "meaning": "处理；处所"},
    "所": {"pinyin": "suǒ", "meaning": "处所；所有"},
    "有": {"pinyin": "yǒu", "meaning": "所有；有无"},
    "无": {"pinyin": "wú", "meaning": "有无；无人"},
    "人": {"pinyin": "rén", "meaning": "无人；人类"},
    "类": {"pinyin": "lèi", "meaning": "人类；种类"},
    "种": {"pinyin": "zhǒng", "meaning": "种类；种子"},
    "族": {"pinyin": "zú", "meaning": "种族；民族"},
    "民": {"pinyin": "mín", "meaning": "民族；人民"},
    
    # 更多人民词汇
    "众": {"pinyin": "zhòng", "meaning": "民众；群众"},
    "群": {"pinyin": "qún", "meaning": "群众；群体"},
    "体": {"pinyin": "tǐ", "meaning": "群体；身体"},
    "个": {"pinyin": "gè", "meaning": "个体；一个"},
    "位": {"pinyin": "wèi", "meaning": "一位；位置"},
    "名": {"pinyin": "míng", "meaning": "一名；姓名"},
    "姓": {"pinyin": "xìng", "meaning": "姓名；姓氏"},
    "氏": {"pinyin": "shì", "meaning": "姓氏；氏族"},
    "家": {"pinyin": "jiā", "meaning": "家族；家庭"},
    "庭": {"pinyin": "tíng", "meaning": "家庭；庭院"},
    
    # 更多家庭词汇
    "院": {"pinyin": "yuàn", "meaning": "庭院；医院"},
    "房": {"pinyin": "fáng", "meaning": "房子；房间"},
    "屋": {"pinyin": "wū", "meaning": "房屋；屋子"},
    "室": {"pinyin": "shì", "meaning": "房室；教室"},
    "厅": {"pinyin": "tīng", "meaning": "客厅；大厅"},
    "堂": {"pinyin": "táng", "meaning": "礼堂；课堂"},
    "楼": {"pinyin": "lóu", "meaning": "楼房；高楼"},
    "层": {"pinyin": "céng", "meaning": "楼层；一层"},
    "阶": {"pinyin": "jiē", "meaning": "楼阶；台阶"},
    "梯": {"pinyin": "tī", "meaning": "楼梯；梯子"},
    
    # 更多建筑词汇
    "墙": {"pinyin": "qiáng", "meaning": "墙壁；围墙"},
    "壁": {"pinyin": "bì", "meaning": "墙壁；壁画"},
    "画": {"pinyin": "huà", "meaning": "壁画；画画"},
    "门": {"pinyin": "mén", "meaning": "门口；大门"},
    "窗": {"pinyin": "chuāng", "meaning": "门窗；窗户"},
    "户": {"pinyin": "hù", "meaning": "窗户；户口"},
    "顶": {"pinyin": "dǐng", "meaning": "屋顶；山顶"},
    "底": {"pinyin": "dǐ", "meaning": "底部；到底"},
    "角": {"pinyin": "jiǎo", "meaning": "角落；三角"},
    "落": {"pinyin": "luò", "meaning": "角落；落下"},
}

def batch_update_characters_24():
    """第二十四批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_24_CHARACTERS.items():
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
    print("开始第二十四批批量更新一级汉字数据...")
    success = batch_update_characters_24()
    if success:
        print("第二十四批批量更新完成！")
    else:
        print("第二十四批批量更新失败！")
