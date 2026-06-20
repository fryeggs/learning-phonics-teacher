#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第二十七批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第二十七批常用汉字数据
BATCH_27_CHARACTERS = {
    # 更多基础汉字
    "灰": {"pinyin": "huī", "meaning": "灰色；灰尘"},
    "尘": {"pinyin": "chén", "meaning": "灰尘；尘土"},
    "彩": {"pinyin": "cǎi", "meaning": "彩色；色彩"},
    "红": {"pinyin": "hóng", "meaning": "红色；红旗"},
    "绿": {"pinyin": "lǜ", "meaning": "绿色；绿叶"},
    "蓝": {"pinyin": "lán", "meaning": "蓝色；蓝天"},
    "黄": {"pinyin": "huáng", "meaning": "黄色；黄金"},
    "紫": {"pinyin": "zǐ", "meaning": "紫色；紫花"},
    "棕": {"pinyin": "zōng", "meaning": "棕色；棕榈"},
    "银": {"pinyin": "yín", "meaning": "银色；银子"},
    
    # 更多金属词汇
    "金": {"pinyin": "jīn", "meaning": "金色；黄金"},
    "铜": {"pinyin": "tóng", "meaning": "铜器；青铜"},
    "铁": {"pinyin": "tiě", "meaning": "铁器；钢铁"},
    "铝": {"pinyin": "lǚ", "meaning": "铝合金；铝箔"},
    "锌": {"pinyin": "xīn", "meaning": "锌片；锌合金"},
    "锡": {"pinyin": "xī", "meaning": "锡纸；锡器"},
    "汞": {"pinyin": "gǒng", "meaning": "水银；汞柱"},
    "镍": {"pinyin": "niè", "meaning": "镍币；镍合金"},
    "钛": {"pinyin": "tài", "meaning": "钛合金；钛金"},
    "塑": {"pinyin": "sù", "meaning": "塑料；塑造"},
    
    # 更多材料词汇
    "胶": {"pinyin": "jiāo", "meaning": "胶水；橡胶"},
    "橡": {"pinyin": "xiàng", "meaning": "橡胶；橡树"},
    "皮": {"pinyin": "pí", "meaning": "皮革；皮肤"},
    "革": {"pinyin": "gé", "meaning": "皮革；革命"},
    "布": {"pinyin": "bù", "meaning": "布料；分布"},
    "丝": {"pinyin": "sī", "meaning": "丝绸；蚕丝"},
    "绸": {"pinyin": "chóu", "meaning": "丝绸；绸缎"},
    "缎": {"pinyin": "duàn", "meaning": "绸缎；缎子"},
    "棉": {"pinyin": "mián", "meaning": "棉花；棉布"},
    "麻": {"pinyin": "má", "meaning": "麻布；芝麻"},
    
    # 更多织物词汇
    "线": {"pinyin": "xiàn", "meaning": "毛线；线条"},
    "纱": {"pinyin": "shā", "meaning": "纱布；纱线"},
    "网": {"pinyin": "wǎng", "meaning": "纱网；网络"},
    "绳": {"pinyin": "shéng", "meaning": "绳子；绳索"},
    "索": {"pinyin": "suǒ", "meaning": "绳索；索取"},
    "链": {"pinyin": "liàn", "meaning": "链子；项链"},
    "环": {"pinyin": "huán", "meaning": "环节；环境"},
    "扣": {"pinyin": "kòu", "meaning": "纽扣；扣子"},
    "钮": {"pinyin": "niǔ", "meaning": "纽扣；按钮"},
    "按": {"pinyin": "àn", "meaning": "按钮；按压"},
    
    # 更多动作词汇
    "压": {"pinyin": "yā", "meaning": "按压；压力"},
    "挤": {"pinyin": "jǐ", "meaning": "挤压；拥挤"},
    "拥": {"pinyin": "yōng", "meaning": "拥挤；拥抱"},
    "抱": {"pinyin": "bào", "meaning": "拥抱；怀抱"},
    "搂": {"pinyin": "lǒu", "meaning": "搂抱；搂住"},
    "抓": {"pinyin": "zhuā", "meaning": "抓住；抓取"},
    "握": {"pinyin": "wò", "meaning": "握住；把握"},
    "把": {"pinyin": "bǎ", "meaning": "把握；把手"},
    "拿": {"pinyin": "ná", "meaning": "拿取；拿住"},
    "捡": {"pinyin": "jiǎn", "meaning": "捡起；拾捡"},
    
    # 更多拾取词汇
    "拾": {"pinyin": "shí", "meaning": "拾捡；拾起"},
    "捞": {"pinyin": "lāo", "meaning": "捞取；打捞"},
    "捕": {"pinyin": "bǔ", "meaning": "捕捉；捕鱼"},
    "捉": {"pinyin": "zhuō", "meaning": "捕捉；捉住"},
    "抢": {"pinyin": "qiǎng", "meaning": "抢夺；抢救"},
    "夺": {"pinyin": "duó", "meaning": "抢夺；夺取"},
    "争": {"pinyin": "zhēng", "meaning": "争夺；争取"},
    "抗": {"pinyin": "kàng", "meaning": "抗争；抵抗"},
    "抵": {"pinyin": "dǐ", "meaning": "抵抗；抵达"},
    "挡": {"pinyin": "dǎng", "meaning": "阻挡；挡住"},
    
    # 更多阻挡词汇
    "阻": {"pinyin": "zǔ", "meaning": "阻挡；阻止"},
    "拦": {"pinyin": "lán", "meaning": "拦截；拦住"},
    "截": {"pinyin": "jié", "meaning": "拦截；截止"},
    "堵": {"pinyin": "dǔ", "meaning": "堵塞；堵住"},
    "塞": {"pinyin": "sāi", "meaning": "堵塞；塞子"},
    "卡": {"pinyin": "kǎ", "meaning": "卡住；卡片"},
    "钳": {"pinyin": "qián", "meaning": "钳子；钳制"},
    "制": {"pinyin": "zhì", "meaning": "钳制；制作"},
    "控": {"pinyin": "kòng", "meaning": "控制；遥控"},
    "管": {"pinyin": "guǎn", "meaning": "管制；管理"},
    
    # 更多管理词汇
    "治": {"pinyin": "zhì", "meaning": "治理；治疗"},
    "疗": {"pinyin": "liáo", "meaning": "治疗；疗法"},
    "法": {"pinyin": "fǎ", "meaning": "疗法；方法"},
    "途": {"pinyin": "tú", "meaning": "途径；路途"},
    "径": {"pinyin": "jìng", "meaning": "途径；小径"},
    "程": {"pinyin": "chéng", "meaning": "路程；过程"},
    "序": {"pinyin": "xù", "meaning": "程序；顺序"},
    "步": {"pinyin": "bù", "meaning": "步骤；脚步"},
    "骤": {"pinyin": "zhòu", "meaning": "步骤；骤然"},
    "阶": {"pinyin": "jiē", "meaning": "阶段；台阶"},
    
    # 更多阶段词汇
    "段": {"pinyin": "duàn", "meaning": "阶段；段落"},
    "层": {"pinyin": "céng", "meaning": "层次；楼层"},
    "次": {"pinyin": "cì", "meaning": "层次；次数"},
    "级": {"pinyin": "jí", "meaning": "等级；年级"},
    "等": {"pinyin": "děng", "meaning": "等级；等待"},
    "类": {"pinyin": "lèi", "meaning": "等类；种类"},
    "别": {"pinyin": "bié", "meaning": "类别；特别"},
    "档": {"pinyin": "dàng", "meaning": "档次；档案"},
    "案": {"pinyin": "àn", "meaning": "档案；方案"},
    "卷": {"pinyin": "juàn", "meaning": "卷宗；试卷"},
    
    # 更多文档词汇
    "宗": {"pinyin": "zōng", "meaning": "卷宗；宗教"},
    "教": {"pinyin": "jiào", "meaning": "宗教；教育"},
    "育": {"pinyin": "yù", "meaning": "教育；养育"},
    "培": {"pinyin": "péi", "meaning": "培育；培养"},
    "训": {"pinyin": "xùn", "meaning": "训练；教训"},
    "练": {"pinyin": "liàn", "meaning": "训练；练习"},
    "习": {"pinyin": "xí", "meaning": "练习；学习"},
    "校": {"pinyin": "xiào", "meaning": "学校；校园"},
    "园": {"pinyin": "yuán", "meaning": "校园；花园"},
    "班": {"pinyin": "bān", "meaning": "班级；上班"},
    
    # 更多学校词汇
    "组": {"pinyin": "zǔ", "meaning": "小组；组织"},
    "队": {"pinyin": "duì", "meaning": "队伍；排队"},
    "员": {"pinyin": "yuán", "meaning": "队员；成员"},
    "长": {"pinyin": "zhǎng", "meaning": "队长；班长"},
    "师": {"pinyin": "shī", "meaning": "老师；师父"},
    "父": {"pinyin": "fù", "meaning": "师父；父亲"},
    "母": {"pinyin": "mǔ", "meaning": "母亲；字母"},
    "亲": {"pinyin": "qīn", "meaning": "父亲；亲人"},
    "族": {"pinyin": "zú", "meaning": "民族；种族"},
    "民": {"pinyin": "mín", "meaning": "民族；人民"},
    
    # 更多人民词汇
    "身": {"pinyin": "shēn", "meaning": "身体；身高"},
    "躯": {"pinyin": "qū", "meaning": "身躯；躯体"},
    "肢": {"pinyin": "zhī", "meaning": "肢体；四肢"},
    "骨": {"pinyin": "gǔ", "meaning": "骨头；骨骼"},
    "骼": {"pinyin": "gé", "meaning": "骨骼；骨架"},
    "架": {"pinyin": "jià", "meaning": "骨架；架子"},
    "肉": {"pinyin": "ròu", "meaning": "肌肉；肉类"},
    "肌": {"pinyin": "jī", "meaning": "肌肉；肌肤"},
    "肤": {"pinyin": "fū", "meaning": "肌肤；皮肤"},
    "肺": {"pinyin": "fèi", "meaning": "肺部；肺炎"},
    
    # 更多器官词汇
    "肝": {"pinyin": "gān", "meaning": "肝脏；肝胆"},
    "胆": {"pinyin": "dǎn", "meaning": "肝胆；胆量"},
    "胃": {"pinyin": "wèi", "meaning": "胃部；胃口"},
    "肠": {"pinyin": "cháng", "meaning": "肠胃；肠道"},
    "肾": {"pinyin": "shèn", "meaning": "肾脏；肾虚"},
    "血": {"pinyin": "xuè", "meaning": "血液；血管"},
    "液": {"pinyin": "yè", "meaning": "血液；液体"},
    "脉": {"pinyin": "mài", "meaning": "血脉；脉搏"},
    "搏": {"pinyin": "bó", "meaning": "脉搏；搏斗"},
    "跳": {"pinyin": "tiào", "meaning": "心跳；跳跃"},
    
    # 更多跳跃词汇
    "跃": {"pinyin": "yuè", "meaning": "跳跃；活跃"},
    "蹦": {"pinyin": "bèng", "meaning": "蹦跳；蹦床"},
    "床": {"pinyin": "chuáng", "meaning": "蹦床；床铺"},
    "被": {"pinyin": "bèi", "meaning": "被子；被动"},
    "褥": {"pinyin": "rù", "meaning": "褥子；床褥"},
    "枕": {"pinyin": "zhěn", "meaning": "枕头；枕边"},
    "席": {"pinyin": "xí", "meaning": "席子；座席"},
    "毯": {"pinyin": "tǎn", "meaning": "毛毯；地毯"},
    "毡": {"pinyin": "zhān", "meaning": "毛毡；毡帽"},
    "帕": {"pinyin": "pà", "meaning": "手帕；头帕"},
}

def batch_update_characters_27():
    """第二十七批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_27_CHARACTERS.items():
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
    print("开始第二十七批批量更新一级汉字数据...")
    success = batch_update_characters_27()
    if success:
        print("第二十七批批量更新完成！")
    else:
        print("第二十七批批量更新失败！")
