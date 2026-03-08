from langconv import Converter

def to_simplified(text):
    return Converter('zh-hans').convert(text)

# 转换字幕文件
input_file = "Course_Slides/第2讲-字幕.txt"
output_file = "Course_Slides/第2讲-字幕_简体.txt"

try:
    with open(input_file, "r", encoding="utf-8") as f:
        content = f.read()
    
    simplified_content = to_simplified(content)
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(simplified_content)
        
    print(f"转换完成，已保存至: {output_file}")
    
except Exception as e:
    print(f"发生错误: {e}")
