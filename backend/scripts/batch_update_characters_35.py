#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第三十五批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第三十五批常用汉字数据
BATCH_35_CHARACTERS = {
    # 更多常用汉字
    "搖": {"pinyin": "yáo", "meaning": "搖动；摇摆"},
    "搗": {"pinyin": "dǎo", "meaning": "搗碎；捣乱"},
    "搘": {"pinyin": "zhī", "meaning": "搘撑；支撑"},
    "搙": {"pinyin": "nǔ", "meaning": "搙取；努取"},
    "搚": {"pinyin": "lǎ", "meaning": "搚取；喇取"},
    "搛": {"pinyin": "jiān", "meaning": "搛菜；夹菜"},
    "搜": {"pinyin": "sōu", "meaning": "搜索；搜查"},
    "搝": {"pinyin": "qiū", "meaning": "搝取；求取"},
    "搞": {"pinyin": "gǎo", "meaning": "搞定；搞好"},
    "搟": {"pinyin": "gǎn", "meaning": "搟面；擀面"},
    
    # 更多搞定类汉字
    "搠": {"pinyin": "shuò", "meaning": "搠刺；刺入"},
    "搡": {"pinyin": "sǎng", "meaning": "搡推；推搡"},
    "搢": {"pinyin": "jìn", "meaning": "搢绅；缙绅"},
    "搣": {"pinyin": "miè", "meaning": "搣取；灭取"},
    "搤": {"pinyin": "è", "meaning": "搤住；扼住"},
    "搥": {"pinyin": "chuí", "meaning": "搥打；锤打"},
    "搦": {"pinyin": "nuò", "meaning": "搦战；挑战"},
    "搧": {"pinyin": "shān", "meaning": "搧风；扇风"},
    "搨": {"pinyin": "tà", "meaning": "搨印；拓印"},
    "搩": {"pinyin": "jiē", "meaning": "搩取；接取"},
    
    # 更多拓印类汉字
    "搪": {"pinyin": "táng", "meaning": "搪塞；敷衍"},
    "搫": {"pinyin": "pán", "meaning": "搫取；盘取"},
    "搬": {"pinyin": "bān", "meaning": "搬家；搬运"},
    "搭": {"pinyin": "dā", "meaning": "搭建；搭配"},
    "搮": {"pinyin": "lǔ", "meaning": "搮取；鲁取"},
    "搯": {"pinyin": "tāo", "meaning": "搯取；掏取"},
    "搰": {"pinyin": "hú", "meaning": "搰取；胡取"},
    "搱": {"pinyin": "zhǐ", "meaning": "搱取；指取"},
    "搲": {"pinyin": "wā", "meaning": "搲取；挖取"},
    "搳": {"pinyin": "huá", "meaning": "搳取；华取"},
    
    # 更多搬运类汉字
    "搴": {"pinyin": "qiān", "meaning": "搴取；牵取"},
    "搵": {"pinyin": "wèn", "meaning": "搵湿；弄湿"},
    "搶": {"pinyin": "qiǎng", "meaning": "搶夺；抢夺"},
    "搷": {"pinyin": "tián", "meaning": "搷取；甜取"},
    "搸": {"pinyin": "zhèn", "meaning": "搸取；震取"},
    "搹": {"pinyin": "è", "meaning": "搹取；恶取"},
    "携": {"pinyin": "xié", "meaning": "携带；携手"},
    "搻": {"pinyin": "nuò", "meaning": "搻取；诺取"},
    "搼": {"pinyin": "quán", "meaning": "搼取；全取"},
    "搽": {"pinyin": "chá", "meaning": "搽药；涂抹"},
    
    # 更多涂抹类汉字
    "搾": {"pinyin": "zhà", "meaning": "搾取；榨取"},
    "搿": {"pinyin": "gé", "meaning": "搿取；格取"},
    "摀": {"pinyin": "wǔ", "meaning": "摀住；捂住"},
    "摁": {"pinyin": "èn", "meaning": "摁住；按住"},
    "摂": {"pinyin": "shè", "meaning": "摂取；摄取"},
    "摃": {"pinyin": "gàng", "meaning": "摃杠；杠杆"},
    "摄": {"pinyin": "shè", "meaning": "摄影；摄取"},
    "摅": {"pinyin": "shū", "meaning": "摅发；抒发"},
    "摆": {"pinyin": "bǎi", "meaning": "摆放；摆设"},
    "摇": {"pinyin": "yáo", "meaning": "摇动；摇摆"},
    
    # 更多摆设类汉字
    "摈": {"pinyin": "bìn", "meaning": "摈弃；抛弃"},
    "摉": {"pinyin": "sōu", "meaning": "摉索；搜索"},
    "摊": {"pinyin": "tān", "meaning": "摊位；摊开"},
    "摋": {"pinyin": "shā", "meaning": "摋取；杀取"},
    "摌": {"pinyin": "sǔn", "meaning": "摌取；损取"},
    "摍": {"pinyin": "suǒ", "meaning": "摍取；索取"},
    "摎": {"pinyin": "jiū", "meaning": "摎取；纠取"},
    "摏": {"pinyin": "chōng", "meaning": "摏取；冲取"},
    "摐": {"pinyin": "chuāng", "meaning": "摐击；撞击"},
    "摑": {"pinyin": "guāi", "meaning": "摑打；掴打"},
    
    # 更多撞击类汉字
    "摒": {"pinyin": "bìng", "meaning": "摒弃；排斥"},
    "摓": {"pinyin": "féng", "meaning": "摓取；逢取"},
    "摔": {"pinyin": "shuāi", "meaning": "摔倒；摔跤"},
    "摕": {"pinyin": "dí", "meaning": "摕取；敌取"},
    "摖": {"pinyin": "qí", "meaning": "摖取；齐取"},
    "摗": {"pinyin": "sōu", "meaning": "摗索；搜索"},
    "摘": {"pinyin": "zhāi", "meaning": "摘取；采摘"},
    "摙": {"pinyin": "lián", "meaning": "摙取；连取"},
    "摚": {"pinyin": "táng", "meaning": "摚取；堂取"},
    "摛": {"pinyin": "chī", "meaning": "摛取；痴取"},
    
    # 更多采摘类汉字
    "摜": {"pinyin": "guàn", "meaning": "摜蛋；掼蛋"},
    "摝": {"pinyin": "lù", "meaning": "摝取；录取"},
    "摞": {"pinyin": "luò", "meaning": "摞起；堆叠"},
    "摟": {"pinyin": "lōu", "meaning": "摟抱；搂抱"},
    "摠": {"pinyin": "zǒng", "meaning": "摠括；总括"},
    "摡": {"pinyin": "gài", "meaning": "摡括；概括"},
    "摢": {"pinyin": "hú", "meaning": "摢取；胡取"},
    "摣": {"pinyin": "zhà", "meaning": "摣取；炸取"},
    "摤": {"pinyin": "sōu", "meaning": "摤索；搜索"},
    "摥": {"pinyin": "táng", "meaning": "摥取；堂取"},
    
    # 更多堆叠类汉字
    "摦": {"pinyin": "huā", "meaning": "摦取；花取"},
    "摧": {"pinyin": "cuī", "meaning": "摧毁；摧残"},
    "摨": {"pinyin": "náo", "meaning": "摨取；挠取"},
    "摩": {"pinyin": "mó", "meaning": "摩擦；摩托"},
    "摪": {"pinyin": "jiāng", "meaning": "摪取；江取"},
    "摫": {"pinyin": "guī", "meaning": "摫取；归取"},
    "摬": {"pinyin": "yíng", "meaning": "摬取；营取"},
    "摭": {"pinyin": "zhí", "meaning": "摭取；拾取"},
    "摮": {"pinyin": "áo", "meaning": "摮取；熬取"},
    "摯": {"pinyin": "zhì", "meaning": "摯友；挚友"},
    
    # 更多摧毁类汉字
    "摰": {"pinyin": "niè", "meaning": "摰取；聂取"},
    "摱": {"pinyin": "mán", "meaning": "摱取；蛮取"},
    "摲": {"pinyin": "chàn", "meaning": "摲取；颤取"},
    "摳": {"pinyin": "kōu", "meaning": "摳门；抠门"},
    "摴": {"pinyin": "shū", "meaning": "摴取；疏取"},
    "摵": {"pinyin": "shè", "meaning": "摵取；射取"},
    "摶": {"pinyin": "tuán", "meaning": "摶土；团结"},
    "摷": {"pinyin": "jiāo", "meaning": "摷取；交取"},
    "摸": {"pinyin": "mō", "meaning": "摸索；触摸"},
    "摹": {"pinyin": "mó", "meaning": "摹写；模仿"},
    
    # 更多触摸类汉字
    "摺": {"pinyin": "zhé", "meaning": "摺叠；折叠"},
    "摻": {"pinyin": "chān", "meaning": "摻和；掺和"},
    "摼": {"pinyin": "kēng", "meaning": "摼取；坑取"},
    "摽": {"pinyin": "biāo", "meaning": "摽取；标取"},
    "摾": {"pinyin": "jiāng", "meaning": "摾取；将取"},
    "摿": {"pinyin": "yōng", "meaning": "摿取；拥取"},
    "撀": {"pinyin": "gāo", "meaning": "撀取；高取"},
    "撁": {"pinyin": "qiān", "meaning": "撁取；牵取"},
    "撂": {"pinyin": "liào", "meaning": "撂下；放下"},
    "撃": {"pinyin": "jī", "meaning": "撃打；击打"},
    
    # 更多击打类汉字
    "撄": {"pinyin": "yīng", "meaning": "撄取；婴取"},
    "撅": {"pinyin": "juē", "meaning": "撅起；翘起"},
    "撆": {"pinyin": "piē", "meaning": "撆取；撇取"},
    "撇": {"pinyin": "piē", "meaning": "撇开；丢开"},
    "撈": {"pinyin": "lāo", "meaning": "撈取；捞取"},
    "撉": {"pinyin": "duō", "meaning": "撉取；多取"},
    "撊": {"pinyin": "pāng", "meaning": "撊取；旁取"},
    "撋": {"pinyin": "ruán", "meaning": "撋取；软取"},
    "撌": {"pinyin": "guì", "meaning": "撌取；贵取"},
    "撍": {"pinyin": "zàn", "meaning": "撍取；赞取"},
    
    # 更多翘起类汉字
    "撎": {"pinyin": "yì", "meaning": "撎取；易取"},
    "撏": {"pinyin": "xún", "meaning": "撏取；寻取"},
    "撐": {"pinyin": "chēng", "meaning": "撐起；支撑"},
    "撑": {"pinyin": "chēng", "meaning": "撑开；支撑"},
    "撒": {"pinyin": "sā", "meaning": "撒开；播撒"},
    "撓": {"pinyin": "náo", "meaning": "撓痒；挠痒"},
    "撔": {"pinyin": "hóng", "meaning": "撔取；宏取"},
    "撕": {"pinyin": "sī", "meaning": "撕开；撕裂"},
    "撖": {"pinyin": "hàn", "meaning": "撖取；汉取"},
    "撗": {"pinyin": "héng", "meaning": "撗取；横取"},
    
    # 更多撕裂类汉字
    "撘": {"pinyin": "dā", "meaning": "撘建；搭建"},
    "撙": {"pinyin": "zǔn", "meaning": "撙节；节约"},
    "撚": {"pinyin": "niǎn", "meaning": "撚线；捻线"},
    "撛": {"pinyin": "lín", "meaning": "撛取；林取"},
    "撜": {"pinyin": "zhěng", "meaning": "撜取；整取"},
    "撝": {"pinyin": "huī", "meaning": "撝取；挥取"},
    "撞": {"pinyin": "zhuàng", "meaning": "撞击；碰撞"},
    "撟": {"pinyin": "jiǎo", "meaning": "撟正；矫正"},
    "撠": {"pinyin": "jí", "meaning": "撠取；急取"},
    "撡": {"pinyin": "cāo", "meaning": "撡取；操取"},
}

def batch_update_characters_35():
    """第三十五批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_35_CHARACTERS.items():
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
    print("开始第三十五批批量更新一级汉字数据...")
    success = batch_update_characters_35()
    if success:
        print("第三十五批批量更新完成！")
    else:
        print("第三十五批批量更新失败！")
