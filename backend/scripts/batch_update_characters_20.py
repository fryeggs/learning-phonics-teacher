#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第二十批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第二十批常用汉字数据
BATCH_20_CHARACTERS = {
    # 更多基础汉字
    "开": {"pinyin": "kāi", "meaning": "开始；打开"},
    "始": {"pinyin": "shǐ", "meaning": "开始；起始"},
    "起": {"pinyin": "qǐ", "meaning": "起始；起来"},
    "终": {"pinyin": "zhōng", "meaning": "终止；终于"},
    "止": {"pinyin": "zhǐ", "meaning": "终止；停止"},
    "停": {"pinyin": "tíng", "meaning": "停止；停车"},
    "结": {"pinyin": "jié", "meaning": "结束；结果"},
    "束": {"pinyin": "shù", "meaning": "结束；束缚"},
    "完": {"pinyin": "wán", "meaning": "完成；完整"},
    "成": {"pinyin": "chéng", "meaning": "完成；成功"},
    
    # 更多动词
    "功": {"pinyin": "gōng", "meaning": "成功；功劳"},
    "败": {"pinyin": "bài", "meaning": "失败；败北"},
    "胜": {"pinyin": "shèng", "meaning": "胜利；胜过"},
    "利": {"pinyin": "lì", "meaning": "胜利；利益"},
    "输": {"pinyin": "shū", "meaning": "输赢；输送"},
    "赢": {"pinyin": "yíng", "meaning": "输赢；赢得"},
    "得": {"pinyin": "dé", "meaning": "赢得；得到"},
    "失": {"pinyin": "shī", "meaning": "得失；失去"},
    "获": {"pinyin": "huò", "meaning": "获得；收获"},
    "收": {"pinyin": "shōu", "meaning": "收获；收集"},
    
    # 更多收集词汇
    "集": {"pinyin": "jí", "meaning": "收集；集合"},
    "聚": {"pinyin": "jù", "meaning": "聚集；聚会"},
    "合": {"pinyin": "hé", "meaning": "集合；合作"},
    "分": {"pinyin": "fēn", "meaning": "分开；分钟"},
    "离": {"pinyin": "lí", "meaning": "分离；离开"},
    "散": {"pinyin": "sàn", "meaning": "分散；散步"},
    "布": {"pinyin": "bù", "meaning": "分布；布料"},
    "料": {"pinyin": "liào", "meaning": "布料；材料"},
    "材": {"pinyin": "cái", "meaning": "材料；木材"},
    "质": {"pinyin": "zhì", "meaning": "材质；物质"},
    
    # 更多物质词汇
    "物": {"pinyin": "wù", "meaning": "物质；事物"},
    "品": {"pinyin": "pǐn", "meaning": "物品；品质"},
    "件": {"pinyin": "jiàn", "meaning": "物件；一件"},
    "样": {"pinyin": "yàng", "meaning": "样品；样子"},
    "式": {"pinyin": "shì", "meaning": "样式；方式"},
    "型": {"pinyin": "xíng", "meaning": "样型；类型"},
    "类": {"pinyin": "lèi", "meaning": "类型；种类"},
    "种": {"pinyin": "zhǒng", "meaning": "种类；种子"},
    "族": {"pinyin": "zú", "meaning": "种族；民族"},
    "民": {"pinyin": "mín", "meaning": "民族；人民"},
    
    # 更多人民词汇
    "人": {"pinyin": "rén", "meaning": "人民；人类"},
    "群": {"pinyin": "qún", "meaning": "人群；群体"},
    "众": {"pinyin": "zhòng", "meaning": "群众；众人"},
    "个": {"pinyin": "gè", "meaning": "个人；一个"},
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
    
    # 更多位置词汇
    "边": {"pinyin": "biān", "meaning": "边缘；旁边"},
    "缘": {"pinyin": "yuán", "meaning": "边缘；缘分"},
    "沿": {"pinyin": "yán", "meaning": "沿边；沿着"},
    "旁": {"pinyin": "páng", "meaning": "旁边；旁观"},
    "观": {"pinyin": "guān", "meaning": "旁观；观看"},
    "侧": {"pinyin": "cè", "meaning": "侧面；侧身"},
    "周": {"pinyin": "zhōu", "meaning": "周围；一周"},
    "围": {"pinyin": "wéi", "meaning": "周围；围绕"},
    "绕": {"pinyin": "rào", "meaning": "围绕；绕行"},
    "环": {"pinyin": "huán", "meaning": "环绕；环境"},
    
    # 更多环境词汇
    "境": {"pinyin": "jìng", "meaning": "环境；境界"},
    "界": {"pinyin": "jiè", "meaning": "境界；世界"},
    "域": {"pinyin": "yù", "meaning": "区域；领域"},
    "区": {"pinyin": "qū", "meaning": "区域；地区"},
    "地": {"pinyin": "dì", "meaning": "地区；土地"},
    "土": {"pinyin": "tǔ", "meaning": "土地；泥土"},
    "壤": {"pinyin": "rǎng", "meaning": "土壤；沃壤"},
    "沃": {"pinyin": "wò", "meaning": "沃土；肥沃"},
    "肥": {"pinyin": "féi", "meaning": "肥沃；肥料"},
    "瘦": {"pinyin": "shòu", "meaning": "肥瘦；瘦弱"},
    
    # 更多形容词
    "弱": {"pinyin": "ruò", "meaning": "瘦弱；虚弱"},
    "强": {"pinyin": "qiáng", "meaning": "强弱；强大"},
    "壮": {"pinyin": "zhuàng", "meaning": "强壮；壮观"},
    "观": {"pinyin": "guān", "meaning": "壮观；观察"},
    "察": {"pinyin": "chá", "meaning": "观察；察看"},
    "视": {"pinyin": "shì", "meaning": "察视；视觉"},
    "觉": {"pinyin": "jué", "meaning": "视觉；感觉"},
    "感": {"pinyin": "gǎn", "meaning": "感觉；感情"},
    "情": {"pinyin": "qíng", "meaning": "感情；情况"},
    "况": {"pinyin": "kuàng", "meaning": "情况；况且"},
    
    # 更多情况词汇
    "且": {"pinyin": "qiě", "meaning": "况且；而且"},
    "而": {"pinyin": "ér", "meaning": "而且；然而"},
    "然": {"pinyin": "rán", "meaning": "然而；自然"},
    "但": {"pinyin": "dàn", "meaning": "但是；不但"},
    "却": {"pinyin": "què", "meaning": "却是；反却"},
    "反": {"pinyin": "fǎn", "meaning": "反而；相反"},
    "倒": {"pinyin": "dào", "meaning": "倒是；倒下"},
    "反": {"pinyin": "fǎn", "meaning": "反倒；反对"},
    "正": {"pinyin": "zhèng", "meaning": "正反；正确"},
    "确": {"pinyin": "què", "meaning": "正确；确实"},
    
    # 更多确定词汇
    "实": {"pinyin": "shí", "meaning": "确实；真实"},
    "真": {"pinyin": "zhēn", "meaning": "真实；真的"},
    "假": {"pinyin": "jiǎ", "meaning": "真假；假的"},
    "虚": {"pinyin": "xū", "meaning": "虚假；空虚"},
    "空": {"pinyin": "kōng", "meaning": "空虚；天空"},
    "满": {"pinyin": "mǎn", "meaning": "空满；满足"},
    "足": {"pinyin": "zú", "meaning": "满足；足够"},
    "够": {"pinyin": "gòu", "meaning": "足够；够用"},
    "缺": {"pinyin": "quē", "meaning": "缺少；缺乏"},
    "乏": {"pinyin": "fá", "meaning": "缺乏；疲乏"},
    
    # 更多状态词汇
    "疲": {"pinyin": "pí", "meaning": "疲乏；疲劳"},
    "劳": {"pinyin": "láo", "meaning": "疲劳；劳动"},
    "累": {"pinyin": "lèi", "meaning": "疲累；劳累"},
    "倦": {"pinyin": "juàn", "meaning": "疲倦；厌倦"},
    "厌": {"pinyin": "yàn", "meaning": "厌倦；讨厌"},
    "烦": {"pinyin": "fán", "meaning": "厌烦；烦恼"},
    "恼": {"pinyin": "nǎo", "meaning": "烦恼；恼怒"},
    "怒": {"pinyin": "nù", "meaning": "恼怒；愤怒"},
    "愤": {"pinyin": "fèn", "meaning": "愤怒；愤慨"},
    "慨": {"pinyin": "kǎi", "meaning": "愤慨；感慨"},
}

def batch_update_characters_20():
    """第二十批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_20_CHARACTERS.items():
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
    print("开始第二十批批量更新一级汉字数据...")
    success = batch_update_characters_20()
    if success:
        print("第二十批批量更新完成！")
    else:
        print("第二十批批量更新失败！")
