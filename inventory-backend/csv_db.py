# -*- coding: utf-8 -*-
"""
CSV数据库模块

该模块用于处理CSV数据库操作，包括初始化、读取和写入数据等功能。
"""

import csv
import os

# 确保数据文件存在
def initialize_csv_files(file_paths):
    """初始化CSV文件，如果文件不存在则创建
    
    Args:
        file_paths: 要初始化的文件路径列表
    """
    for file in file_paths:
        if not os.path.exists(file):
            with open(file, "w", newline="") as f:
                pass

# 读取CSV数据
def read_csv(file_path):
    """读取CSV文件数据
    
    Args:
        file_path: 文件路径
    
    Returns:
        CSV文件中的所有数据列表
    """
    data = []
    try:
        with open(file_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                data.append(row)
    except FileNotFoundError:
        pass
    return data

# 写入CSV数据
def write_csv(file_path, data, fieldnames):
    """写入数据到CSV文件
    
    Args:
        file_path: 文件路径
        data: 要写入的数据列表
        fieldnames: CSV文件的表头
    """
    with open(file_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

# 获取指定用户名的数据
def get_user_data(file_path, username):
    """获取指定用户名的数据
    
    Args:
        file_path: 文件路径
        username: 用户名
    
    Returns:
        指定用户名的所有数据列表
    """
    all_data = read_csv(file_path)
    return [item for item in all_data if item["username"] == username]