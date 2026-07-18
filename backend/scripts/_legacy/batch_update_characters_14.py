#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十四批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第十四批常用汉字数据
BATCH_14_CHARACTERS = {
    # 更多基础汉字
    "办": {"pinyin": "bàn", "meaning": "办事；办公"},
    "公": {"pinyin": "gōng", "meaning": "公共；办公"},
    "司": {"pinyin": "sī", "meaning": "公司；司机"},
    "厂": {"pinyin": "chǎng", "meaning": "工厂；厂房"},
    "场": {"pinyin": "chǎng", "meaning": "场地；广场"},
    "所": {"pinyin": "suǒ", "meaning": "场所；所有"},
    "处": {"pinyin": "chù", "meaning": "处所；处理"},
    "理": {"pinyin": "lǐ", "meaning": "处理；道理"},
    "管": {"pinyin": "guǎn", "meaning": "管理；水管"},
    "控": {"pinyin": "kòng", "meaning": "控制；遥控"},
    
    # 更多动词
    "制": {"pinyin": "zhì", "meaning": "制作；控制"},
    "造": {"pinyin": "zào", "meaning": "制造；建造"},
    "建": {"pinyin": "jiàn", "meaning": "建造；建设"},
    "设": {"pinyin": "shè", "meaning": "建设；设置"},
    "立": {"pinyin": "lì", "meaning": "建立；站立"},
    "创": {"pinyin": "chuàng", "meaning": "创造；创新"},
    "新": {"pinyin": "xīn", "meaning": "创新；新的"},
    "发": {"pinyin": "fā", "meaning": "发明；发现"},
    "明": {"pinyin": "míng", "meaning": "发明；明亮"},
    "现": {"pinyin": "xiàn", "meaning": "发现；现在"},
    
    # 更多形容词
    "古": {"pinyin": "gǔ", "meaning": "古代；古老"},
    "老": {"pinyin": "lǎo", "meaning": "古老；年老"},
    "旧": {"pinyin": "jiù", "meaning": "古旧；旧的"},
    "新": {"pinyin": "xīn", "meaning": "新的；崭新"},
    "鲜": {"pinyin": "xiān", "meaning": "新鲜；鲜艳"},
    "嫩": {"pinyin": "nèn", "meaning": "嫩绿；柔嫩"},
    "老": {"pinyin": "lǎo", "meaning": "老的；年老"},
    "幼": {"pinyin": "yòu", "meaning": "幼小；幼儿"},
    "少": {"pinyin": "shào", "meaning": "年少；少年"},
    "青": {"pinyin": "qīng", "meaning": "青年；青色"},
    
    # 更多年龄词汇
    "童": {"pinyin": "tóng", "meaning": "儿童；童年"},
    "幼": {"pinyin": "yòu", "meaning": "幼儿；幼小"},
    "少": {"pinyin": "shào", "meaning": "少年；年少"},
    "青": {"pinyin": "qīng", "meaning": "青年；青春"},
    "中": {"pinyin": "zhōng", "meaning": "中年；中间"},
    "壮": {"pinyin": "zhuàng", "meaning": "壮年；强壮"},
    "老": {"pinyin": "lǎo", "meaning": "老年；年老"},
    "长": {"pinyin": "zhǎng", "meaning": "长辈；成长"},
    "辈": {"pinyin": "bèi", "meaning": "长辈；一辈"},
    "代": {"pinyin": "dài", "meaning": "一代；代表"},
    
    # 更多数学词汇
    "数": {"pinyin": "shù", "meaning": "数学；数字"},
    "学": {"pinyin": "xué", "meaning": "数学；学习"},
    "算": {"pinyin": "suàn", "meaning": "计算；算术"},
    "术": {"pinyin": "shù", "meaning": "算术；技术"},
    "加": {"pinyin": "jiā", "meaning": "加法；增加"},
    "减": {"pinyin": "jiǎn", "meaning": "减法；减少"},
    "乘": {"pinyin": "chéng", "meaning": "乘法；乘坐"},
    "除": {"pinyin": "chú", "meaning": "除法；除了"},
    "等": {"pinyin": "děng", "meaning": "等于；等待"},
    "式": {"pinyin": "shì", "meaning": "公式；方式"},
    
    # 更多几何词汇
    "形": {"pinyin": "xíng", "meaning": "形状；图形"},
    "状": {"pinyin": "zhuàng", "meaning": "形状；状态"},
    "圆": {"pinyin": "yuán", "meaning": "圆形；圆圈"},
    "方": {"pinyin": "fāng", "meaning": "方形；方向"},
    "角": {"pinyin": "jiǎo", "meaning": "角度；三角"},
    "边": {"pinyin": "biān", "meaning": "边长；旁边"},
    "线": {"pinyin": "xiàn", "meaning": "直线；线条"},
    "点": {"pinyin": "diǎn", "meaning": "点；一点"},
    "面": {"pinyin": "miàn", "meaning": "平面；表面"},
    "体": {"pinyin": "tǐ", "meaning": "立体；身体"},
    
    # 更多科学词汇
    "科": {"pinyin": "kē", "meaning": "科学；学科"},
    "学": {"pinyin": "xué", "meaning": "科学；学习"},
    "实": {"pinyin": "shí", "meaning": "实验；真实"},
    "验": {"pinyin": "yàn", "meaning": "实验；检验"},
    "试": {"pinyin": "shì", "meaning": "试验；考试"},
    "测": {"pinyin": "cè", "meaning": "测试；测量"},
    "量": {"pinyin": "liáng", "meaning": "测量；数量"},
    "观": {"pinyin": "guān", "meaning": "观察；观看"},
    "察": {"pinyin": "chá", "meaning": "观察；检查"},
    "研": {"pinyin": "yán", "meaning": "研究；研磨"},
    
    # 更多历史词汇
    "史": {"pinyin": "shǐ", "meaning": "历史；史书"},
    "历": {"pinyin": "lì", "meaning": "历史；经历"},
    "古": {"pinyin": "gǔ", "meaning": "古代；古老"},
    "代": {"pinyin": "dài", "meaning": "古代；时代"},
    "朝": {"pinyin": "cháo", "meaning": "朝代；早朝"},
    "代": {"pinyin": "dài", "meaning": "朝代；代表"},
    "王": {"pinyin": "wáng", "meaning": "国王；王子"},
    "帝": {"pinyin": "dì", "meaning": "皇帝；帝王"},
    "皇": {"pinyin": "huáng", "meaning": "皇帝；皇后"},
    "后": {"pinyin": "hòu", "meaning": "皇后；以后"},
    
    # 更多地理词汇
    "地": {"pinyin": "dì", "meaning": "地理；土地"},
    "理": {"pinyin": "lǐ", "meaning": "地理；道理"},
    "洲": {"pinyin": "zhōu", "meaning": "大洲；九州"},
    "陆": {"pinyin": "lù", "meaning": "大陆；陆地"},
    "海": {"pinyin": "hǎi", "meaning": "大海；海洋"},
    "洋": {"pinyin": "yáng", "meaning": "海洋；洋人"},
    "岛": {"pinyin": "dǎo", "meaning": "岛屿；小岛"},
    "屿": {"pinyin": "yǔ", "meaning": "岛屿；小屿"},
    "湾": {"pinyin": "wān", "meaning": "海湾；港湾"},
    "港": {"pinyin": "gǎng", "meaning": "港口；香港"},
    
    # 更多气候词汇
    "气": {"pinyin": "qì", "meaning": "天气；空气"},
    "候": {"pinyin": "hòu", "meaning": "气候；时候"},
    "温": {"pinyin": "wēn", "meaning": "温度；温暖"},
    "度": {"pinyin": "dù", "meaning": "温度；度数"},
    "湿": {"pinyin": "shī", "meaning": "湿度；潮湿"},
    "干": {"pinyin": "gān", "meaning": "干燥；干净"},
    "燥": {"pinyin": "zào", "meaning": "干燥；急躁"},
    "润": {"pinyin": "rùn", "meaning": "湿润；润泽"},
    "爽": {"pinyin": "shuǎng", "meaning": "凉爽；爽快"},
    "闷": {"pinyin": "mēn", "meaning": "闷热；沉闷"},
    
    # 更多植物词汇
    "植": {"pinyin": "zhí", "meaning": "植物；种植"},
    "物": {"pinyin": "wù", "meaning": "植物；事物"},
    "种": {"pinyin": "zhòng", "meaning": "种植；种子"},
    "植": {"pinyin": "zhí", "meaning": "种植；植树"},
    "栽": {"pinyin": "zāi", "meaning": "栽种；栽培"},
    "培": {"pinyin": "péi", "meaning": "栽培；培养"},
    "养": {"pinyin": "yǎng", "meaning": "培养；养育"},
    "育": {"pinyin": "yù", "meaning": "养育；教育"},
    "长": {"pinyin": "zhǎng", "meaning": "生长；成长"},
    "收": {"pinyin": "shōu", "meaning": "收获；收集"},
    
    # 更多动物词汇
    "动": {"pinyin": "dòng", "meaning": "动物；运动"},
    "物": {"pinyin": "wù", "meaning": "动物；事物"},
    "野": {"pinyin": "yě", "meaning": "野生；野外"},
    "生": {"pinyin": "shēng", "meaning": "野生；生活"},
    "家": {"pinyin": "jiā", "meaning": "家养；家庭"},
    "养": {"pinyin": "yǎng", "meaning": "家养；养育"},
    "宠": {"pinyin": "chǒng", "meaning": "宠物；宠爱"},
    "爱": {"pinyin": "ài", "meaning": "宠爱；喜爱"},
    "护": {"pinyin": "hù", "meaning": "保护；护理"},
    "保": {"pinyin": "bǎo", "meaning": "保护；保持"},
    
    # 更多环境词汇
    "环": {"pinyin": "huán", "meaning": "环境；环绕"},
    "境": {"pinyin": "jìng", "meaning": "环境；境界"},
    "污": {"pinyin": "wū", "meaning": "污染；污垢"},
    "染": {"pinyin": "rǎn", "meaning": "污染；染色"},
    "净": {"pinyin": "jìng", "meaning": "洁净；干净"},
    "洁": {"pinyin": "jié", "meaning": "洁净；清洁"},
    "清": {"pinyin": "qīng", "meaning": "清洁；清澈"},
    "浊": {"pinyin": "zhuó", "meaning": "浑浊；污浊"},
    "浑": {"pinyin": "hún", "meaning": "浑浊；浑身"},
    "澈": {"pinyin": "chè", "meaning": "清澈；澄澈"},
    
    # 更多能源词汇
    "能": {"pinyin": "néng", "meaning": "能源；能够"},
    "源": {"pinyin": "yuán", "meaning": "能源；源头"},
    "电": {"pinyin": "diàn", "meaning": "电力；电器"},
    "力": {"pinyin": "lì", "meaning": "电力；力量"},
    "油": {"pinyin": "yóu", "meaning": "石油；汽油"},
    "石": {"pinyin": "shí", "meaning": "石油；石头"},
    "煤": {"pinyin": "méi", "meaning": "煤炭；煤气"},
    "炭": {"pinyin": "tàn", "meaning": "煤炭；木炭"},
    "气": {"pinyin": "qì", "meaning": "天然气；空气"},
    "然": {"pinyin": "rán", "meaning": "天然；自然"},
    
    # 更多交通词汇
    "交": {"pinyin": "jiāo", "meaning": "交通；交流"},
    "通": {"pinyin": "tōng", "meaning": "交通；通过"},
    "路": {"pinyin": "lù", "meaning": "道路；路线"},
    "线": {"pinyin": "xiàn", "meaning": "路线；线条"},
    "桥": {"pinyin": "qiáo", "meaning": "桥梁；大桥"},
    "梁": {"pinyin": "liáng", "meaning": "桥梁；房梁"},
    "隧": {"pinyin": "suì", "meaning": "隧道；地道"},
    "道": {"pinyin": "dào", "meaning": "隧道；道路"},
    "站": {"pinyin": "zhàn", "meaning": "车站；站立"},
    "台": {"pinyin": "tái", "meaning": "站台；舞台"},
}

def batch_update_characters_14():
    """第十四批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_14_CHARACTERS.items():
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
    print("开始第十四批批量更新一级汉字数据...")
    success = batch_update_characters_14()
    if success:
        print("第十四批批量更新完成！")
    else:
        print("第十四批批量更新失败！")
