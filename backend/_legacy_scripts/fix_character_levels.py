#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复汉字等级分布
将部分一级汉字重新分配到二三级
"""

import sys
import os

# 添加app目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.models.database import SessionLocal
from app.models.character import Character
from sqlalchemy import func

def redistribute_character_levels():
    """重新分配汉字等级"""
    print("🔄 开始重新分配汉字等级...")
    
    db = SessionLocal()
    try:
        # 获取所有一级汉字，按频率排序
        all_chars = db.query(Character).filter(
            Character.level == 1
        ).order_by(Character.frequency_rank.asc()).all()
        
        total_chars = len(all_chars)
        print(f"总汉字数: {total_chars}")
        
        # 分配策略：
        # 前3000个最常用的保持一级
        # 3001-6000个设为二级
        # 6001以后设为三级
        
        level1_count = 0
        level2_count = 0
        level3_count = 0
        
        for i, char in enumerate(all_chars):
            if i < 3000:
                # 保持一级
                char.level = 1
                level1_count += 1
            elif i < 6000:
                # 设为二级
                char.level = 2
                level2_count += 1
            else:
                # 设为三级
                char.level = 3
                level3_count += 1
        
        # 提交更改
        db.commit()
        
        print(f"✅ 重新分配完成:")
        print(f"  一级汉字: {level1_count}个")
        print(f"  二级汉字: {level2_count}个")
        print(f"  三级汉字: {level3_count}个")
        
        return True
        
    except Exception as e:
        print(f"❌ 重新分配失败: {e}")
        db.rollback()
        return False
    finally:
        db.close()

def update_character_difficulty():
    """根据等级更新汉字难度"""
    print("\n🎯 更新汉字难度...")
    
    db = SessionLocal()
    try:
        # 一级汉字：难度1-4
        level1_chars = db.query(Character).filter(Character.level == 1).all()
        for char in level1_chars:
            # 根据频率排名设置难度
            if char.frequency_rank <= 500:
                char.difficulty = 1
            elif char.frequency_rank <= 1000:
                char.difficulty = 2
            elif char.frequency_rank <= 2000:
                char.difficulty = 3
            else:
                char.difficulty = 4
        
        # 二级汉字：难度4-7
        level2_chars = db.query(Character).filter(Character.level == 2).all()
        for char in level2_chars:
            if char.frequency_rank <= 4000:
                char.difficulty = 4
            elif char.frequency_rank <= 4500:
                char.difficulty = 5
            elif char.frequency_rank <= 5000:
                char.difficulty = 6
            else:
                char.difficulty = 7
        
        # 三级汉字：难度7-10
        level3_chars = db.query(Character).filter(Character.level == 3).all()
        for char in level3_chars:
            if char.frequency_rank <= 7000:
                char.difficulty = 7
            elif char.frequency_rank <= 7500:
                char.difficulty = 8
            elif char.frequency_rank <= 8000:
                char.difficulty = 9
            else:
                char.difficulty = 10
        
        db.commit()
        print("✅ 难度更新完成")
        
    except Exception as e:
        print(f"❌ 难度更新失败: {e}")
        db.rollback()
    finally:
        db.close()

def verify_distribution():
    """验证分配结果"""
    print("\n📊 验证分配结果...")
    
    db = SessionLocal()
    try:
        level_stats = db.query(
            Character.level,
            func.count(Character.id)
        ).group_by(Character.level).all()
        
        print("新的等级分布:")
        for level, count in level_stats:
            print(f"  {level}级汉字: {count}个")
        
        # 检查难度分布
        difficulty_stats = db.query(
            Character.difficulty,
            func.count(Character.id)
        ).group_by(Character.difficulty).all()
        
        print("\n难度分布:")
        for difficulty, count in difficulty_stats:
            print(f"  难度{difficulty}: {count}个")
            
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 开始修复汉字等级分布...")
    
    try:
        # 重新分配等级
        if redistribute_character_levels():
            # 更新难度
            update_character_difficulty()
            # 验证结果
            verify_distribution()
            print("\n✅ 汉字等级修复完成！")
        else:
            print("\n❌ 汉字等级修复失败！")
            
    except Exception as e:
        print(f"💥 修复过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
