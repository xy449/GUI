import torch
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import copy 
import csv
import os
import time
from functools import reduce
import trimesh
import math


import train_data as td
import net
# from scipy.interpolate import griddata

device = net.device
substance = td.substance

# 加载STL文件
def load_stl(directory, filename):
    # 拼接完整的文件路径
    file_path = os.path.join(directory, filename)
    return trimesh.load_mesh(file_path)

# 生成随机坐标点
def generate_random_points(num_points, bounds):
    low = [bounds[0][0], bounds[1][0], bounds[2][0]]
    high = [bounds[0][1], bounds[1][1], bounds[2][1]]
    return np.random.uniform(low=low, high=high, size=(num_points, 3))

# 判断点是否在STLstl内部
def is_point_inside(mesh, points):
    return mesh.contains(points)

def load_stl_files(directory):
    """
    从指定的目录中加载所有的 .stl 文件，并根据文件名中的物质标号进行分类。
    
    Args:
    - directory: 要读取的文件夹路径。
    
    Returns:
    - stl_file_dict: 一个字典，key 为物质标号（从文件名中提取），value 为对应的 .stl 文件列表。
    """
    stl_file_dict = {}

    # 遍历目录中的所有文件
    for filename in os.listdir(directory):
         # 仅处理 .stl 文件
        if filename.endswith('.STL'):
            # 先按空格和 '-' 分割，提取第二个数字作为物质标号
            parts = filename.split('-')
            if len(parts) > 1:
                material_num = parts[1].strip()
            
            # 如果字典中没有这个物质标号的 key，先创建一个空列表
            if material_num not in stl_file_dict:
                stl_file_dict[material_num] = []
            
            # 将文件添加到对应物质标号的列表中
            stl_file_dict[material_num].append(filename)

    return stl_file_dict

directory = '../model'  # model文件夹路径
stl_file_dict = load_stl_files(directory)

# 根据导入的stl文件，生成在内部的点 
# 修改 generate_points 函数，传递文件夹路径
def generate_points(directory, stl_file_dict):

    all_inside_points = []
    all_outside_points = []

    for key, value in stl_file_dict.items():
        mat_in_points, mat_out_points = [], []
        for stl_file in value:
            try:
                # 调用加载STL文件函数，并传递文件夹路径
                model = load_stl(directory, stl_file)
            except Exception as e:
                print(f"加载文件 {stl_file} 失败: {e}")
                continue

            # 获取模型边界
            bounds = model.bounds
            xmin, ymin, zmin = bounds[0]
            xmax, ymax, zmax = bounds[1]
            # 根据体积大小确定随机点的数目
            num_points = int((xmax - xmin) * (ymax - ymin) * (zmax - zmin)*0.001)
            # 生成随机点
            points = generate_random_points(num_points, [[xmin, xmax], [ymin, ymax], [zmin, zmax]])
            # 判断每个点是否在模型内部
            inside_mask = is_point_inside(model, points)
            pp_in = points[inside_mask]
            pp_out = points[~inside_mask]

            mat_in_points.append(pp_in)
            mat_out_points.append(pp_out)

        # 合并所有内部、外部点
        all_inside_points.append(np.concatenate(mat_in_points, axis=0))
        all_outside_points.append(np.concatenate(mat_out_points, axis=0))

        print(f"第 {key} 种材料------,采样{np.concatenate(mat_in_points, axis=0).shape[0]} 个点")

    return all_inside_points, all_outside_points

def gen_data(cycle):
    inside_points, outside_points  = [], []
    for i in range(cycle):
        inside_point, outside_point = generate_points(directory, stl_file_dict)
        inside_points.append(inside_point)
        outside_points.append(outside_point)
    
    return inside_points, outside_points

def add(a, b):
    return np.concatenate((a, b), axis=0)

def add_list(lst_a, lst_b):
    return [add(a, b) for a, b in zip(lst_a, lst_b)]

def add_all(lst):
    return reduce(add_list, lst)

def judge_len(lst):
    return [len(i) for i in lst]

def combine_fun(points_f):
    point_labels = {}
    for i, point in enumerate(points_f):
        label = str(i + 1)
        if label not in point_labels:
            # 初始化每个 label 的结构
            point_labels[label] = {
                'parm': substance[label]['param'],
                'points': []
            }     
        # 将点的映射添加到对应的 'points' 列表中
        for j in range(len(point)):
            point_labels[label]['points'].append((point[j] * 0.01).tolist()[0:2])

    return point_labels

def divide_fun(points_dict, area_string):
    '''实现按区域划分训练数据'''
    # 通过 `points_dict` 获取 `area_string` 区域的数据
    area_data = points_dict.get(area_string, {})
    
    # 获取区域内的点和参数
    points_in_area = area_data.get('points', [])
    param_area = area_data.get('parm')
    
    if points_in_area:
        # 将 points_in_area 转换为矩阵
        points_list_area = np.array(points_in_area)
        x_f_area = torch.tensor(points_list_area[:, 0:1], requires_grad=True).float().to(device)
        y_f_area = torch.tensor(points_list_area[:, 1:2], requires_grad=True).float().to(device)
        return x_f_area, y_f_area, param_area
    else:
        return None, None, None  # 如果 points_in_area 为空，则返回空张量或者其他适当的返回值

def step_data():
    inside_points, _ = gen_data(1)
    inside_points = add_all(inside_points)
    # outside_points = add_all(outside_points)
    print('每种物质的采样点：', judge_len(inside_points))

    X_f_train_dict = combine_fun(inside_points)
    return X_f_train_dict

inside_points, outside_points = gen_data(15)

inside_points = add_all(inside_points)
# outside_points = add_all(outside_points)
print('每种物质的采样点：', judge_len(inside_points))

X_f_train_dict = combine_fun(inside_points)
  
