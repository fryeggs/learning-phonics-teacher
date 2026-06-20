#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第九批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第九批常用汉字数据
BATCH_9_CHARACTERS = {
    # 更多基础汉字
    "买": {"pinyin": "mǎi", "meaning": "购买；买东西"},
    "卖": {"pinyin": "mài", "meaning": "出售；卖东西"},
    "购": {"pinyin": "gòu", "meaning": "购买；采购"},
    "售": {"pinyin": "shòu", "meaning": "出售；销售"},
    "价": {"pinyin": "jià", "meaning": "价格；价钱"},
    "格": {"pinyin": "gé", "meaning": "格子；价格"},
    "贵": {"pinyin": "guì", "meaning": "昂贵；贵重"},
    "便": {"pinyin": "pián", "meaning": "便宜；方便"},
    "宜": {"pinyin": "yí", "meaning": "适宜；便宜"},
    "廉": {"pinyin": "lián", "meaning": "廉价；廉洁"},
    
    # 更多动词
    "拿": {"pinyin": "ná", "meaning": "拿取；携带"},
    "取": {"pinyin": "qǔ", "meaning": "取得；拿取"},
    "放": {"pinyin": "fàng", "meaning": "放置；释放"},
    "置": {"pinyin": "zhì", "meaning": "放置；设置"},
    "摆": {"pinyin": "bǎi", "meaning": "摆放；摆设"},
    "排": {"pinyin": "pái", "meaning": "排列；排队"},
    "列": {"pinyin": "liè", "meaning": "排列；列举"},
    "举": {"pinyin": "jǔ", "meaning": "举起；举办"},
    "抬": {"pinyin": "tái", "meaning": "抬起；抬头"},
    "提": {"pinyin": "tí", "meaning": "提起；提醒"},
    
    # 更多形容词
    "干": {"pinyin": "gān", "meaning": "干燥；干净"},
    "净": {"pinyin": "jìng", "meaning": "干净；清净"},
    "脏": {"pinyin": "zāng", "meaning": "脏的；肮脏"},
    "乱": {"pinyin": "luàn", "meaning": "混乱；乱七八糟"},
    "整": {"pinyin": "zhěng", "meaning": "整齐；整理"},
    "齐": {"pinyin": "qí", "meaning": "整齐；一齐"},
    "乖": {"pinyin": "guāi", "meaning": "乖巧；听话"},
    "巧": {"pinyin": "qiǎo", "meaning": "巧妙；技巧"},
    "笨": {"pinyin": "bèn", "meaning": "笨拙；愚笨"},
    "拙": {"pinyin": "zhuō", "meaning": "笨拙；拙劣"},
    
    # 更多数字词汇
    "千": {"pinyin": "qiān", "meaning": "一千；千万"},
    "万": {"pinyin": "wàn", "meaning": "一万；万分"},
    "亿": {"pinyin": "yì", "meaning": "一亿；亿万"},
    "兆": {"pinyin": "zhào", "meaning": "兆；预兆"},
    "数": {"pinyin": "shù", "meaning": "数字；数量"},
    "量": {"pinyin": "liàng", "meaning": "数量；重量"},
    "计": {"pinyin": "jì", "meaning": "计算；计划"},
    "算": {"pinyin": "suàn", "meaning": "计算；算数"},
    "加": {"pinyin": "jiā", "meaning": "加法；增加"},
    "减": {"pinyin": "jiǎn", "meaning": "减法；减少"},
    
    # 更多运算词汇
    "乘": {"pinyin": "chéng", "meaning": "乘法；乘坐"},
    "除": {"pinyin": "chú", "meaning": "除法；除了"},
    "等": {"pinyin": "děng", "meaning": "等于；等待"},
    "于": {"pinyin": "yú", "meaning": "于；在于"},
    "比": {"pinyin": "bǐ", "meaning": "比较；比赛"},
    "较": {"pinyin": "jiào", "meaning": "比较；较量"},
    "赛": {"pinyin": "sài", "meaning": "比赛；竞赛"},
    "竞": {"pinyin": "jìng", "meaning": "竞争；竞赛"},
    "争": {"pinyin": "zhēng", "meaning": "争夺；争论"},
    "夺": {"pinyin": "duó", "meaning": "争夺；夺取"},
    
    # 更多学科词汇
    "数": {"pinyin": "shù", "meaning": "数学；数字"},
    "理": {"pinyin": "lǐ", "meaning": "物理；道理"},
    "化": {"pinyin": "huà", "meaning": "化学；变化"},
    "史": {"pinyin": "shǐ", "meaning": "历史；史书"},
    "地": {"pinyin": "dì", "meaning": "地理；土地"},
    "政": {"pinyin": "zhèng", "meaning": "政治；政府"},
    "治": {"pinyin": "zhì", "meaning": "治理；医治"},
    "府": {"pinyin": "fǔ", "meaning": "政府；府第"},
    "法": {"pinyin": "fǎ", "meaning": "法律；方法"},
    "律": {"pinyin": "lǜ", "meaning": "法律；规律"},
    
    # 更多艺术词汇
    "音": {"pinyin": "yīn", "meaning": "音乐；声音"},
    "乐": {"pinyin": "yuè", "meaning": "音乐；快乐"},
    "歌": {"pinyin": "gē", "meaning": "歌曲；唱歌"},
    "曲": {"pinyin": "qǔ", "meaning": "歌曲；弯曲"},
    "舞": {"pinyin": "wǔ", "meaning": "舞蹈；跳舞"},
    "蹈": {"pinyin": "dǎo", "meaning": "舞蹈；蹈海"},
    "戏": {"pinyin": "xì", "meaning": "戏剧；游戏"},
    "剧": {"pinyin": "jù", "meaning": "戏剧；剧本"},
    "演": {"pinyin": "yǎn", "meaning": "表演；演出"},
    "奏": {"pinyin": "zòu", "meaning": "演奏；奏乐"},
    
    # 更多体育词汇
    "跑": {"pinyin": "pǎo", "meaning": "跑步；奔跑"},
    "步": {"pinyin": "bù", "meaning": "步伐；走步"},
    "跳": {"pinyin": "tiào", "meaning": "跳跃；跳舞"},
    "跃": {"pinyin": "yuè", "meaning": "跳跃；飞跃"},
    "游": {"pinyin": "yóu", "meaning": "游泳；游戏"},
    "泳": {"pinyin": "yǒng", "meaning": "游泳；泳池"},
    "球": {"pinyin": "qiú", "meaning": "球类；足球"},
    "踢": {"pinyin": "tī", "meaning": "踢球；踢腿"},
    "打": {"pinyin": "dǎ", "meaning": "打球；打击"},
    "击": {"pinyin": "jī", "meaning": "打击；击打"},
    
    # 更多交通词汇
    "车": {"pinyin": "chē", "meaning": "汽车；车辆"},
    "辆": {"pinyin": "liàng", "meaning": "车辆；一辆"},
    "船": {"pinyin": "chuán", "meaning": "船只；轮船"},
    "只": {"pinyin": "zhī", "meaning": "船只；一只"},
    "飞": {"pinyin": "fēi", "meaning": "飞行；飞机"},
    "机": {"pinyin": "jī", "meaning": "飞机；机器"},
    "火": {"pinyin": "huǒ", "meaning": "火车；火焰"},
    "轮": {"pinyin": "lún", "meaning": "轮船；车轮"},
    "骑": {"pinyin": "qí", "meaning": "骑车；骑马"},
    "驾": {"pinyin": "jià", "meaning": "驾驶；驾车"},
    
    # 更多建筑词汇
    "楼": {"pinyin": "lóu", "meaning": "楼房；高楼"},
    "层": {"pinyin": "céng", "meaning": "楼层；层次"},
    "墙": {"pinyin": "qiáng", "meaning": "墙壁；围墙"},
    "壁": {"pinyin": "bì", "meaning": "墙壁；壁画"},
    "顶": {"pinyin": "dǐng", "meaning": "屋顶；顶部"},
    "底": {"pinyin": "dǐ", "meaning": "底部；到底"},
    "角": {"pinyin": "jiǎo", "meaning": "角落；角度"},
    "落": {"pinyin": "luò", "meaning": "角落；落下"},
    "院": {"pinyin": "yuàn", "meaning": "院子；医院"},
    "园": {"pinyin": "yuán", "meaning": "花园；公园"},
    
    # 更多自然词汇
    "山": {"pinyin": "shān", "meaning": "山峰；高山"},
    "峰": {"pinyin": "fēng", "meaning": "山峰；高峰"},
    "河": {"pinyin": "hé", "meaning": "河流；小河"},
    "流": {"pinyin": "liú", "meaning": "流水；流动"},
    "湖": {"pinyin": "hú", "meaning": "湖泊；湖水"},
    "泊": {"pinyin": "bó", "meaning": "湖泊；停泊"},
    "海": {"pinyin": "hǎi", "meaning": "大海；海洋"},
    "洋": {"pinyin": "yáng", "meaning": "海洋；洋人"},
    "岛": {"pinyin": "dǎo", "meaning": "岛屿；小岛"},
    "屿": {"pinyin": "yǔ", "meaning": "岛屿；小屿"},
    
    # 更多天体词汇
    "日": {"pinyin": "rì", "meaning": "太阳；日子"},
    "月": {"pinyin": "yuè", "meaning": "月亮；月份"},
    "星": {"pinyin": "xīng", "meaning": "星星；明星"},
    "辰": {"pinyin": "chén", "meaning": "星辰；时辰"},
    "宙": {"pinyin": "zhòu", "meaning": "宇宙；时空"},
    "宇": {"pinyin": "yǔ", "meaning": "宇宙；房屋"},
    "空": {"pinyin": "kōng", "meaning": "天空；空间"},
    "间": {"pinyin": "jiān", "meaning": "空间；时间"},
    "球": {"pinyin": "qiú", "meaning": "地球；球体"},
    "体": {"pinyin": "tǐ", "meaning": "身体；物体"},
    
    # 更多科技词汇
    "电": {"pinyin": "diàn", "meaning": "电力；电器"},
    "力": {"pinyin": "lì", "meaning": "力量；电力"},
    "脑": {"pinyin": "nǎo", "meaning": "电脑；大脑"},
    "网": {"pinyin": "wǎng", "meaning": "网络；渔网"},
    "络": {"pinyin": "luò", "meaning": "网络；联络"},
    "联": {"pinyin": "lián", "meaning": "联系；联合"},
    "系": {"pinyin": "xì", "meaning": "联系；系统"},
    "统": {"pinyin": "tǒng", "meaning": "系统；统一"},
    "信": {"pinyin": "xìn", "meaning": "信息；相信"},
    "息": {"pinyin": "xī", "meaning": "信息；休息"},
    
    # 更多医疗词汇
    "药": {"pinyin": "yào", "meaning": "药物；吃药"},
    "物": {"pinyin": "wù", "meaning": "药物；事物"},
    "针": {"pinyin": "zhēn", "meaning": "针头；打针"},
    "头": {"pinyin": "tóu", "meaning": "头部；针头"},
    "片": {"pinyin": "piàn", "meaning": "药片；一片"},
    "丸": {"pinyin": "wán", "meaning": "药丸；丸子"},
    "膏": {"pinyin": "gāo", "meaning": "药膏；牙膏"},
    "水": {"pinyin": "shuǐ", "meaning": "药水；水"},
    "粉": {"pinyin": "fěn", "meaning": "药粉；面粉"},
    "液": {"pinyin": "yè", "meaning": "液体；药液"},
}

def batch_update_characters_9():
    """第九批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_9_CHARACTERS.items():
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
    print("开始第九批批量更新一级汉字数据...")
    success = batch_update_characters_9()
    if success:
        print("第九批批量更新完成！")
    else:
        print("第九批批量更新失败！")
