#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十三批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第十三批常用汉字数据
BATCH_13_CHARACTERS = {
    # 更多基础汉字
    "做": {"pinyin": "zuò", "meaning": "做事；制作"},
    "作": {"pinyin": "zuò", "meaning": "工作；作业"},
    "干": {"pinyin": "gàn", "meaning": "干活；干燥"},
    "活": {"pinyin": "huó", "meaning": "干活；生活"},
    "事": {"pinyin": "shì", "meaning": "事情；做事"},
    "情": {"pinyin": "qíng", "meaning": "事情；感情"},
    "务": {"pinyin": "wù", "meaning": "事务；任务"},
    "任": {"pinyin": "rèn", "meaning": "任务；担任"},
    "担": {"pinyin": "dān", "meaning": "担任；担心"},
    "负": {"pinyin": "fù", "meaning": "负责；负担"},
    
    # 更多动词
    "洗": {"pinyin": "xǐ", "meaning": "洗涤；清洗"},
    "刷": {"pinyin": "shuā", "meaning": "刷洗；刷牙"},
    "擦": {"pinyin": "cā", "meaning": "擦拭；摩擦"},
    "抹": {"pinyin": "mǒ", "meaning": "抹去；涂抹"},
    "涂": {"pinyin": "tú", "meaning": "涂抹；涂料"},
    "刮": {"pinyin": "guā", "meaning": "刮风；刮胡子"},
    "削": {"pinyin": "xiāo", "meaning": "削减；削皮"},
    "切": {"pinyin": "qiē", "meaning": "切割；切菜"},
    "割": {"pinyin": "gē", "meaning": "割草；收割"},
    "砍": {"pinyin": "kǎn", "meaning": "砍伐；砍柴"},
    
    # 更多形容词
    "粗": {"pinyin": "cū", "meaning": "粗糙；粗大"},
    "细": {"pinyin": "xì", "meaning": "细致；细小"},
    "尖": {"pinyin": "jiān", "meaning": "尖锐；尖端"},
    "钝": {"pinyin": "dùn", "meaning": "钝器；迟钝"},
    "锋": {"pinyin": "fēng", "meaning": "锋利；先锋"},
    "利": {"pinyin": "lì", "meaning": "锋利；利益"},
    "益": {"pinyin": "yì", "meaning": "利益；有益"},
    "害": {"pinyin": "hài", "meaning": "害怕；伤害"},
    "损": {"pinyin": "sǔn", "meaning": "损失；损害"},
    "失": {"pinyin": "shī", "meaning": "失去；丢失"},
    
    # 更多蔬菜词汇
    "菜": {"pinyin": "cài", "meaning": "蔬菜；菜肴"},
    "萝": {"pinyin": "luó", "meaning": "萝卜；胡萝卜"},
    "卜": {"pinyin": "bo", "meaning": "萝卜；占卜"},
    "白": {"pinyin": "bái", "meaning": "白菜；白色"},
    "青": {"pinyin": "qīng", "meaning": "青菜；青色"},
    "韭": {"pinyin": "jiǔ", "meaning": "韭菜；韭黄"},
    "葱": {"pinyin": "cōng", "meaning": "大葱；葱花"},
    "蒜": {"pinyin": "suàn", "meaning": "大蒜；蒜苗"},
    "姜": {"pinyin": "jiāng", "meaning": "生姜；姜汤"},
    "椒": {"pinyin": "jiāo", "meaning": "辣椒；花椒"},
    
    # 更多调料词汇
    "盐": {"pinyin": "yán", "meaning": "食盐；盐巴"},
    "糖": {"pinyin": "táng", "meaning": "白糖；糖果"},
    "醋": {"pinyin": "cù", "meaning": "食醋；醋酸"},
    "酱": {"pinyin": "jiàng", "meaning": "酱油；豆酱"},
    "油": {"pinyin": "yóu", "meaning": "食用油；汽油"},
    "味": {"pinyin": "wèi", "meaning": "味精；味道"},
    "精": {"pinyin": "jīng", "meaning": "味精；精神"},
    "料": {"pinyin": "liào", "meaning": "调料；材料"},
    "香": {"pinyin": "xiāng", "meaning": "香料；香味"},
    "辣": {"pinyin": "là", "meaning": "辣椒；辛辣"},
    
    # 更多厨具词汇
    "锅": {"pinyin": "guō", "meaning": "锅子；炒锅"},
    "铲": {"pinyin": "chǎn", "meaning": "锅铲；铲子"},
    "勺": {"pinyin": "sháo", "meaning": "勺子；汤勺"},
    "筷": {"pinyin": "kuài", "meaning": "筷子；一双筷子"},
    "叉": {"pinyin": "chā", "meaning": "叉子；餐叉"},
    "刀": {"pinyin": "dāo", "meaning": "刀子；菜刀"},
    "板": {"pinyin": "bǎn", "meaning": "菜板；木板"},
    "盆": {"pinyin": "pén", "meaning": "盆子；脸盆"},
    "桶": {"pinyin": "tǒng", "meaning": "水桶；垃圾桶"},
    "缸": {"pinyin": "gāng", "meaning": "水缸；鱼缸"},
    
    # 更多服装词汇
    "衫": {"pinyin": "shān", "meaning": "衬衫；汗衫"},
    "裙": {"pinyin": "qún", "meaning": "裙子；连衣裙"},
    "裤": {"pinyin": "kù", "meaning": "裤子；长裤"},
    "袜": {"pinyin": "wà", "meaning": "袜子；丝袜"},
    "鞋": {"pinyin": "xié", "meaning": "鞋子；皮鞋"},
    "靴": {"pinyin": "xuē", "meaning": "靴子；雨靴"},
    "帽": {"pinyin": "mào", "meaning": "帽子；草帽"},
    "巾": {"pinyin": "jīn", "meaning": "毛巾；手巾"},
    "围": {"pinyin": "wéi", "meaning": "围巾；围裙"},
    "套": {"pinyin": "tào", "meaning": "套装；手套"},
    
    # 更多玩具词汇
    "具": {"pinyin": "jù", "meaning": "玩具；工具"},
    "偶": {"pinyin": "ǒu", "meaning": "玩偶；偶然"},
    "娃": {"pinyin": "wá", "meaning": "娃娃；洋娃娃"},
    "熊": {"pinyin": "xióng", "meaning": "熊猫；玩具熊"},
    "积": {"pinyin": "jī", "meaning": "积木；积累"},
    "拼": {"pinyin": "pīn", "meaning": "拼图；拼音"},
    "图": {"pinyin": "tú", "meaning": "拼图；图画"},
    "模": {"pinyin": "mó", "meaning": "模型；模仿"},
    "型": {"pinyin": "xíng", "meaning": "模型；类型"},
    "枪": {"pinyin": "qiāng", "meaning": "玩具枪；手枪"},
    
    # 更多文具词汇
    "笔": {"pinyin": "bǐ", "meaning": "笔；铅笔"},
    "铅": {"pinyin": "qiān", "meaning": "铅笔；铅丝"},
    "钢": {"pinyin": "gāng", "meaning": "钢笔；钢铁"},
    "毛": {"pinyin": "máo", "meaning": "毛笔；毛发"},
    "墨": {"pinyin": "mò", "meaning": "墨水；墨汁"},
    "纸": {"pinyin": "zhǐ", "meaning": "纸张；白纸"},
    "本": {"pinyin": "běn", "meaning": "本子；课本"},
    "册": {"pinyin": "cè", "meaning": "册子；手册"},
    "夹": {"pinyin": "jiā", "meaning": "文件夹；夹子"},
    "袋": {"pinyin": "dài", "meaning": "书袋；口袋"},
    
    # 更多电器词汇
    "视": {"pinyin": "shì", "meaning": "电视；视觉"},
    "脑": {"pinyin": "nǎo", "meaning": "电脑；大脑"},
    "话": {"pinyin": "huà", "meaning": "电话；说话"},
    "灯": {"pinyin": "dēng", "meaning": "电灯；台灯"},
    "扇": {"pinyin": "shàn", "meaning": "电扇；扇子"},
    "箱": {"pinyin": "xiāng", "meaning": "冰箱；箱子"},
    "机": {"pinyin": "jī", "meaning": "洗衣机；飞机"},
    "器": {"pinyin": "qì", "meaning": "电器；器具"},
    "具": {"pinyin": "jù", "meaning": "器具；工具"},
    "设": {"pinyin": "shè", "meaning": "设备；设置"},
    
    # 更多房间词汇
    "厨": {"pinyin": "chú", "meaning": "厨房；厨师"},
    "卫": {"pinyin": "wèi", "meaning": "卫生间；保卫"},
    "浴": {"pinyin": "yù", "meaning": "浴室；洗浴"},
    "室": {"pinyin": "shì", "meaning": "房室；教室"},
    "厅": {"pinyin": "tīng", "meaning": "客厅；大厅"},
    "卧": {"pinyin": "wò", "meaning": "卧室；卧床"},
    "阳": {"pinyin": "yáng", "meaning": "阳台；太阳"},
    "台": {"pinyin": "tái", "meaning": "阳台；舞台"},
    "廊": {"pinyin": "láng", "meaning": "走廊；长廊"},
    "梯": {"pinyin": "tī", "meaning": "楼梯；梯子"},
    
    # 更多交通词汇
    "站": {"pinyin": "zhàn", "meaning": "车站；站立"},
    "停": {"pinyin": "tíng", "meaning": "停车；停止"},
    "场": {"pinyin": "chǎng", "meaning": "停车场；广场"},
    "库": {"pinyin": "kù", "meaning": "车库；仓库"},
    "票": {"pinyin": "piào", "meaning": "车票；票据"},
    "证": {"pinyin": "zhèng", "meaning": "证件；证明"},
    "照": {"pinyin": "zhào", "meaning": "驾照；照片"},
    "驶": {"pinyin": "shǐ", "meaning": "驾驶；行驶"},
    "驾": {"pinyin": "jià", "meaning": "驾驶；驾车"},
    "骑": {"pinyin": "qí", "meaning": "骑车；骑马"},
    
    # 更多医疗词汇
    "院": {"pinyin": "yuàn", "meaning": "医院；院子"},
    "科": {"pinyin": "kē", "meaning": "科室；学科"},
    "诊": {"pinyin": "zhěn", "meaning": "诊断；门诊"},
    "断": {"pinyin": "duàn", "meaning": "诊断；断开"},
    "查": {"pinyin": "chá", "meaning": "检查；查看"},
    "验": {"pinyin": "yàn", "meaning": "检验；试验"},
    "针": {"pinyin": "zhēn", "meaning": "打针；针头"},
    "药": {"pinyin": "yào", "meaning": "药物；吃药"},
    "片": {"pinyin": "piàn", "meaning": "药片；一片"},
    "丸": {"pinyin": "wán", "meaning": "药丸；丸子"},
    
    # 更多银行词汇
    "银": {"pinyin": "yín", "meaning": "银行；银子"},
    "行": {"pinyin": "háng", "meaning": "银行；行走"},
    "存": {"pinyin": "cún", "meaning": "存钱；存在"},
    "取": {"pinyin": "qǔ", "meaning": "取钱；拿取"},
    "款": {"pinyin": "kuǎn", "meaning": "款项；钱款"},
    "账": {"pinyin": "zhàng", "meaning": "账户；账本"},
    "户": {"pinyin": "hù", "meaning": "账户；户口"},
    "卡": {"pinyin": "kǎ", "meaning": "银行卡；卡片"},
    "码": {"pinyin": "mǎ", "meaning": "密码；号码"},
    "密": {"pinyin": "mì", "meaning": "密码；秘密"},
}

def batch_update_characters_13():
    """第十三批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_13_CHARACTERS.items():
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
    print("开始第十三批批量更新一级汉字数据...")
    success = batch_update_characters_13()
    if success:
        print("第十三批批量更新完成！")
    else:
        print("第十三批批量更新失败！")
