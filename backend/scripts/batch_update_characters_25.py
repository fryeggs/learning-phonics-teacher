#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第二十五批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第二十五批常用汉字数据
BATCH_25_CHARACTERS = {
    # 更多基础汉字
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
    
    # 更多感慨词汇
    "叹": {"pinyin": "tàn", "meaning": "感叹；叹气"},
    "息": {"pinyin": "xī", "meaning": "叹息；休息"},
    "休": {"pinyin": "xiū", "meaning": "休息；休假"},
    "假": {"pinyin": "jià", "meaning": "休假；假期"},
    "期": {"pinyin": "qī", "meaning": "假期；期待"},
    "待": {"pinyin": "dài", "meaning": "期待；等待"},
    "盼": {"pinyin": "pàn", "meaning": "盼望；期盼"},
    "望": {"pinyin": "wàng", "meaning": "盼望；希望"},
    "希": {"pinyin": "xī", "meaning": "希望；稀少"},
    "求": {"pinyin": "qiú", "meaning": "要求；请求"},
    
    # 更多要求词汇
    "请": {"pinyin": "qǐng", "meaning": "请求；请客"},
    "客": {"pinyin": "kè", "meaning": "请客；客人"},
    "宾": {"pinyin": "bīn", "meaning": "宾客；宾馆"},
    "馆": {"pinyin": "guǎn", "meaning": "宾馆；图书馆"},
    "店": {"pinyin": "diàn", "meaning": "商店；店铺"},
    "铺": {"pinyin": "pù", "meaning": "店铺；铺子"},
    "摊": {"pinyin": "tān", "meaning": "摊位；地摊"},
    "位": {"pinyin": "wèi", "meaning": "摊位；位置"},
    "柜": {"pinyin": "guì", "meaning": "柜台；柜子"},
    "台": {"pinyin": "tái", "meaning": "柜台；舞台"},
    
    # 更多场所词汇
    "货": {"pinyin": "huò", "meaning": "货物；商品"},
    "品": {"pinyin": "pǐn", "meaning": "商品；品质"},
    "物": {"pinyin": "wù", "meaning": "货物；事物"},
    "件": {"pinyin": "jiàn", "meaning": "物件；一件"},
    "样": {"pinyin": "yàng", "meaning": "样品；样子"},
    "式": {"pinyin": "shì", "meaning": "样式；方式"},
    "型": {"pinyin": "xíng", "meaning": "样型；类型"},
    "类": {"pinyin": "lèi", "meaning": "类型；种类"},
    "种": {"pinyin": "zhǒng", "meaning": "种类；种子"},
    "牌": {"pinyin": "pái", "meaning": "品牌；牌子"},
    
    # 更多品牌词汇
    "号": {"pinyin": "hào", "meaning": "牌号；号码"},
    "码": {"pinyin": "mǎ", "meaning": "号码；密码"},
    "价": {"pinyin": "jià", "meaning": "价格；价钱"},
    "钱": {"pinyin": "qián", "meaning": "价钱；金钱"},
    "币": {"pinyin": "bì", "meaning": "货币；钱币"},
    "元": {"pinyin": "yuán", "meaning": "元钱；公元"},
    "角": {"pinyin": "jiǎo", "meaning": "角钱；三角"},
    "分": {"pinyin": "fēn", "meaning": "分钱；分开"},
    "厘": {"pinyin": "lí", "meaning": "厘米；分厘"},
    "毫": {"pinyin": "háo", "meaning": "毫米；毫升"},
    
    # 更多计量词汇
    "升": {"pinyin": "shēng", "meaning": "毫升；上升"},
    "降": {"pinyin": "jiàng", "meaning": "上升；下降"},
    "涨": {"pinyin": "zhǎng", "meaning": "涨价；涨潮"},
    "跌": {"pinyin": "diē", "meaning": "跌价；跌倒"},
    "落": {"pinyin": "luò", "meaning": "跌落；落下"},
    "掉": {"pinyin": "diào", "meaning": "掉落；掉队"},
    "丢": {"pinyin": "diū", "meaning": "丢失；丢掉"},
    "失": {"pinyin": "shī", "meaning": "丢失；失去"},
    "去": {"pinyin": "qù", "meaning": "失去；去年"},
    "来": {"pinyin": "lái", "meaning": "来去；来到"},
    
    # 更多来去词汇
    "到": {"pinyin": "dào", "meaning": "来到；到达"},
    "达": {"pinyin": "dá", "meaning": "到达；表达"},
    "抵": {"pinyin": "dǐ", "meaning": "抵达；抵抗"},
    "临": {"pinyin": "lín", "meaning": "来临；临时"},
    "时": {"pinyin": "shí", "meaning": "临时；时间"},
    "刻": {"pinyin": "kè", "meaning": "时刻；刻苦"},
    "分": {"pinyin": "fēn", "meaning": "分钟；分开"},
    "秒": {"pinyin": "miǎo", "meaning": "秒钟；秒杀"},
    "瞬": {"pinyin": "shùn", "meaning": "瞬间；一瞬"},
    "间": {"pinyin": "jiān", "meaning": "瞬间；中间"},
    
    # 更多时间词汇
    "暂": {"pinyin": "zàn", "meaning": "暂时；暂停"},
    "停": {"pinyin": "tíng", "meaning": "暂停；停车"},
    "续": {"pinyin": "xù", "meaning": "继续；连续"},
    "继": {"pinyin": "jì", "meaning": "继续；继承"},
    "承": {"pinyin": "chéng", "meaning": "继承；承担"},
    "接": {"pinyin": "jiē", "meaning": "接续；接受"},
    "连": {"pinyin": "lián", "meaning": "连续；连接"},
    "断": {"pinyin": "duàn", "meaning": "连断；断开"},
    "裂": {"pinyin": "liè", "meaning": "断裂；裂开"},
    "破": {"pinyin": "pò", "meaning": "破裂；破坏"},
    
    # 更多破坏词汇
    "坏": {"pinyin": "huài", "meaning": "破坏；坏人"},
    "毁": {"pinyin": "huǐ", "meaning": "毁坏；毁灭"},
    "灭": {"pinyin": "miè", "meaning": "毁灭；消灭"},
    "消": {"pinyin": "xiāo", "meaning": "消灭；消失"},
    "失": {"pinyin": "shī", "meaning": "消失；失去"},
    "逝": {"pinyin": "shì", "meaning": "逝去；逝世"},
    "世": {"pinyin": "shì", "meaning": "逝世；世界"},
    "亡": {"pinyin": "wáng", "meaning": "死亡；亡国"},
    "死": {"pinyin": "sǐ", "meaning": "死亡；死人"},
    "生": {"pinyin": "shēng", "meaning": "生死；生活"},
    
    # 更多生活词汇
    "活": {"pinyin": "huó", "meaning": "生活；活动"},
    "存": {"pinyin": "cún", "meaning": "生存；存在"},
    "在": {"pinyin": "zài", "meaning": "存在；在家"},
    "有": {"pinyin": "yǒu", "meaning": "存有；有无"},
    "无": {"pinyin": "wú", "meaning": "有无；无人"},
    "人": {"pinyin": "rén", "meaning": "无人；人类"},
    "类": {"pinyin": "lèi", "meaning": "人类；种类"},
    "种": {"pinyin": "zhǒng", "meaning": "种类；种子"},
    "族": {"pinyin": "zú", "meaning": "种族；民族"},
    "民": {"pinyin": "mín", "meaning": "民族；人民"},
}

def batch_update_characters_25():
    """第二十五批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_25_CHARACTERS.items():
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
    print("开始第二十五批批量更新一级汉字数据...")
    success = batch_update_characters_25()
    if success:
        print("第二十五批批量更新完成！")
    else:
        print("第二十五批批量更新失败！")
