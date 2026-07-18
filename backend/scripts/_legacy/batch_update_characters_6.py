#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第六批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第六批常用汉字数据
BATCH_6_CHARACTERS = {
    # 更多基础汉字
    "出": {"pinyin": "chū", "meaning": "出来；出去"},
    "入": {"pinyin": "rù", "meaning": "进入；加入"},
    "回": {"pinyin": "huí", "meaning": "回来；回去"},
    "进": {"pinyin": "jìn", "meaning": "进入；前进"},
    "退": {"pinyin": "tuì", "meaning": "退出；后退"},
    "升": {"pinyin": "shēng", "meaning": "上升；升高"},
    "降": {"pinyin": "jiàng", "meaning": "下降；降低"},
    "起": {"pinyin": "qǐ", "meaning": "起来；开始"},
    "落": {"pinyin": "luò", "meaning": "落下；掉落"},
    "停": {"pinyin": "tíng", "meaning": "停止；停车"},
    
    # 更多动词
    "成": {"pinyin": "chéng", "meaning": "成功；变成"},
    "变": {"pinyin": "biàn", "meaning": "变化；改变"},
    "化": {"pinyin": "huà", "meaning": "变化；化学"},
    "改": {"pinyin": "gǎi", "meaning": "改变；修改"},
    "换": {"pinyin": "huàn", "meaning": "交换；更换"},
    "转": {"pinyin": "zhuǎn", "meaning": "转动；转弯"},
    "移": {"pinyin": "yí", "meaning": "移动；搬移"},
    "动": {"pinyin": "dòng", "meaning": "运动；移动"},
    "静": {"pinyin": "jìng", "meaning": "安静；平静"},
    "止": {"pinyin": "zhǐ", "meaning": "停止；阻止"},
    
    # 更多形容词
    "忙": {"pinyin": "máng", "meaning": "忙碌；繁忙"},
    "闲": {"pinyin": "xián", "meaning": "空闲；悠闲"},
    "累": {"pinyin": "lèi", "meaning": "疲累；劳累"},
    "乏": {"pinyin": "fá", "meaning": "疲乏；缺乏"},
    "倦": {"pinyin": "juàn", "meaning": "疲倦；厌倦"},
    "精": {"pinyin": "jīng", "meaning": "精神；精力"},
    "神": {"pinyin": "shén", "meaning": "神；精神"},
    "力": {"pinyin": "lì", "meaning": "力量；力气"},
    "气": {"pinyin": "qì", "meaning": "力气；生气"},
    "劲": {"pinyin": "jìn", "meaning": "力劲；干劲"},
    
    # 更多情感词汇
    "高": {"pinyin": "gāo", "meaning": "高兴；高的"},
    "兴": {"pinyin": "xìng", "meaning": "高兴；兴趣"},
    "乐": {"pinyin": "lè", "meaning": "快乐；音乐"},
    "欢": {"pinyin": "huān", "meaning": "欢乐；欢迎"},
    "喜": {"pinyin": "xǐ", "meaning": "喜欢；高兴"},
    "悦": {"pinyin": "yuè", "meaning": "愉悦；高兴"},
    "愉": {"pinyin": "yú", "meaning": "愉快；快乐"},
    "快": {"pinyin": "kuài", "meaning": "快乐；迅速"},
    "慢": {"pinyin": "màn", "meaning": "慢的；缓慢"},
    "急": {"pinyin": "jí", "meaning": "着急；紧急"},
    
    # 更多学科词汇
    "科": {"pinyin": "kē", "meaning": "科学；学科"},
    "技": {"pinyin": "jì", "meaning": "技术；技能"},
    "术": {"pinyin": "shù", "meaning": "技术；艺术"},
    "艺": {"pinyin": "yì", "meaning": "艺术；技艺"},
    "能": {"pinyin": "néng", "meaning": "能力；能够"},
    "力": {"pinyin": "lì", "meaning": "能力；力量"},
    "才": {"pinyin": "cái", "meaning": "才能；刚才"},
    "华": {"pinyin": "huá", "meaning": "才华；中华"},
    "智": {"pinyin": "zhì", "meaning": "智慧；智力"},
    "慧": {"pinyin": "huì", "meaning": "智慧；聪慧"},
    
    # 更多工具词汇
    "具": {"pinyin": "jù", "meaning": "工具；具有"},
    "器": {"pinyin": "qì", "meaning": "器具；机器"},
    "械": {"pinyin": "xiè", "meaning": "机械；器械"},
    "机": {"pinyin": "jī", "meaning": "机器；飞机"},
    "设": {"pinyin": "shè", "meaning": "设备；设置"},
    "备": {"pinyin": "bèi", "meaning": "设备；准备"},
    "施": {"pinyin": "shī", "meaning": "设施；施工"},
    "装": {"pinyin": "zhuāng", "meaning": "装置；服装"},
    "置": {"pinyin": "zhì", "meaning": "装置；位置"},
    "配": {"pinyin": "pèi", "meaning": "配置；搭配"},
    
    # 更多材料词汇
    "料": {"pinyin": "liào", "meaning": "材料；调料"},
    "材": {"pinyin": "cái", "meaning": "材料；木材"},
    "质": {"pinyin": "zhì", "meaning": "质量；物质"},
    "物": {"pinyin": "wù", "meaning": "物品；事物"},
    "品": {"pinyin": "pǐn", "meaning": "物品；品质"},
    "件": {"pinyin": "jiàn", "meaning": "物件；一件"},
    "样": {"pinyin": "yàng", "meaning": "样子；样品"},
    "式": {"pinyin": "shì", "meaning": "样式；方式"},
    "型": {"pinyin": "xíng", "meaning": "类型；模型"},
    "类": {"pinyin": "lèi", "meaning": "类型；种类"},
    
    # 更多建筑词汇
    "建": {"pinyin": "jiàn", "meaning": "建设；建造"},
    "造": {"pinyin": "zào", "meaning": "建造；制造"},
    "筑": {"pinyin": "zhù", "meaning": "建筑；筑造"},
    "构": {"pinyin": "gòu", "meaning": "构造；结构"},
    "架": {"pinyin": "jià", "meaning": "架子；架构"},
    "搭": {"pinyin": "dā", "meaning": "搭建；搭配"},
    "盖": {"pinyin": "gài", "meaning": "盖房；盖子"},
    "修": {"pinyin": "xiū", "meaning": "修建；修理"},
    "补": {"pinyin": "bǔ", "meaning": "修补；补充"},
    "填": {"pinyin": "tián", "meaning": "填补；填写"},
    
    # 更多自然词汇
    "自": {"pinyin": "zì", "meaning": "自己；自然"},
    "然": {"pinyin": "rán", "meaning": "自然；然后"},
    "界": {"pinyin": "jiè", "meaning": "世界；界限"},
    "境": {"pinyin": "jìng", "meaning": "环境；境界"},
    "环": {"pinyin": "huán", "meaning": "环境；环绕"},
    "围": {"pinyin": "wéi", "meaning": "围绕；周围"},
    "周": {"pinyin": "zhōu", "meaning": "周围；一周"},
    "圈": {"pinyin": "quān", "meaning": "圆圈；圈子"},
    "范": {"pinyin": "fàn", "meaning": "范围；模范"},
    "围": {"pinyin": "wéi", "meaning": "范围；围绕"},
    
    # 更多社会词汇
    "社": {"pinyin": "shè", "meaning": "社会；社团"},
    "会": {"pinyin": "huì", "meaning": "社会；会议"},
    "团": {"pinyin": "tuán", "meaning": "团体；团结"},
    "体": {"pinyin": "tǐ", "meaning": "团体；身体"},
    "组": {"pinyin": "zǔ", "meaning": "组织；小组"},
    "织": {"pinyin": "zhī", "meaning": "组织；编织"},
    "集": {"pinyin": "jí", "meaning": "集合；收集"},
    "合": {"pinyin": "hé", "meaning": "合作；结合"},
    "作": {"pinyin": "zuò", "meaning": "合作；工作"},
    "协": {"pinyin": "xié", "meaning": "协作；协调"},
    
    # 更多文化词汇
    "文": {"pinyin": "wén", "meaning": "文化；文字"},
    "化": {"pinyin": "huà", "meaning": "文化；变化"},
    "传": {"pinyin": "chuán", "meaning": "传统；传播"},
    "统": {"pinyin": "tǒng", "meaning": "传统；统一"},
    "习": {"pinyin": "xí", "meaning": "习俗；学习"},
    "俗": {"pinyin": "sú", "meaning": "习俗；风俗"},
    "风": {"pinyin": "fēng", "meaning": "风俗；风"},
    "情": {"pinyin": "qíng", "meaning": "风情；感情"},
    "礼": {"pinyin": "lǐ", "meaning": "礼貌；礼物"},
    "仪": {"pinyin": "yí", "meaning": "仪式；仪器"},
    
    # 更多经济词汇
    "经": {"pinyin": "jīng", "meaning": "经济；经过"},
    "济": {"pinyin": "jì", "meaning": "经济；救济"},
    "商": {"pinyin": "shāng", "meaning": "商业；商人"},
    "业": {"pinyin": "yè", "meaning": "商业；事业"},
    "贸": {"pinyin": "mào", "meaning": "贸易；贸然"},
    "易": {"pinyin": "yì", "meaning": "贸易；容易"},
    "财": {"pinyin": "cái", "meaning": "财富；财产"},
    "富": {"pinyin": "fù", "meaning": "财富；富有"},
    "产": {"pinyin": "chǎn", "meaning": "财产；生产"},
    "值": {"pinyin": "zhí", "meaning": "价值；值得"},
    
    # 更多交通词汇
    "交": {"pinyin": "jiāo", "meaning": "交通；交流"},
    "通": {"pinyin": "tōng", "meaning": "交通；通过"},
    "运": {"pinyin": "yùn", "meaning": "运输；运动"},
    "输": {"pinyin": "shū", "meaning": "运输；输出"},
    "载": {"pinyin": "zài", "meaning": "载运；记载"},
    "运": {"pinyin": "yùn", "meaning": "载运；运气"},
    "送": {"pinyin": "sòng", "meaning": "运送；赠送"},
    "达": {"pinyin": "dá", "meaning": "到达；达到"},
    "到": {"pinyin": "dào", "meaning": "到达；到了"},
    "至": {"pinyin": "zhì", "meaning": "到达；至于"},
    
    # 更多医疗词汇
    "医": {"pinyin": "yī", "meaning": "医生；医疗"},
    "疗": {"pinyin": "liáo", "meaning": "医疗；治疗"},
    "治": {"pinyin": "zhì", "meaning": "治疗；治理"},
    "病": {"pinyin": "bìng", "meaning": "疾病；生病"},
    "疾": {"pinyin": "jí", "meaning": "疾病；急速"},
    "症": {"pinyin": "zhèng", "meaning": "症状；病症"},
    "状": {"pinyin": "zhuàng", "meaning": "症状；状态"},
    "康": {"pinyin": "kāng", "meaning": "健康；康复"},
    "健": {"pinyin": "jiàn", "meaning": "健康；健壮"},
    "复": {"pinyin": "fù", "meaning": "康复；恢复"},
    
    # 更多教育词汇
    "育": {"pinyin": "yù", "meaning": "教育；培育"},
    "培": {"pinyin": "péi", "meaning": "培育；培养"},
    "养": {"pinyin": "yǎng", "meaning": "培养；养育"},
    "导": {"pinyin": "dǎo", "meaning": "指导；导师"},
    "指": {"pinyin": "zhǐ", "meaning": "指导；手指"},
    "引": {"pinyin": "yǐn", "meaning": "引导；引起"},
    "领": {"pinyin": "lǐng", "meaning": "引领；领导"},
    "带": {"pinyin": "dài", "meaning": "带领；携带"},
    "示": {"pinyin": "shì", "meaning": "示范；显示"},
    "范": {"pinyin": "fàn", "meaning": "示范；范围"},
}

def batch_update_characters_6():
    """第六批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_6_CHARACTERS.items():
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
    print("开始第六批批量更新一级汉字数据...")
    success = batch_update_characters_6()
    if success:
        print("第六批批量更新完成！")
    else:
        print("第六批批量更新失败！")
