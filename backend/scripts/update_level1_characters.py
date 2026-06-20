#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 一级汉字的拼音和含义数据（常用汉字）
LEVEL1_CHARACTERS = {
    # 基础汉字
    "一": {"pinyin": "yī", "meaning": "数字1；一个；全部"},
    "二": {"pinyin": "èr", "meaning": "数字2；两个"},
    "三": {"pinyin": "sān", "meaning": "数字3；三个"},
    "四": {"pinyin": "sì", "meaning": "数字4；四个"},
    "五": {"pinyin": "wǔ", "meaning": "数字5；五个"},
    "六": {"pinyin": "liù", "meaning": "数字6；六个"},
    "七": {"pinyin": "qī", "meaning": "数字7；七个"},
    "八": {"pinyin": "bā", "meaning": "数字8；八个"},
    "九": {"pinyin": "jiǔ", "meaning": "数字9；九个"},
    "十": {"pinyin": "shí", "meaning": "数字10；十个"},

    # 基本字符
    "人": {"pinyin": "rén", "meaning": "人类；人民"},
    "大": {"pinyin": "dà", "meaning": "大的；重要的"},
    "小": {"pinyin": "xiǎo", "meaning": "小的；年幼的"},
    "上": {"pinyin": "shàng", "meaning": "上面；向上"},
    "下": {"pinyin": "xià", "meaning": "下面；向下"},
    "中": {"pinyin": "zhōng", "meaning": "中间；中国"},
    "天": {"pinyin": "tiān", "meaning": "天空；一天"},
    "地": {"pinyin": "dì", "meaning": "地面；土地"},
    "山": {"pinyin": "shān", "meaning": "山峰；高山"},
    "水": {"pinyin": "shuǐ", "meaning": "水；液体"},

    # 常用动词
    "来": {"pinyin": "lái", "meaning": "来到；到来"},
    "去": {"pinyin": "qù", "meaning": "离开；前往"},
    "看": {"pinyin": "kàn", "meaning": "观看；看见"},
    "听": {"pinyin": "tīng", "meaning": "听见；倾听"},
    "说": {"pinyin": "shuō", "meaning": "说话；讲述"},
    "走": {"pinyin": "zǒu", "meaning": "行走；离开"},
    "跑": {"pinyin": "pǎo", "meaning": "奔跑；跑步"},
    "吃": {"pinyin": "chī", "meaning": "吃饭；食用"},
    "喝": {"pinyin": "hē", "meaning": "喝水；饮用"},
    "睡": {"pinyin": "shuì", "meaning": "睡觉；休息"},

    # 家庭称谓
    "爸": {"pinyin": "bà", "meaning": "父亲；爸爸"},
    "妈": {"pinyin": "mā", "meaning": "母亲；妈妈"},
    "爷": {"pinyin": "yé", "meaning": "爷爷；祖父"},
    "奶": {"pinyin": "nǎi", "meaning": "奶奶；牛奶"},
    "哥": {"pinyin": "gē", "meaning": "哥哥；兄长"},
    "姐": {"pinyin": "jiě", "meaning": "姐姐；姐妹"},
    "弟": {"pinyin": "dì", "meaning": "弟弟；兄弟"},
    "妹": {"pinyin": "mèi", "meaning": "妹妹；姐妹"},

    # 身体部位
    "头": {"pinyin": "tóu", "meaning": "头部；首领"},
    "手": {"pinyin": "shǒu", "meaning": "手；技能"},
    "脚": {"pinyin": "jiǎo", "meaning": "脚；足部"},
    "眼": {"pinyin": "yǎn", "meaning": "眼睛；视力"},
    "耳": {"pinyin": "ěr", "meaning": "耳朵；听力"},
    "口": {"pinyin": "kǒu", "meaning": "嘴巴；入口"},
    "鼻": {"pinyin": "bí", "meaning": "鼻子；嗅觉"},

    # 颜色
    "红": {"pinyin": "hóng", "meaning": "红色；红的"},
    "黄": {"pinyin": "huáng", "meaning": "黄色；黄的"},
    "蓝": {"pinyin": "lán", "meaning": "蓝色；蓝的"},
    "绿": {"pinyin": "lǜ", "meaning": "绿色；绿的"},
    "白": {"pinyin": "bái", "meaning": "白色；白的"},
    "黑": {"pinyin": "hēi", "meaning": "黑色；黑的"},

    # 动物
    "猫": {"pinyin": "māo", "meaning": "猫咪；小猫"},
    "狗": {"pinyin": "gǒu", "meaning": "狗；犬类"},
    "鸟": {"pinyin": "niǎo", "meaning": "鸟类；飞鸟"},
    "鱼": {"pinyin": "yú", "meaning": "鱼类；游鱼"},
    "马": {"pinyin": "mǎ", "meaning": "马匹；骏马"},
    "牛": {"pinyin": "niú", "meaning": "牛；牛类"},
    "羊": {"pinyin": "yáng", "meaning": "羊；绵羊"},
    "猪": {"pinyin": "zhū", "meaning": "猪；猪类"},

    # 食物
    "米": {"pinyin": "mǐ", "meaning": "大米；米饭"},
    "面": {"pinyin": "miàn", "meaning": "面条；面粉"},
    "菜": {"pinyin": "cài", "meaning": "蔬菜；菜肴"},
    "肉": {"pinyin": "ròu", "meaning": "肉类；肌肉"},
    "蛋": {"pinyin": "dàn", "meaning": "鸡蛋；蛋类"},
    "奶": {"pinyin": "nǎi", "meaning": "牛奶；乳汁"},
    "糖": {"pinyin": "táng", "meaning": "糖果；甜味"},
    "盐": {"pinyin": "yán", "meaning": "食盐；盐分"},

    # 学习用品
    "书": {"pinyin": "shū", "meaning": "书本；书籍"},
    "笔": {"pinyin": "bǐ", "meaning": "笔；写字工具"},
    "纸": {"pinyin": "zhǐ", "meaning": "纸张；纸类"},
    "桌": {"pinyin": "zhuō", "meaning": "桌子；台面"},
    "椅": {"pinyin": "yǐ", "meaning": "椅子；座椅"},

    # 时间
    "年": {"pinyin": "nián", "meaning": "年份；一年"},
    "月": {"pinyin": "yuè", "meaning": "月份；月亮"},
    "日": {"pinyin": "rì", "meaning": "日子；太阳"},
    "时": {"pinyin": "shí", "meaning": "时间；小时"},
    "分": {"pinyin": "fēn", "meaning": "分钟；分开"},

    # 方位
    "东": {"pinyin": "dōng", "meaning": "东方；东边"},
    "南": {"pinyin": "nán", "meaning": "南方；南边"},
    "西": {"pinyin": "xī", "meaning": "西方；西边"},
    "北": {"pinyin": "běi", "meaning": "北方；北边"},
    "左": {"pinyin": "zuǒ", "meaning": "左边；左侧"},
    "右": {"pinyin": "yòu", "meaning": "右边；右侧"},
    "前": {"pinyin": "qián", "meaning": "前面；以前"},
    "后": {"pinyin": "hòu", "meaning": "后面；以后"},

    # 常用形容词
    "好": {"pinyin": "hǎo", "meaning": "好的；良好"},
    "坏": {"pinyin": "huài", "meaning": "坏的；损坏"},
    "新": {"pinyin": "xīn", "meaning": "新的；新鲜"},
    "旧": {"pinyin": "jiù", "meaning": "旧的；以前"},
    "高": {"pinyin": "gāo", "meaning": "高的；高度"},
    "低": {"pinyin": "dī", "meaning": "低的；降低"},
    "长": {"pinyin": "cháng", "meaning": "长的；长度"},
    "短": {"pinyin": "duǎn", "meaning": "短的；短暂"},
    "快": {"pinyin": "kuài", "meaning": "快的；迅速"},
    "慢": {"pinyin": "màn", "meaning": "慢的；缓慢"},

    # 常用副词
    "很": {"pinyin": "hěn", "meaning": "很；非常"},
    "太": {"pinyin": "tài", "meaning": "太；过于"},
    "都": {"pinyin": "dōu", "meaning": "都；全部"},
    "也": {"pinyin": "yě", "meaning": "也；同样"},
    "不": {"pinyin": "bù", "meaning": "不；否定"},
    "没": {"pinyin": "méi", "meaning": "没有；没"},

    # 疑问词
    "什": {"pinyin": "shén", "meaning": "什么；何"},
    "么": {"pinyin": "me", "meaning": "什么；语气词"},
    "谁": {"pinyin": "shuí", "meaning": "谁；何人"},
    "哪": {"pinyin": "nǎ", "meaning": "哪个；何处"},
    "怎": {"pinyin": "zěn", "meaning": "怎么；如何"},
    "为": {"pinyin": "wèi", "meaning": "为什么；因为"},

    # 基础汉字补充
    "乙": {"pinyin": "yǐ", "meaning": "天干第二位；乙级"},
    "丁": {"pinyin": "dīng", "meaning": "天干第四位；人口"},
    "厂": {"pinyin": "chǎng", "meaning": "工厂；场所"},
    "卜": {"pinyin": "bǔ", "meaning": "占卜；预测"},
    "入": {"pinyin": "rù", "meaning": "进入；加入"},
    "儿": {"pinyin": "ér", "meaning": "儿子；小孩"},
    "匕": {"pinyin": "bǐ", "meaning": "匕首；刀具"},
    "几": {"pinyin": "jǐ", "meaning": "几个；多少"},
    "刁": {"pinyin": "diāo", "meaning": "刁钻；狡猾"},
    "刀": {"pinyin": "dāo", "meaning": "刀具；刀片"},

    # 更多基础汉字
    "力": {"pinyin": "lì", "meaning": "力量；力气"},
    "乃": {"pinyin": "nǎi", "meaning": "于是；才"},
    "又": {"pinyin": "yòu", "meaning": "又；再次"},
    "干": {"pinyin": "gān", "meaning": "干燥；干净"},
    "于": {"pinyin": "yú", "meaning": "在；对于"},
    "亏": {"pinyin": "kuī", "meaning": "亏损；缺少"},
    "工": {"pinyin": "gōng", "meaning": "工作；工人"},
    "士": {"pinyin": "shì", "meaning": "士兵；学士"},
    "才": {"pinyin": "cái", "meaning": "才能；刚才"},
    "寸": {"pinyin": "cùn", "meaning": "寸；很短"},
    "丈": {"pinyin": "zhàng", "meaning": "丈夫；长度单位"},
    "万": {"pinyin": "wàn", "meaning": "一万；很多"},
    "巾": {"pinyin": "jīn", "meaning": "毛巾；布巾"},
    "千": {"pinyin": "qiān", "meaning": "一千；很多"},
    "乞": {"pinyin": "qǐ", "meaning": "乞讨；请求"},
    "川": {"pinyin": "chuān", "meaning": "河川；四川"},
    "亿": {"pinyin": "yì", "meaning": "一亿；很多"},
    "个": {"pinyin": "gè", "meaning": "个；量词"},
    "夕": {"pinyin": "xī", "meaning": "夕阳；晚上"},
    "久": {"pinyin": "jiǔ", "meaning": "很久；长时间"},
    "勺": {"pinyin": "sháo", "meaning": "勺子；舀"},
    "凡": {"pinyin": "fán", "meaning": "平凡；所有"},
    "丸": {"pinyin": "wán", "meaning": "丸子；药丸"},
    "及": {"pinyin": "jí", "meaning": "以及；到达"},
    "广": {"pinyin": "guǎng", "meaning": "广大；广场"},
    "亡": {"pinyin": "wáng", "meaning": "死亡；逃亡"},
    "门": {"pinyin": "mén", "meaning": "门；门口"},
    "丫": {"pinyin": "yā", "meaning": "丫头；分叉"},
    "义": {"pinyin": "yì", "meaning": "义务；正义"},
    "之": {"pinyin": "zhī", "meaning": "的；之前"},
    "尸": {"pinyin": "shī", "meaning": "尸体；死人"},
    "己": {"pinyin": "jǐ", "meaning": "自己；本身"},
    "已": {"pinyin": "yǐ", "meaning": "已经；完了"},
    "巳": {"pinyin": "sì", "meaning": "巳时；地支"},
    "弓": {"pinyin": "gōng", "meaning": "弓箭；弯曲"},
    "子": {"pinyin": "zi", "meaning": "孩子；儿子"},
    "卫": {"pinyin": "wèi", "meaning": "保卫；卫生"},
    "女": {"pinyin": "nǚ", "meaning": "女人；女性"},
    "刃": {"pinyin": "rèn", "meaning": "刀刃；锋利"},
    "习": {"pinyin": "xí", "meaning": "学习；习惯"},
    "叉": {"pinyin": "chā", "meaning": "叉子；分叉"},
    "乡": {"pinyin": "xiāng", "meaning": "乡村；家乡"},
    "丰": {"pinyin": "fēng", "meaning": "丰富；丰收"},
    "王": {"pinyin": "wáng", "meaning": "国王；王子"},
    "井": {"pinyin": "jǐng", "meaning": "水井；井口"},
    "夫": {"pinyin": "fū", "meaning": "丈夫；男人"},
    "元": {"pinyin": "yuán", "meaning": "元；开始"},
    "无": {"pinyin": "wú", "meaning": "没有；无"},
    "云": {"pinyin": "yún", "meaning": "云朵；云彩"},
    "专": {"pinyin": "zhuān", "meaning": "专门；专业"},

    # 常用动作
    "开": {"pinyin": "kāi", "meaning": "打开；开始"},
    "关": {"pinyin": "guān", "meaning": "关闭；关门"},
    "坐": {"pinyin": "zuò", "meaning": "坐下；乘坐"},
    "站": {"pinyin": "zhàn", "meaning": "站立；车站"},
    "躺": {"pinyin": "tāng", "meaning": "躺下；平躺"},
    "飞": {"pinyin": "fēi", "meaning": "飞行；飞翔"},
    "游": {"pinyin": "yóu", "meaning": "游泳；游戏"},
    "跳": {"pinyin": "tiào", "meaning": "跳跃；跳舞"},
    "爬": {"pinyin": "pá", "meaning": "爬行；攀爬"},
    "笑": {"pinyin": "xiào", "meaning": "笑容；微笑"},
    "哭": {"pinyin": "kū", "meaning": "哭泣；哭声"},
    "唱": {"pinyin": "chàng", "meaning": "唱歌；歌唱"},
    "跳": {"pinyin": "tiào", "meaning": "跳舞；跳跃"},
    "画": {"pinyin": "huà", "meaning": "画画；图画"},
    "写": {"pinyin": "xiě", "meaning": "写字；书写"},
    "读": {"pinyin": "dú", "meaning": "读书；阅读"},
    "学": {"pinyin": "xué", "meaning": "学习；学校"},
    "教": {"pinyin": "jiāo", "meaning": "教学；教育"},
    "买": {"pinyin": "mǎi", "meaning": "购买；买东西"},
    "卖": {"pinyin": "mài", "meaning": "出售；卖东西"},

    # 更多家庭和人物
    "叔": {"pinyin": "shū", "meaning": "叔叔；父亲的弟弟"},
    "姨": {"pinyin": "yí", "meaning": "姨妈；母亲的姐妹"},
    "舅": {"pinyin": "jiù", "meaning": "舅舅；母亲的兄弟"},
    "姑": {"pinyin": "gū", "meaning": "姑姑；父亲的姐妹"},
    "孙": {"pinyin": "sūn", "meaning": "孙子；后代"},
    "外": {"pinyin": "wài", "meaning": "外面；外国"},
    "内": {"pinyin": "nèi", "meaning": "里面；内部"},
    "老": {"pinyin": "lǎo", "meaning": "年老；老人"},
    "少": {"pinyin": "shǎo", "meaning": "年少；很少"},
    "男": {"pinyin": "nán", "meaning": "男性；男人"},
    "女": {"pinyin": "nǚ", "meaning": "女性；女人"},

    # 更多物品
    "床": {"pinyin": "chuáng", "meaning": "床；睡觉的地方"},
    "门": {"pinyin": "mén", "meaning": "门；入口"},
    "窗": {"pinyin": "chuāng", "meaning": "窗户；窗口"},
    "墙": {"pinyin": "qiáng", "meaning": "墙壁；围墙"},
    "房": {"pinyin": "fáng", "meaning": "房间；房子"},
    "家": {"pinyin": "jiā", "meaning": "家庭；家里"},
    "车": {"pinyin": "chē", "meaning": "汽车；车辆"},
    "船": {"pinyin": "chuán", "meaning": "船只；轮船"},
    "飞": {"pinyin": "fēi", "meaning": "飞机；飞行"},
    "火": {"pinyin": "huǒ", "meaning": "火；火焰"},
    "电": {"pinyin": "diàn", "meaning": "电；电力"},
    "灯": {"pinyin": "dēng", "meaning": "灯；照明"},
    "钟": {"pinyin": "zhōng", "meaning": "钟表；时钟"},
    "表": {"pinyin": "biǎo", "meaning": "手表；表格"},
}

def update_characters():
    """更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        updated_count = 0

        for character, data in LEVEL1_CHARACTERS.items():
            # 检查汉字是否存在于一级汉字中
            cursor.execute(
                "SELECT id FROM characters WHERE character = ? AND level = 1",
                (character,)
            )
            result = cursor.fetchone()

            if result:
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
    print("开始更新一级汉字数据...")
    success = update_characters()
    if success:
        print("更新完成！")
    else:
        print("更新失败！")