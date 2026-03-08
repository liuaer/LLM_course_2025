import json
import os
import glob

def load_dict(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
        # zh2Hans_dict.json 是 Python 字典格式的字符串
        return eval(content)

def to_simplified(text, mapping):
    if not text:
        return text
    
    result = []
    for char in text:
        result.append(mapping.get(char, char))
    return "".join(result)

# 加载字典
dict_path = "zh2Hans_dict.json"
try:
    t2s_char_map = load_dict(dict_path)
    print(f"成功加载字典，包含 {len(t2s_char_map)} 个字符映射。")
except Exception as e:
    print(f"加载字典失败: {e}")
    exit(1)

# 目标目录
target_dir = "Course_Slides/text-content"
if not os.path.exists(target_dir):
    print(f"目录不存在: {target_dir}")
    exit(1)

# 获取所有 txt 文件
files = glob.glob(os.path.join(target_dir, "*.txt"))
files.sort() # 按文件名排序
print(f"找到 {len(files)} 个文件。")

for file_path in files:
    print(f"正在处理: {file_path}")
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        simplified_content = to_simplified(content, t2s_char_map)
        
        # 覆盖原文件
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(simplified_content)
            
        print(f"  已转换并保存。")
        
    except Exception as e:
        print(f"  处理失败: {e}")

print("所有文件处理完毕。")
