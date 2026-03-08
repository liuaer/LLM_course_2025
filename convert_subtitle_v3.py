import json
import os

def load_dict(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        # 由于我们写入的是 python 字典格式的字符串，而不是 JSON，所以这里用 eval 或 ast.literal_eval
        # 或者我们直接把它当作 python 模块导入
        # 为了简单，我将读取文件并解析
        content = f.read()
        return eval(content)

def to_simplified(text, mapping):
    if not text:
        return text
    
    result = []
    for char in text:
        result.append(mapping.get(char, char))
    return "".join(result)

# 加载字典
try:
    t2s_char_map = load_dict("zh2Hans_dict.json")
    print(f"成功加载字典，包含 {len(t2s_char_map)} 个字符映射。")
except Exception as e:
    print(f"加载字典失败: {e}")
    exit(1)

# 转换字幕文件
input_file = "Course_Slides/第2讲-字幕.txt"
output_file = "Course_Slides/第2讲-字幕_简体.txt"

try:
    with open(input_file, "r", encoding="utf-8") as f:
        content = f.read()
    
    simplified_content = to_simplified(content, t2s_char_map)
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(simplified_content)
        
    print(f"转换完成，已保存至: {output_file}")
    
except Exception as e:
    print(f"发生错误: {e}")
