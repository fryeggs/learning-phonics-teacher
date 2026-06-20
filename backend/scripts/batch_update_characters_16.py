#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十六批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第十六批常用汉字数据
BATCH_16_CHARACTERS = {
    # 更多基础汉字
    "求": {"pinyin": "qiú", "meaning": "要求；请求"},
    "要": {"pinyin": "yào", "meaning": "要求；需要"},
    "需": {"pinyin": "xū", "meaning": "需要；必需"},
    "必": {"pinyin": "bì", "meaning": "必需；必须"},
    "须": {"pinyin": "xū", "meaning": "必须；胡须"},
    "应": {"pinyin": "yīng", "meaning": "应该；回应"},
    "该": {"pinyin": "gāi", "meaning": "应该；该当"},
    "当": {"pinyin": "dāng", "meaning": "应当；当时"},
    "宜": {"pinyin": "yí", "meaning": "适宜；便宜"},
    "适": {"pinyin": "shì", "meaning": "适宜；适合"},
    
    # 更多动词
    "合": {"pinyin": "hé", "meaning": "适合；合作"},
    "配": {"pinyin": "pèi", "meaning": "配合；搭配"},
    "搭": {"pinyin": "dā", "meaning": "搭配；搭建"},
    "组": {"pinyin": "zǔ", "meaning": "组合；小组"},
    "织": {"pinyin": "zhī", "meaning": "组织；编织"},
    "编": {"pinyin": "biān", "meaning": "编织；编写"},
    "排": {"pinyin": "pái", "meaning": "排列；排队"},
    "列": {"pinyin": "liè", "meaning": "排列；列车"},
    "序": {"pinyin": "xù", "meaning": "顺序；序言"},
    "顺": {"pinyin": "shùn", "meaning": "顺序；顺利"},
    
    # 更多形容词
    "利": {"pinyin": "lì", "meaning": "顺利；利益"},
    "便": {"pinyin": "biàn", "meaning": "方便；便宜"},
    "易": {"pinyin": "yì", "meaning": "容易；简易"},
    "简": {"pinyin": "jiǎn", "meaning": "简单；简易"},
    "单": {"pinyin": "dān", "meaning": "简单；单独"},
    "复": {"pinyin": "fù", "meaning": "复杂；重复"},
    "杂": {"pinyin": "zá", "meaning": "复杂；杂乱"},
    "乱": {"pinyin": "luàn", "meaning": "杂乱；混乱"},
    "混": {"pinyin": "hùn", "meaning": "混乱；混合"},
    "清": {"pinyin": "qīng", "meaning": "清楚；清洁"},
    
    # 更多状态词汇
    "楚": {"pinyin": "chǔ", "meaning": "清楚；楚国"},
    "明": {"pinyin": "míng", "meaning": "明白；明亮"},
    "白": {"pinyin": "bái", "meaning": "明白；白色"},
    "糊": {"pinyin": "hú", "meaning": "糊涂；糊状"},
    "涂": {"pinyin": "tú", "meaning": "糊涂；涂抹"},
    "迷": {"pinyin": "mí", "meaning": "迷惑；迷路"},
    "惑": {"pinyin": "huò", "meaning": "迷惑；疑惑"},
    "疑": {"pinyin": "yí", "meaning": "疑惑；怀疑"},
    "怀": {"pinyin": "huái", "meaning": "怀疑；怀念"},
    "确": {"pinyin": "què", "meaning": "确定；确实"},
    
    # 更多时间词汇
    "定": {"pinyin": "dìng", "meaning": "确定；一定"},
    "期": {"pinyin": "qī", "meaning": "日期；期待"},
    "待": {"pinyin": "dài", "meaning": "期待；等待"},
    "等": {"pinyin": "děng", "meaning": "等待；等级"},
    "候": {"pinyin": "hòu", "meaning": "等候；时候"},
    "刻": {"pinyin": "kè", "meaning": "时刻；刻苦"},
    "瞬": {"pinyin": "shùn", "meaning": "瞬间；一瞬"},
    "间": {"pinyin": "jiān", "meaning": "瞬间；中间"},
    "暂": {"pinyin": "zàn", "meaning": "暂时；暂停"},
    "永": {"pinyin": "yǒng", "meaning": "永远；永久"},
    
    # 更多空间词汇
    "远": {"pinyin": "yuǎn", "meaning": "永远；遥远"},
    "近": {"pinyin": "jìn", "meaning": "附近；接近"},
    "附": {"pinyin": "fù", "meaning": "附近；附加"},
    "接": {"pinyin": "jiē", "meaning": "接近；接受"},
    "离": {"pinyin": "lí", "meaning": "离开；距离"},
    "距": {"pinyin": "jù", "meaning": "距离；相距"},
    "隔": {"pinyin": "gé", "meaning": "隔开；间隔"},
    "分": {"pinyin": "fēn", "meaning": "分开；分钟"},
    "别": {"pinyin": "bié", "meaning": "分别；别的"},
    "各": {"pinyin": "gè", "meaning": "各自；各种"},
    
    # 更多数量词汇
    "自": {"pinyin": "zì", "meaning": "各自；自己"},
    "种": {"pinyin": "zhǒng", "meaning": "各种；种类"},
    "类": {"pinyin": "lèi", "meaning": "种类；类型"},
    "型": {"pinyin": "xíng", "meaning": "类型；模型"},
    "样": {"pinyin": "yàng", "meaning": "样子；这样"},
    "般": {"pinyin": "bān", "meaning": "一般；般配"},
    "些": {"pinyin": "xiē", "meaning": "一些；这些"},
    "批": {"pinyin": "pī", "meaning": "一批；批评"},
    "群": {"pinyin": "qún", "meaning": "一群；群体"},
    "堆": {"pinyin": "duī", "meaning": "一堆；堆积"},
    
    # 更多程度词汇
    "极": {"pinyin": "jí", "meaning": "极其；北极"},
    "其": {"pinyin": "qí", "meaning": "极其；其他"},
    "非": {"pinyin": "fēi", "meaning": "非常；不是"},
    "常": {"pinyin": "cháng", "meaning": "非常；经常"},
    "特": {"pinyin": "tè", "meaning": "特别；特殊"},
    "别": {"pinyin": "bié", "meaning": "特别；别的"},
    "殊": {"pinyin": "shū", "meaning": "特殊；殊荣"},
    "普": {"pinyin": "pǔ", "meaning": "普通；普及"},
    "通": {"pinyin": "tōng", "meaning": "普通；通过"},
    "平": {"pinyin": "píng", "meaning": "平常；平等"},
    
    # 更多比较词汇
    "比": {"pinyin": "bǐ", "meaning": "比较；比赛"},
    "较": {"pinyin": "jiào", "meaning": "比较；较好"},
    "超": {"pinyin": "chāo", "meaning": "超过；超级"},
    "过": {"pinyin": "guò", "meaning": "超过；过去"},
    "胜": {"pinyin": "shèng", "meaning": "胜过；胜利"},
    "败": {"pinyin": "bài", "meaning": "失败；败北"},
    "输": {"pinyin": "shū", "meaning": "输赢；输送"},
    "赢": {"pinyin": "yíng", "meaning": "输赢；赢得"},
    "得": {"pinyin": "dé", "meaning": "赢得；得到"},
    "失": {"pinyin": "shī", "meaning": "失去；丢失"},
    
    # 更多获得词汇
    "获": {"pinyin": "huò", "meaning": "获得；收获"},
    "收": {"pinyin": "shōu", "meaning": "收获；收集"},
    "集": {"pinyin": "jí", "meaning": "收集；集合"},
    "聚": {"pinyin": "jù", "meaning": "聚集；聚会"},
    "会": {"pinyin": "huì", "meaning": "聚会；会议"},
    "议": {"pinyin": "yì", "meaning": "会议；议论"},
    "论": {"pinyin": "lùn", "meaning": "议论；理论"},
    "讨": {"pinyin": "tǎo", "meaning": "讨论；讨厌"},
    "厌": {"pinyin": "yàn", "meaning": "讨厌；厌恶"},
    "恶": {"pinyin": "wù", "meaning": "厌恶；恶心"},
    
    # 更多喜好词汇
    "喜": {"pinyin": "xǐ", "meaning": "喜欢；喜悦"},
    "欢": {"pinyin": "huān", "meaning": "喜欢；欢乐"},
    "爱": {"pinyin": "ài", "meaning": "喜爱；爱情"},
    "恨": {"pinyin": "hèn", "meaning": "仇恨；恨不得"},
    "仇": {"pinyin": "chóu", "meaning": "仇恨；仇人"},
    "敌": {"pinyin": "dí", "meaning": "敌人；敌对"},
    "友": {"pinyin": "yǒu", "meaning": "朋友；友好"},
    "朋": {"pinyin": "péng", "meaning": "朋友；朋党"},
    "伙": {"pinyin": "huǒ", "meaning": "伙伴；伙食"},
    "伴": {"pinyin": "bàn", "meaning": "伙伴；陪伴"},
    
    # 更多关系词汇
    "陪": {"pinyin": "péi", "meaning": "陪伴；陪同"},
    "同": {"pinyin": "tóng", "meaning": "陪同；相同"},
    "异": {"pinyin": "yì", "meaning": "差异；异常"},
    "差": {"pinyin": "chā", "meaning": "差异；差别"},
    "似": {"pinyin": "sì", "meaning": "相似；似乎"},
    "像": {"pinyin": "xiàng", "meaning": "相像；好像"},
    "仿": {"pinyin": "fǎng", "meaning": "仿佛；模仿"},
    "佛": {"pinyin": "fó", "meaning": "仿佛；佛教"},
    "模": {"pinyin": "mó", "meaning": "模仿；模型"},
    "拟": {"pinyin": "nǐ", "meaning": "模拟；拟定"},
    
    # 更多创造词汇
    "创": {"pinyin": "chuàng", "meaning": "创造；创新"},
    "造": {"pinyin": "zào", "meaning": "创造；制造"},
    "制": {"pinyin": "zhì", "meaning": "制造；制度"},
    "产": {"pinyin": "chǎn", "meaning": "生产；产品"},
    "生": {"pinyin": "shēng", "meaning": "生产；生活"},
    "育": {"pinyin": "yù", "meaning": "生育；教育"},
    "养": {"pinyin": "yǎng", "meaning": "养育；养成"},
    "成": {"pinyin": "chéng", "meaning": "养成；成功"},
    "功": {"pinyin": "gōng", "meaning": "成功；功劳"},
    "劳": {"pinyin": "láo", "meaning": "功劳；劳动"},
    
    # 更多努力词汇
    "努": {"pinyin": "nǔ", "meaning": "努力；努嘴"},
    "力": {"pinyin": "lì", "meaning": "努力；力量"},
    "勤": {"pinyin": "qín", "meaning": "勤奋；勤劳"},
    "奋": {"pinyin": "fèn", "meaning": "勤奋；奋斗"},
    "斗": {"pinyin": "dòu", "meaning": "奋斗；斗争"},
    "争": {"pinyin": "zhēng", "meaning": "斗争；争取"},
    "取": {"pinyin": "qǔ", "meaning": "争取；取得"},
    "拼": {"pinyin": "pīn", "meaning": "拼搏；拼音"},
    "搏": {"pinyin": "bó", "meaning": "拼搏；搏击"},
    "击": {"pinyin": "jī", "meaning": "搏击；打击"},
}

def batch_update_characters_16():
    """第十六批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_16_CHARACTERS.items():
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
    print("开始第十六批批量更新一级汉字数据...")
    success = batch_update_characters_16()
    if success:
        print("第十六批批量更新完成！")
    else:
        print("第十六批批量更新失败！")
