#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第四十二批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第四十二批常用汉字数据（继续缺失列表的常用汉字）
BATCH_42_CHARACTERS = {
    # 继续缺失列表的常用汉字
    "封": {"pinyin": "fēng", "meaning": "封闭；封印"},
    "持": {"pinyin": "chí", "meaning": "持有；坚持"},
    "项": {"pinyin": "xiàng", "meaning": "项目；脖项"},
    "垮": {"pinyin": "kuǎ", "meaning": "垮台；倒塌"},
    "赴": {"pinyin": "fù", "meaning": "赴约；前往"},
    "赵": {"pinyin": "zhào", "meaning": "赵国；姓氏"},
    "哉": {"pinyin": "zāi", "meaning": "哉乎；语气"},
    "垢": {"pinyin": "gòu", "meaning": "污垢；垢腻"},
    "垛": {"pinyin": "duǒ", "meaning": "垛子；堆垛"},
    "垫": {"pinyin": "diàn", "meaning": "垫子；垫付"},
    
    # 更多基础汉字
    "某": {"pinyin": "mǒu", "meaning": "某人；某些"},
    "甚": {"pinyin": "shèn", "meaning": "甚至；很甚"},
    "荆": {"pinyin": "jīng", "meaning": "荆棘；荆州"},
    "茸": {"pinyin": "róng", "meaning": "茸毛；鹿茸"},
    "茬": {"pinyin": "chá", "meaning": "茬子；话茬"},
    "荐": {"pinyin": "jiàn", "meaning": "推荐；荐举"},
    "茧": {"pinyin": "jiǎn", "meaning": "茧子；蚕茧"},
    "茵": {"pinyin": "yīn", "meaning": "茵席；绿茵"},
    "荒": {"pinyin": "huāng", "meaning": "荒凉；荒废"},
    "茫": {"pinyin": "máng", "meaning": "茫然；茫茫"},
    
    # 更多植物类汉字
    "荡": {"pinyin": "dàng", "meaning": "荡漾；荡涤"},
    "荣": {"pinyin": "róng", "meaning": "荣誉；光荣"},
    "荤": {"pinyin": "hūn", "meaning": "荤菜；荤腥"},
    "荧": {"pinyin": "yíng", "meaning": "荧光；荧屏"},
    "故": {"pinyin": "gù", "meaning": "故事；故意"},
    "胡": {"pinyin": "hú", "meaning": "胡说；胡须"},
    "荫": {"pinyin": "yìn", "meaning": "荫凉；树荫"},
    "荔": {"pinyin": "lì", "meaning": "荔枝；荔波"},
    "栈": {"pinyin": "zhàn", "meaning": "栈道；客栈"},
    "柑": {"pinyin": "gān", "meaning": "柑橘；柑子"},
    
    # 更多果实类汉字
    "枯": {"pinyin": "kū", "meaning": "枯萎；枯燥"},
    "柄": {"pinyin": "bǐng", "meaning": "柄权；把柄"},
    "栋": {"pinyin": "dòng", "meaning": "栋梁；一栋"},
    "栅": {"pinyin": "zhà", "meaning": "栅栏；栅门"},
    "栏": {"pinyin": "lán", "meaning": "栏杆；专栏"},
    "勃": {"pinyin": "bó", "meaning": "勃发；勃然"},
    "柬": {"pinyin": "jiǎn", "meaning": "柬帖；柬埔寨"},
    "威": {"pinyin": "wēi", "meaning": "威力；威严"},
    "歪": {"pinyin": "wāi", "meaning": "歪斜；歪曲"},
    "泵": {"pinyin": "bèng", "meaning": "水泵；泵站"},
    
    # 更多工具类汉字
    "耐": {"pinyin": "nài", "meaning": "耐心；耐用"},
    "牵": {"pinyin": "qiān", "meaning": "牵手；牵制"},
    "鸥": {"pinyin": "ōu", "meaning": "海鸥；鸥鸟"},
    "残": {"pinyin": "cán", "meaning": "残疾；残留"},
    "殃": {"pinyin": "yāng", "meaning": "殃及；祸殃"},
    "轴": {"pinyin": "zhóu", "meaning": "轴心；车轴"},
    "战": {"pinyin": "zhàn", "meaning": "战争；战斗"},
    "虐": {"pinyin": "nüè", "meaning": "虐待；残虐"},
    "览": {"pinyin": "lǎn", "meaning": "浏览；博览"},
    "昧": {"pinyin": "mèi", "meaning": "昧心；愚昧"},
    
    # 更多战争类汉字
    "盹": {"pinyin": "dǔn", "meaning": "打盹；瞌睡"},
    "哇": {"pinyin": "wa", "meaning": "哇塞；感叹"},
    "哄": {"pinyin": "hōng", "meaning": "哄骗；哄笑"},
    "哑": {"pinyin": "yǎ", "meaning": "哑巴；哑然"},
    "冒": {"pinyin": "mào", "meaning": "冒险；冒充"},
    "映": {"pinyin": "yìng", "meaning": "映照；反映"},
    "咧": {"pinyin": "liē", "meaning": "咧嘴；咧开"},
    "昭": {"pinyin": "zhāo", "meaning": "昭示；昭然"},
    "趴": {"pinyin": "pā", "meaning": "趴下；趴着"},
    "虾": {"pinyin": "xiā", "meaning": "虾米；龙虾"},
    
    # 更多动物类汉字
    "虽": {"pinyin": "suī", "meaning": "虽然；虽说"},
    "咽": {"pinyin": "yàn", "meaning": "咽喉；吞咽"},
    "骂": {"pinyin": "mà", "meaning": "骂人；咒骂"},
    "勋": {"pinyin": "xūn", "meaning": "勋章；功勋"},
    "哗": {"pinyin": "huá", "meaning": "哗然；哗啦"},
    "咱": {"pinyin": "zán", "meaning": "咱们；咱家"},
    "哈": {"pinyin": "hā", "meaning": "哈哈；哈气"},
    "哆": {"pinyin": "duō", "meaning": "哆嗦；发抖"},
    "咬": {"pinyin": "yǎo", "meaning": "咬牙；咬住"},
    "咳": {"pinyin": "ké", "meaning": "咳嗽；咳痰"},
    
    # 更多声音类汉字
    "咪": {"pinyin": "mī", "meaning": "咪咪；小猫"},
    "咨": {"pinyin": "zī", "meaning": "咨询；咨文"},
    "咯": {"pinyin": "gē", "meaning": "咯血；咯咯"},
    "咫": {"pinyin": "zhǐ", "meaning": "咫尺；很近"},
    "咬": {"pinyin": "jiāo", "meaning": "咬合；咬字"},
    "咭": {"pinyin": "jī", "meaning": "咭片；卡片"},
    "咮": {"pinyin": "zhòu", "meaning": "咮嘴；鸟嘴"},
    "咯": {"pinyin": "luò", "meaning": "咯落；掉落"},
    "咰": {"pinyin": "shù", "meaning": "咰嗽；咳嗽"},
    "咱": {"pinyin": "zá", "meaning": "咱家；我们"},
    
    # 更多我们类汉字
    "咲": {"pinyin": "xiào", "meaning": "咲笑；微笑"},
    "咳": {"pinyin": "hāi", "meaning": "咳声；叹气"},
    "咴": {"pinyin": "huī", "meaning": "咴咴；马叫"},
    "咵": {"pinyin": "kuā", "meaning": "咵嘴；夸口"},
    "咶": {"pinyin": "shì", "meaning": "咶嘴；试味"},
    "咷": {"pinyin": "táo", "meaning": "咷哭；大哭"},
    "咸": {"pinyin": "xián", "meaning": "咸菜；咸味"},
    "咹": {"pinyin": "ān", "meaning": "咹静；安静"},
    "咺": {"pinyin": "xuān", "meaning": "咺哗；喧哗"},
    "咻": {"pinyin": "xiū", "meaning": "咻咻；风声"},
    
    # 更多风声类汉字
    "咼": {"pinyin": "wāi", "meaning": "咼嘴；歪嘴"},
    "咽": {"pinyin": "yè", "meaning": "咽气；断气"},
    "咾": {"pinyin": "lǎo", "meaning": "咾嗟；叹息"},
    "咿": {"pinyin": "yī", "meaning": "咿呀；婴语"},
    "哀": {"pinyin": "āi", "meaning": "哀伤；悲哀"},
    "品": {"pinyin": "pǐn", "meaning": "品质；品尝"},
    "哂": {"pinyin": "shěn", "meaning": "哂笑；微笑"},
    "哃": {"pinyin": "tóng", "meaning": "哃声；同声"},
    "哄": {"pinyin": "hǒng", "meaning": "哄骗；哄孩子"},
    "哅": {"pinyin": "xiōng", "meaning": "哅哅；胸声"},
    
    # 更多胸声类汉字
    "哆": {"pinyin": "chǐ", "meaning": "哆嗦；颤抖"},
    "哇": {"pinyin": "wā", "meaning": "哇哇；哭声"},
    "哈": {"pinyin": "hǎ", "meaning": "哈欠；打哈"},
    "哉": {"pinyin": "zāi", "meaning": "哉乎；语助"},
    "哊": {"pinyin": "yòu", "meaning": "哊哊；幼声"},
    "哋": {"pinyin": "dì", "meaning": "哋们；他们"},
    "哌": {"pinyin": "pài", "meaning": "哌嗪；化学"},
    "响": {"pinyin": "xiǎng", "meaning": "响声；响亮"},
    "哎": {"pinyin": "ài", "meaning": "哎呀；叹词"},
    "哏": {"pinyin": "gén", "meaning": "哏儿；笑料"},
    
    # 更多笑料类汉字
    "哐": {"pinyin": "kuāng", "meaning": "哐当；撞声"},
    "哑": {"pinyin": "yā", "meaning": "哑声；无声"},
    "哒": {"pinyin": "dā", "meaning": "哒哒；马蹄声"},
    "哓": {"pinyin": "xiāo", "meaning": "哓哓；吵闹"},
    "哔": {"pinyin": "bì", "meaning": "哔哔；电子音"},
    "哕": {"pinyin": "yuě", "meaning": "哕逆；呃逆"},
    "哖": {"pinyin": "nián", "meaning": "哖年；年份"},
    "哗": {"pinyin": "huā", "meaning": "哗啦；水声"},
    "哘": {"pinyin": "fā", "meaning": "哘发；发声"},
    "哙": {"pinyin": "kuài", "meaning": "哙哙；快声"},
    
    # 更多快声类汉字
    "哚": {"pinyin": "duǒ", "meaning": "哚哚；朵朵"},
    "哛": {"pinyin": "pēng", "meaning": "哛哛；碰声"},
    "哜": {"pinyin": "jì", "meaning": "哜嘴；品尝"},
    "哝": {"pinyin": "nóng", "meaning": "哝哝；浓声"},
    "哞": {"pinyin": "mōu", "meaning": "哞哞；牛叫"},
    "哟": {"pinyin": "yō", "meaning": "哟呵；感叹"},
    "哠": {"pinyin": "hào", "meaning": "哠哠；号声"},
    "員": {"pinyin": "yuán", "meaning": "員工；成员"},
    "哢": {"pinyin": "sà", "meaning": "哢嗦；啰嗦"},
    "哣": {"pinyin": "pǒu", "meaning": "哣哣；剖声"},
    
    # 更多成员类汉字
    "哤": {"pinyin": "máng", "meaning": "哤哤；忙声"},
    "哥": {"pinyin": "gē", "meaning": "哥哥；大哥"},
    "哦": {"pinyin": "ò", "meaning": "哦哦；明白"},
    "哧": {"pinyin": "chī", "meaning": "哧溜；滑声"},
    "哨": {"pinyin": "shào", "meaning": "哨兵；口哨"},
    "哩": {"pinyin": "lī", "meaning": "哩哩；里程"},
    "哪": {"pinyin": "nǎ", "meaning": "哪里；哪个"},
    "哫": {"pinyin": "zhù", "meaning": "哫哫；助声"},
    "哬": {"pinyin": "hé", "meaning": "哬哬；合声"},
    "哭": {"pinyin": "kū", "meaning": "哭泣；哭声"},
}

def batch_update_characters_42():
    """第四十二批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_42_CHARACTERS.items():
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
    print("开始第四十二批批量更新一级汉字数据...")
    success = batch_update_characters_42()
    if success:
        print("第四十二批批量更新完成！")
    else:
        print("第四十二批批量更新失败！")
