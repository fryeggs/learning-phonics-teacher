#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第三十七批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第三十七批常用汉字数据（继续缺失列表）
BATCH_37_CHARACTERS = {
    # 继续缺失列表的汉字
    "汹": {"pinyin": "xiōng", "meaning": "汹涌；凶猛"},
    "泛": {"pinyin": "fàn", "meaning": "泛滥；广泛"},
    "沧": {"pinyin": "cāng", "meaning": "沧海；沧桑"},
    "沪": {"pinyin": "hù", "meaning": "沪江；上海"},
    "沈": {"pinyin": "shěn", "meaning": "沈阳；姓氏"},
    "沉": {"pinyin": "chén", "meaning": "沉重；下沉"},
    "沁": {"pinyin": "qìn", "meaning": "沁人；渗透"},
    "忱": {"pinyin": "chén", "meaning": "忱诚；真诚"},
    "宋": {"pinyin": "sòng", "meaning": "宋朝；姓氏"},
    "牢": {"pinyin": "láo", "meaning": "牢固；监牢"},
    
    # 更多水相关汉字
    "究": {"pinyin": "jiū", "meaning": "究竟；研究"},
    "穷": {"pinyin": "qióng", "meaning": "穷困；贫穷"},
    "灾": {"pinyin": "zāi", "meaning": "灾难；火灾"},
    "启": {"pinyin": "qǐ", "meaning": "启发；开启"},
    "评": {"pinyin": "píng", "meaning": "评价；评论"},
    "祀": {"pinyin": "sì", "meaning": "祭祀；祀奉"},
    "罕": {"pinyin": "hǎn", "meaning": "罕见；稀罕"},
    "译": {"pinyin": "yì", "meaning": "翻译；译文"},
    "君": {"pinyin": "jūn", "meaning": "君主；君子"},
    "灵": {"pinyin": "líng", "meaning": "灵魂；灵活"},
    
    # 更多精神类汉字
    "即": {"pinyin": "jí", "meaning": "即将；立即"},
    "屁": {"pinyin": "pì", "meaning": "屁股；放屁"},
    "尿": {"pinyin": "niào", "meaning": "尿液；小便"},
    "局": {"pinyin": "jú", "meaning": "局面；局部"},
    "阿": {"pinyin": "ā", "meaning": "阿姨；阿拉"},
    "陈": {"pinyin": "chén", "meaning": "陈旧；姓氏"},
    "坠": {"pinyin": "zhuì", "meaning": "坠落；下坠"},
    "妓": {"pinyin": "jì", "meaning": "妓女；娼妓"},
    "妙": {"pinyin": "miào", "meaning": "妙用；奇妙"},
    "妖": {"pinyin": "yāo", "meaning": "妖怪；妖艳"},
    
    # 更多女性相关汉字
    "妨": {"pinyin": "fáng", "meaning": "妨碍；阻妨"},
    "妒": {"pinyin": "dù", "meaning": "妒忌；嫉妒"},
    "矣": {"pinyin": "yǐ", "meaning": "矣哉；语气"},
    "纬": {"pinyin": "wěi", "meaning": "纬度；经纬"},
    "驱": {"pinyin": "qū", "meaning": "驱动；驱赶"},
    "纯": {"pinyin": "chún", "meaning": "纯洁；纯净"},
    "纲": {"pinyin": "gāng", "meaning": "纲领；纲要"},
    "纳": {"pinyin": "nà", "meaning": "纳入；接纳"},
    "驳": {"pinyin": "bó", "meaning": "驳斥；反驳"},
    "纵": {"pinyin": "zòng", "meaning": "纵横；放纵"},
    
    # 更多纺织类汉字
    "纷": {"pinyin": "fēn", "meaning": "纷乱；纷争"},
    "纹": {"pinyin": "wén", "meaning": "纹理；花纹"},
    "纺": {"pinyin": "fǎng", "meaning": "纺织；纺纱"},
    "纽": {"pinyin": "niǔ", "meaning": "纽扣；纽带"},
    "武": {"pinyin": "wǔ", "meaning": "武术；武器"},
    "玫": {"pinyin": "méi", "meaning": "玫瑰；玫红"},
    "卦": {"pinyin": "guà", "meaning": "卦象；八卦"},
    "坷": {"pinyin": "kē", "meaning": "坎坷；土块"},
    "坯": {"pinyin": "pī", "meaning": "坯子；毛坯"},
    "坪": {"pinyin": "píng", "meaning": "坪地；草坪"},
    
    # 更多地形类汉字
    "坦": {"pinyin": "tǎn", "meaning": "坦率；平坦"},
    "坤": {"pinyin": "kūn", "meaning": "坤宁；大地"},
    "者": {"pinyin": "zhě", "meaning": "者流；的人"},
    "垃": {"pinyin": "lā", "meaning": "垃圾；废物"},
    "坡": {"pinyin": "pō", "meaning": "坡度；山坡"},
    "披": {"pinyin": "pī", "meaning": "披肩；披露"},
    "茉": {"pinyin": "mò", "meaning": "茉莉；花名"},
    "昔": {"pinyin": "xī", "meaning": "昔日；往昔"},
    "苛": {"pinyin": "kē", "meaning": "苛刻；严苛"},
    "茂": {"pinyin": "mào", "meaning": "茂盛；繁茂"},
    
    # 更多植物类汉字
    "苟": {"pinyin": "gǒu", "meaning": "苟且；苟同"},
    "苑": {"pinyin": "yuàn", "meaning": "苑囿；花园"},
    "苞": {"pinyin": "bāo", "meaning": "苞谷；花苞"},
    "茁": {"pinyin": "zhuó", "meaning": "茁壮；茁长"},
    "茎": {"pinyin": "jīng", "meaning": "茎干；根茎"},
    "苔": {"pinyin": "tái", "meaning": "苔藓；青苔"},
    "茅": {"pinyin": "máo", "meaning": "茅草；茅屋"},
    "枉": {"pinyin": "wǎng", "meaning": "枉然；冤枉"},
    "枢": {"pinyin": "shū", "meaning": "枢纽；中枢"},
    "枚": {"pinyin": "méi", "meaning": "枚举；一枚"},
    
    # 更多树木类汉字
    "析": {"pinyin": "xī", "meaning": "分析；解析"},
    "杭": {"pinyin": "háng", "meaning": "杭州；杭绸"},
    "杰": {"pinyin": "jié", "meaning": "杰出；英杰"},
    "丧": {"pinyin": "sāng", "meaning": "丧失；丧事"},
    "刺": {"pinyin": "cì", "meaning": "刺激；刺伤"},
    "郁": {"pinyin": "yù", "meaning": "郁闷；郁金"},
    "矾": {"pinyin": "fán", "meaning": "矾石；明矾"},
    "矿": {"pinyin": "kuàng", "meaning": "矿物；矿山"},
    "厕": {"pinyin": "cè", "meaning": "厕所；茅厕"},
    "奔": {"pinyin": "bēn", "meaning": "奔跑；奔波"},
    
    # 更多动作类汉字
    "奋": {"pinyin": "fèn", "meaning": "奋斗；奋发"},
    "态": {"pinyin": "tài", "meaning": "态度；状态"},
    "欧": {"pinyin": "ōu", "meaning": "欧洲；欧元"},
    "垄": {"pinyin": "lǒng", "meaning": "垄断；田垄"},
    "妻": {"pinyin": "qī", "meaning": "妻子；夫妻"},
    "轰": {"pinyin": "hōng", "meaning": "轰炸；轰鸣"},
    "顷": {"pinyin": "qǐng", "meaning": "顷刻；公顷"},
    "转": {"pinyin": "zhuǎn", "meaning": "转动；转变"},
    "斩": {"pinyin": "zhǎn", "meaning": "斩断；斩杀"},
    "轮": {"pinyin": "lún", "meaning": "轮子；轮流"},
    
    # 更多轮流类汉字
    "软": {"pinyin": "ruǎn", "meaning": "软件；柔软"},
    "到": {"pinyin": "dào", "meaning": "到达；到来"},
    "非": {"pinyin": "fēi", "meaning": "非常；不是"},
    "叔": {"pinyin": "shū", "meaning": "叔叔；叔父"},
    "肯": {"pinyin": "kěn", "meaning": "肯定；肯干"},
    "齿": {"pinyin": "chǐ", "meaning": "齿轮；牙齿"},
    "些": {"pinyin": "xiē", "meaning": "一些；这些"},
    "虎": {"pinyin": "hǔ", "meaning": "老虎；虎威"},
    "虏": {"pinyin": "lǔ", "meaning": "俘虏；虏获"},
    "肾": {"pinyin": "shèn", "meaning": "肾脏；肾虚"},
    
    # 更多器官类汉字
    "贤": {"pinyin": "xián", "meaning": "贤能；贤惠"},
    "尚": {"pinyin": "shàng", "meaning": "尚且；时尚"},
    "旺": {"pinyin": "wàng", "meaning": "旺盛；兴旺"},
    "具": {"pinyin": "jù", "meaning": "具体；工具"},
    "果": {"pinyin": "guǒ", "meaning": "果实；结果"},
    "味": {"pinyin": "wèi", "meaning": "味道；滋味"},
    "昆": {"pinyin": "kūn", "meaning": "昆虫；昆仑"},
    "国": {"pinyin": "guó", "meaning": "国家；祖国"},
    "昌": {"pinyin": "chāng", "meaning": "昌盛；繁昌"},
    "畅": {"pinyin": "chàng", "meaning": "畅通；流畅"},
    
    # 更多繁荣类汉字
    "明": {"pinyin": "míng", "meaning": "明亮；明天"},
    "易": {"pinyin": "yì", "meaning": "容易；交易"},
    "昂": {"pinyin": "áng", "meaning": "昂扬；昂贵"},
    "典": {"pinyin": "diǎn", "meaning": "典型；字典"},
    "固": {"pinyin": "gù", "meaning": "固定；坚固"},
    "忠": {"pinyin": "zhōng", "meaning": "忠诚；忠实"},
    "咐": {"pinyin": "fù", "meaning": "吩咐；嘱咐"},
    "呼": {"pinyin": "hū", "meaning": "呼吸；呼叫"},
    "鸣": {"pinyin": "míng", "meaning": "鸣叫；鸣响"},
    "咏": {"pinyin": "yǒng", "meaning": "咏唱；歌咏"},
    
    # 更多声音类汉字
    "呢": {"pinyin": "ne", "meaning": "呢子；语气"},
    "岸": {"pinyin": "àn", "meaning": "岸边；河岸"},
    "岩": {"pinyin": "yán", "meaning": "岩石；岩洞"},
    "帖": {"pinyin": "tiē", "meaning": "字帖；帖子"},
    "罗": {"pinyin": "luó", "meaning": "罗列；姓氏"},
    "帧": {"pinyin": "zhēn", "meaning": "帧数；画帧"},
    "帘": {"pinyin": "lián", "meaning": "门帘；窗帘"},
    "帜": {"pinyin": "zhì", "meaning": "旗帜；标帜"},
    "弧": {"pinyin": "hú", "meaning": "弧形；弧线"},
    "弦": {"pinyin": "xián", "meaning": "弦乐；琴弦"},
}

def batch_update_characters_37():
    """第三十七批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_37_CHARACTERS.items():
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
    print("开始第三十七批批量更新一级汉字数据...")
    success = batch_update_characters_37()
    if success:
        print("第三十七批批量更新完成！")
    else:
        print("第三十七批批量更新失败！")
