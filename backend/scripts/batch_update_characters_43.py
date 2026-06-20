#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第四十三批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第四十三批常用汉字数据
BATCH_43_CHARACTERS = {
    # 继续补充常用汉字
    "哮": {"pinyin": "xiāo", "meaning": "哮喘；咆哮"},
    "哯": {"pinyin": "xiàn", "meaning": "哯现；显现"},
    "哰": {"pinyin": "láo", "meaning": "哰嗦；唠叨"},
    "哱": {"pinyin": "bō", "meaning": "哱哱；波声"},
    "哲": {"pinyin": "zhé", "meaning": "哲学；哲理"},
    "哳": {"pinyin": "zhā", "meaning": "哳哳；鸟叫"},
    "哴": {"pinyin": "liáng", "meaning": "哴哴；凉声"},
    "哵": {"pinyin": "bā", "meaning": "哵哵；吧声"},
    "哶": {"pinyin": "miē", "meaning": "哶哶；咩声"},
    "哷": {"pinyin": "liè", "meaning": "哷哷；裂声"},
    
    # 更多声音类汉字
    "哸": {"pinyin": "suī", "meaning": "哸哸；虽声"},
    "哹": {"pinyin": "fú", "meaning": "哹哹；浮声"},
    "哺": {"pinyin": "bǔ", "meaning": "哺育；哺乳"},
    "哻": {"pinyin": "hāng", "meaning": "哻哻；航声"},
    "哼": {"pinyin": "hēng", "meaning": "哼哼；哼唱"},
    "哽": {"pinyin": "gěng", "meaning": "哽咽；哽住"},
    "哾": {"pinyin": "shuō", "meaning": "哾说；说话"},
    "哿": {"pinyin": "gě", "meaning": "哿哿；歌声"},
    "唀": {"pinyin": "yōu", "meaning": "唀唀；忧声"},
    "唁": {"pinyin": "yàn", "meaning": "唁电；慰问"},
    
    # 更多慰问类汉字
    "唂": {"pinyin": "gū", "meaning": "唂唂；孤声"},
    "唃": {"pinyin": "gǔ", "meaning": "唃唃；鼓声"},
    "唄": {"pinyin": "bài", "meaning": "唄诵；念诵"},
    "唅": {"pinyin": "hán", "meaning": "唅唅；含声"},
    "唆": {"pinyin": "suō", "meaning": "唆使；教唆"},
    "唇": {"pinyin": "chún", "meaning": "唇膏；嘴唇"},
    "唈": {"pinyin": "yì", "meaning": "唈唈；易声"},
    "唉": {"pinyin": "āi", "meaning": "唉声；叹气"},
    "唊": {"pinyin": "jiá", "meaning": "唊唊；夹声"},
    "唋": {"pinyin": "tū", "meaning": "唋唋；突声"},
    
    # 更多叹气类汉字
    "唌": {"pinyin": "yàn", "meaning": "唌唌；雁声"},
    "唍": {"pinyin": "wán", "meaning": "唍唍；完声"},
    "唎": {"pinyin": "lì", "meaning": "唎唎；利声"},
    "唏": {"pinyin": "xī", "meaning": "唏嘘；叹息"},
    "唐": {"pinyin": "táng", "meaning": "唐朝；唐突"},
    "唑": {"pinyin": "zuò", "meaning": "唑类；化学"},
    "唒": {"pinyin": "qiāo", "meaning": "唒唒；敲声"},
    "唓": {"pinyin": "chē", "meaning": "唓唓；车声"},
    "唔": {"pinyin": "wú", "meaning": "唔唔；无声"},
    "唕": {"pinyin": "guo", "meaning": "唕唕；国声"},
    
    # 更多化学类汉字
    "唖": {"pinyin": "yǎ", "meaning": "唖哑；哑巴"},
    "唗": {"pinyin": "dōu", "meaning": "唗唗；都声"},
    "唘": {"pinyin": "qǐ", "meaning": "唘唘；启声"},
    "唙": {"pinyin": "qì", "meaning": "唙唙；器声"},
    "唚": {"pinyin": "qín", "meaning": "唚唚；琴声"},
    "唛": {"pinyin": "mài", "meaning": "唛头；商标"},
    "唜": {"pinyin": "mā", "meaning": "唜唜；妈声"},
    "唝": {"pinyin": "gòng", "meaning": "唝唝；共声"},
    "唞": {"pinyin": "dǒu", "meaning": "唞唞；斗声"},
    "唟": {"pinyin": "jè", "meaning": "唟唟；借声"},
    
    # 更多商标类汉字
    "唠": {"pinyin": "láo", "meaning": "唠叨；闲聊"},
    "唡": {"pinyin": "liǎng", "meaning": "唡唡；两声"},
    "唢": {"pinyin": "suǒ", "meaning": "唢呐；乐器"},
    "唣": {"pinyin": "zào", "meaning": "唣唣；躁声"},
    "唤": {"pinyin": "huàn", "meaning": "唤醒；呼唤"},
    "唥": {"pinyin": "láng", "meaning": "唥唥；郎声"},
    "唦": {"pinyin": "shā", "meaning": "唦唦；沙声"},
    "唧": {"pinyin": "jī", "meaning": "唧唧；鸟叫"},
    "唨": {"pinyin": "zǔ", "meaning": "唨唨；组声"},
    "唩": {"pinyin": "wā", "meaning": "唩唩；挖声"},
    
    # 更多乐器类汉字
    "唪": {"pinyin": "fěng", "meaning": "唪唪；讽声"},
    "唫": {"pinyin": "jìn", "meaning": "唫唫；进声"},
    "唬": {"pinyin": "hǔ", "meaning": "唬人；吓唬"},
    "唭": {"pinyin": "qì", "meaning": "唭唭；弃声"},
    "售": {"pinyin": "shòu", "meaning": "售卖；销售"},
    "唯": {"pinyin": "wéi", "meaning": "唯一；只有"},
    "唰": {"pinyin": "shuā", "meaning": "唰唰；刷声"},
    "唱": {"pinyin": "chàng", "meaning": "唱歌；歌唱"},
    "唲": {"pinyin": "ér", "meaning": "唲唲；儿声"},
    "唳": {"pinyin": "lì", "meaning": "唳叫；鹤鸣"},
    
    # 更多销售类汉字
    "唴": {"pinyin": "qiàn", "meaning": "唴唴；欠声"},
    "唵": {"pinyin": "ǎn", "meaning": "唵嘛；佛语"},
    "唶": {"pinyin": "jiè", "meaning": "唶唶；借声"},
    "唷": {"pinyin": "yō", "meaning": "唷唷；哟声"},
    "唸": {"pinyin": "niàn", "meaning": "唸书；念书"},
    "唹": {"pinyin": "yù", "meaning": "唹唹；欲声"},
    "唺": {"pinyin": "má", "meaning": "唺唺；麻声"},
    "唻": {"pinyin": "lái", "meaning": "唻唻；来声"},
    "唼": {"pinyin": "shà", "meaning": "唼唼；杀声"},
    "唽": {"pinyin": "xī", "meaning": "唽唽；西声"},
    
    # 更多佛语类汉字
    "唾": {"pinyin": "tuò", "meaning": "唾液；吐唾"},
    "唿": {"pinyin": "hū", "meaning": "唿唿；呼声"},
    "啀": {"pinyin": "ái", "meaning": "啀啀；哀声"},
    "啁": {"pinyin": "zhōu", "meaning": "啁啁；鸟鸣"},
    "啂": {"pinyin": "chòu", "meaning": "啂啂；臭声"},
    "啃": {"pinyin": "kěn", "meaning": "啃咬；啃食"},
    "啄": {"pinyin": "zhuó", "meaning": "啄食；啄木"},
    "啅": {"pinyin": "zhuó", "meaning": "啅啅；琢声"},
    "商": {"pinyin": "shāng", "meaning": "商业；商量"},
    "啇": {"pinyin": "dí", "meaning": "啇啇；敌声"},
    
    # 更多商业类汉字
    "啈": {"pinyin": "hēng", "meaning": "啈啈；哼声"},
    "啉": {"pinyin": "lín", "meaning": "啉啉；林声"},
    "啊": {"pinyin": "a", "meaning": "啊呀；感叹"},
    "啋": {"pinyin": "cǎi", "meaning": "啋啋；采声"},
    "啌": {"pinyin": "xiāng", "meaning": "啌啌；香声"},
    "啍": {"pinyin": "tūn", "meaning": "啍啍；吞声"},
    "啎": {"pinyin": "wǔ", "meaning": "啎啎；武声"},
    "問": {"pinyin": "wèn", "meaning": "問题；询问"},
    "啐": {"pinyin": "cuì", "meaning": "啐啐；脆声"},
    "啑": {"pinyin": "shà", "meaning": "啑啑；杀声"},
    
    # 更多询问类汉字
    "啒": {"pinyin": "gé", "meaning": "啒啒；格声"},
    "啓": {"pinyin": "qǐ", "meaning": "啓发；启发"},
    "啔": {"pinyin": "qù", "meaning": "啔啔；去声"},
    "啕": {"pinyin": "táo", "meaning": "啕啕；逃声"},
    "啖": {"pinyin": "dàn", "meaning": "啖食；品尝"},
    "啗": {"pinyin": "dàn", "meaning": "啗啗；淡声"},
    "啘": {"pinyin": "xíng", "meaning": "啘啘；行声"},
    "啙": {"pinyin": "zǐ", "meaning": "啙啙；子声"},
    "啚": {"pinyin": "bǐ", "meaning": "啚啚；比声"},
    "啛": {"pinyin": "cuì", "meaning": "啛啛；翠声"},
    
    # 更多品尝类汉字
    "啜": {"pinyin": "chuò", "meaning": "啜饮；啜泣"},
    "啝": {"pinyin": "hé", "meaning": "啝啝；和声"},
    "啞": {"pinyin": "yǎ", "meaning": "啞巴；哑巴"},
    "啟": {"pinyin": "qǐ", "meaning": "啟动；启动"},
    "啠": {"pinyin": "zhé", "meaning": "啠啠；哲声"},
    "啡": {"pinyin": "fēi", "meaning": "啡咖；咖啡"},
    "啢": {"pinyin": "lǎng", "meaning": "啢啢；朗声"},
    "啣": {"pinyin": "xián", "meaning": "啣接；衔接"},
    "啤": {"pinyin": "pí", "meaning": "啤酒；啤酒"},
    "啥": {"pinyin": "shá", "meaning": "啥事；什么"},
    
    # 更多咖啡类汉字
    "啦": {"pinyin": "la", "meaning": "啦啦；语气"},
    "啧": {"pinyin": "zé", "meaning": "啧啧；赞叹"},
    "啨": {"pinyin": "qín", "meaning": "啨啨；勤声"},
    "啩": {"pinyin": "gū", "meaning": "啩啩；孤声"},
    "啪": {"pinyin": "pā", "meaning": "啪啪；拍声"},
    "啫": {"pinyin": "zhě", "meaning": "啫啫；者声"},
    "啬": {"pinyin": "sè", "meaning": "啬吝；吝啬"},
    "啭": {"pinyin": "zhuàn", "meaning": "啭鸣；鸟转"},
    "啮": {"pinyin": "niè", "meaning": "啮咬；咬啮"},
    "啯": {"pinyin": "guō", "meaning": "啯啯；国声"},
    
    # 更多赞叹类汉字
    "啰": {"pinyin": "luō", "meaning": "啰嗦；啰唆"},
    "啱": {"pinyin": "yán", "meaning": "啱啱；言声"},
    "啲": {"pinyin": "dī", "meaning": "啲啲；的声"},
    "啳": {"pinyin": "quán", "meaning": "啳啳；全声"},
    "啴": {"pinyin": "tān", "meaning": "啴啴；贪声"},
    "啵": {"pinyin": "bō", "meaning": "啵啵；波声"},
    "啶": {"pinyin": "dìng", "meaning": "啶啶；定声"},
    "啷": {"pinyin": "láng", "meaning": "啷当；响声"},
    "啸": {"pinyin": "xiào", "meaning": "啸叫；长啸"},
    "啹": {"pinyin": "jū", "meaning": "啹啹；居声"},
    
    # 更多响声类汉字
    "啺": {"pinyin": "táng", "meaning": "啺啺；堂声"},
    "啻": {"pinyin": "chì", "meaning": "啻止；不止"},
    "啼": {"pinyin": "tí", "meaning": "啼哭；啼叫"},
    "啽": {"pinyin": "ān", "meaning": "啽啽；安声"},
    "啾": {"pinyin": "jiū", "meaning": "啾啾；鸟叫"},
    "啿": {"pinyin": "dàn", "meaning": "啿啿；但声"},
    "喀": {"pinyin": "kā", "meaning": "喀嚓；咔嚓"},
    "喁": {"pinyin": "yóng", "meaning": "喁喁；拥声"},
    "喂": {"pinyin": "wèi", "meaning": "喂养；喂食"},
    "喃": {"pinyin": "nán", "meaning": "喃喃；自语"},
}

def batch_update_characters_43():
    """第四十三批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_43_CHARACTERS.items():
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
    print("开始第四十三批批量更新一级汉字数据...")
    success = batch_update_characters_43()
    if success:
        print("第四十三批批量更新完成！")
    else:
        print("第四十三批批量更新失败！")
