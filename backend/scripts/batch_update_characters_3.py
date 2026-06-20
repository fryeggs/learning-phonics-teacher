#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第三批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第三批常用汉字数据
BATCH_3_CHARACTERS = {
    # 更多基础汉字
    "口": {"pinyin": "kǒu", "meaning": "嘴巴；入口"},
    "目": {"pinyin": "mù", "meaning": "眼睛；目标"},
    "耳": {"pinyin": "ěr", "meaning": "耳朵；听力"},
    "鼻": {"pinyin": "bí", "meaning": "鼻子；嗅觉"},
    "舌": {"pinyin": "shé", "meaning": "舌头；语言"},
    "齿": {"pinyin": "chǐ", "meaning": "牙齿；齿轮"},
    "唇": {"pinyin": "chún", "meaning": "嘴唇；唇部"},
    "喉": {"pinyin": "hóu", "meaning": "喉咙；咽喉"},
    "颈": {"pinyin": "jǐng", "meaning": "脖子；颈部"},
    "肩": {"pinyin": "jiān", "meaning": "肩膀；肩部"},
    
    # 更多身体部位
    "胸": {"pinyin": "xiōng", "meaning": "胸部；胸膛"},
    "背": {"pinyin": "bèi", "meaning": "背部；背后"},
    "腰": {"pinyin": "yāo", "meaning": "腰部；腰间"},
    "腹": {"pinyin": "fù", "meaning": "腹部；肚子"},
    "臂": {"pinyin": "bì", "meaning": "手臂；臂膀"},
    "肘": {"pinyin": "zhǒu", "meaning": "肘部；胳膊肘"},
    "腕": {"pinyin": "wàn", "meaning": "手腕；腕部"},
    "掌": {"pinyin": "zhǎng", "meaning": "手掌；掌心"},
    "指": {"pinyin": "zhǐ", "meaning": "手指；指头"},
    "爪": {"pinyin": "zhǎo", "meaning": "爪子；指甲"},
    
    # 更多动作词汇
    "抓": {"pinyin": "zhuā", "meaning": "抓住；抓取"},
    "握": {"pinyin": "wò", "meaning": "握住；握手"},
    "捏": {"pinyin": "niē", "meaning": "捏住；捏造"},
    "拍": {"pinyin": "pāi", "meaning": "拍打；拍照"},
    "推": {"pinyin": "tuī", "meaning": "推动；推进"},
    "拉": {"pinyin": "lā", "meaning": "拉动；拉扯"},
    "提": {"pinyin": "tí", "meaning": "提起；提高"},
    "举": {"pinyin": "jǔ", "meaning": "举起；举办"},
    "抬": {"pinyin": "tái", "meaning": "抬起；抬头"},
    "扛": {"pinyin": "káng", "meaning": "扛起；承担"},
    
    # 更多感官动词
    "摸": {"pinyin": "mō", "meaning": "摸索；触摸"},
    "碰": {"pinyin": "pèng", "meaning": "碰撞；遇到"},
    "撞": {"pinyin": "zhuàng", "meaning": "撞击；碰撞"},
    "打": {"pinyin": "dǎ", "meaning": "打击；打开"},
    "敲": {"pinyin": "qiāo", "meaning": "敲击；敲门"},
    "按": {"pinyin": "àn", "meaning": "按压；按照"},
    "压": {"pinyin": "yā", "meaning": "压迫；压力"},
    "挤": {"pinyin": "jǐ", "meaning": "挤压；拥挤"},
    "捶": {"pinyin": "chuí", "meaning": "捶打；捶胸"},
    "揉": {"pinyin": "róu", "meaning": "揉搓；揉面"},
    
    # 更多情感词汇
    "喜": {"pinyin": "xǐ", "meaning": "喜欢；高兴"},
    "悲": {"pinyin": "bēi", "meaning": "悲伤；悲哀"},
    "忧": {"pinyin": "yōu", "meaning": "忧愁；担忧"},
    "愁": {"pinyin": "chóu", "meaning": "愁苦；发愁"},
    "烦": {"pinyin": "fán", "meaning": "烦恼；厌烦"},
    "恼": {"pinyin": "nǎo", "meaning": "恼怒；烦恼"},
    "惊": {"pinyin": "jīng", "meaning": "惊讶；惊吓"},
    "吓": {"pinyin": "xià", "meaning": "吓唬；惊吓"},
    "羞": {"pinyin": "xiū", "meaning": "羞耻；害羞"},
    "愧": {"pinyin": "kuì", "meaning": "愧疚；惭愧"},
    
    # 更多天气词汇
    "晴": {"pinyin": "qíng", "meaning": "晴天；晴朗"},
    "阴": {"pinyin": "yīn", "meaning": "阴天；阴暗"},
    "雾": {"pinyin": "wù", "meaning": "雾气；雾霾"},
    "霾": {"pinyin": "mái", "meaning": "雾霾；阴霾"},
    "霜": {"pinyin": "shuāng", "meaning": "霜冻；白霜"},
    "露": {"pinyin": "lù", "meaning": "露水；露珠"},
    "雹": {"pinyin": "báo", "meaning": "冰雹；雹子"},
    "虹": {"pinyin": "hóng", "meaning": "彩虹；虹桥"},
    "闪": {"pinyin": "shǎn", "meaning": "闪电；闪光"},
    "雷": {"pinyin": "léi", "meaning": "雷声；打雷"},
    
    # 更多季节词汇
    "春": {"pinyin": "chūn", "meaning": "春天；春季"},
    "夏": {"pinyin": "xià", "meaning": "夏天；夏季"},
    "秋": {"pinyin": "qiū", "meaning": "秋天；秋季"},
    "冬": {"pinyin": "dōng", "meaning": "冬天；冬季"},
    "暖": {"pinyin": "nuǎn", "meaning": "温暖；暖和"},
    "凉": {"pinyin": "liáng", "meaning": "凉爽；凉快"},
    "热": {"pinyin": "rè", "meaning": "炎热；热度"},
    "冷": {"pinyin": "lěng", "meaning": "寒冷；冷淡"},
    "温": {"pinyin": "wēn", "meaning": "温度；温和"},
    "寒": {"pinyin": "hán", "meaning": "寒冷；严寒"},
    
    # 更多学习词汇
    "学": {"pinyin": "xué", "meaning": "学习；学校"},
    "习": {"pinyin": "xí", "meaning": "学习；习惯"},
    "练": {"pinyin": "liàn", "meaning": "练习；训练"},
    "背": {"pinyin": "bèi", "meaning": "背诵；记忆"},
    "记": {"pinyin": "jì", "meaning": "记住；记录"},
    "忘": {"pinyin": "wàng", "meaning": "忘记；遗忘"},
    "想": {"pinyin": "xiǎng", "meaning": "想念；思考"},
    "思": {"pinyin": "sī", "meaning": "思考；思想"},
    "考": {"pinyin": "kǎo", "meaning": "考试；考虑"},
    "试": {"pinyin": "shì", "meaning": "试验；尝试"},
    
    # 更多工作词汇
    "作": {"pinyin": "zuò", "meaning": "工作；作业"},
    "业": {"pinyin": "yè", "meaning": "事业；作业"},
    "职": {"pinyin": "zhí", "meaning": "职业；职务"},
    "务": {"pinyin": "wù", "meaning": "事务；服务"},
    "任": {"pinyin": "rèn", "meaning": "任务；担任"},
    "责": {"pinyin": "zé", "meaning": "责任；职责"},
    "管": {"pinyin": "guǎn", "meaning": "管理；管子"},
    "理": {"pinyin": "lǐ", "meaning": "道理；管理"},
    "办": {"pinyin": "bàn", "meaning": "办事；办法"},
    "法": {"pinyin": "fǎ", "meaning": "方法；法律"},
    
    # 更多交通词汇
    "路": {"pinyin": "lù", "meaning": "道路；路径"},
    "道": {"pinyin": "dào", "meaning": "道路；道理"},
    "街": {"pinyin": "jiē", "meaning": "街道；大街"},
    "巷": {"pinyin": "xiàng", "meaning": "巷子；小巷"},
    "桥": {"pinyin": "qiáo", "meaning": "桥梁；大桥"},
    "隧": {"pinyin": "suì", "meaning": "隧道；地道"},
    "站": {"pinyin": "zhàn", "meaning": "车站；站立"},
    "停": {"pinyin": "tíng", "meaning": "停止；停车"},
    "行": {"pinyin": "xíng", "meaning": "行走；进行"},
    "走": {"pinyin": "zǒu", "meaning": "行走；离开"},
    
    # 更多建筑词汇
    "楼": {"pinyin": "lóu", "meaning": "楼房；高楼"},
    "层": {"pinyin": "céng", "meaning": "楼层；层次"},
    "室": {"pinyin": "shì", "meaning": "房间；室内"},
    "厅": {"pinyin": "tīng", "meaning": "客厅；大厅"},
    "堂": {"pinyin": "táng", "meaning": "堂屋；礼堂"},
    "院": {"pinyin": "yuàn", "meaning": "院子；医院"},
    "园": {"pinyin": "yuán", "meaning": "花园；公园"},
    "场": {"pinyin": "chǎng", "meaning": "场所；广场"},
    "馆": {"pinyin": "guǎn", "meaning": "图书馆；宾馆"},
    "店": {"pinyin": "diàn", "meaning": "商店；店铺"},
    
    # 更多时间词汇
    "今": {"pinyin": "jīn", "meaning": "今天；现在"},
    "昨": {"pinyin": "zuó", "meaning": "昨天；过去"},
    "明": {"pinyin": "míng", "meaning": "明天；明亮"},
    "后": {"pinyin": "hòu", "meaning": "后面；以后"},
    "先": {"pinyin": "xiān", "meaning": "先前；首先"},
    "始": {"pinyin": "shǐ", "meaning": "开始；起始"},
    "终": {"pinyin": "zhōng", "meaning": "终止；最终"},
    "末": {"pinyin": "mò", "meaning": "末尾；最后"},
    "初": {"pinyin": "chū", "meaning": "开始；最初"},
    "久": {"pinyin": "jiǔ", "meaning": "很久；长时间"},
    
    # 更多数量词汇
    "些": {"pinyin": "xiē", "meaning": "一些；若干"},
    "许": {"pinyin": "xǔ", "meaning": "许多；允许"},
    "众": {"pinyin": "zhòng", "meaning": "众多；大众"},
    "群": {"pinyin": "qún", "meaning": "群体；一群"},
    "堆": {"pinyin": "duī", "meaning": "一堆；堆积"},
    "批": {"pinyin": "pī", "meaning": "一批；批评"},
    "串": {"pinyin": "chuàn", "meaning": "一串；串联"},
    "束": {"pinyin": "shù", "meaning": "一束；束缚"},
    "组": {"pinyin": "zǔ", "meaning": "一组；组织"},
    "套": {"pinyin": "tào", "meaning": "一套；套装"},
    
    # 更多形状词汇
    "圆": {"pinyin": "yuán", "meaning": "圆形；圆的"},
    "方": {"pinyin": "fāng", "meaning": "方形；方向"},
    "尖": {"pinyin": "jiān", "meaning": "尖锐；尖端"},
    "平": {"pinyin": "píng", "meaning": "平坦；平等"},
    "直": {"pinyin": "zhí", "meaning": "直线；直接"},
    "弯": {"pinyin": "wān", "meaning": "弯曲；转弯"},
    "斜": {"pinyin": "xié", "meaning": "倾斜；斜坡"},
    "横": {"pinyin": "héng", "meaning": "横向；横线"},
    "竖": {"pinyin": "shù", "meaning": "竖直；竖立"},
    "曲": {"pinyin": "qū", "meaning": "弯曲；歌曲"},
    
    # 更多材质词汇
    "铁": {"pinyin": "tiě", "meaning": "铁；金属"},
    "钢": {"pinyin": "gāng", "meaning": "钢铁；钢材"},
    "铜": {"pinyin": "tóng", "meaning": "铜；铜器"},
    "银": {"pinyin": "yín", "meaning": "银子；银色"},
    "金": {"pinyin": "jīn", "meaning": "金子；金属"},
    "玉": {"pinyin": "yù", "meaning": "玉石；美玉"},
    "珠": {"pinyin": "zhū", "meaning": "珍珠；珠子"},
    "宝": {"pinyin": "bǎo", "meaning": "宝贝；珍宝"},
    "钻": {"pinyin": "zuàn", "meaning": "钻石；钻孔"},
    "晶": {"pinyin": "jīng", "meaning": "水晶；晶体"},
}

def batch_update_characters_3():
    """第三批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_3_CHARACTERS.items():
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
    print("开始第三批批量更新一级汉字数据...")
    success = batch_update_characters_3()
    if success:
        print("第三批批量更新完成！")
    else:
        print("第三批批量更新失败！")
