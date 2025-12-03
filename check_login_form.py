import requests
import re

# 获取登录页面
response = requests.get('http://127.0.0.1:34567/')
content = response.text

# 查找表单
form_start = content.find('<form')
form_end = content.find('</form>', form_start)
form_content = content[form_start:form_end+7]

# 提取所有输入字段
input_pattern = r'<input[^>]+>'
input_fields = re.findall(input_pattern, form_content)

print('输入字段数量:', len(input_fields))
print('\n输入字段详情:')
for i, field in enumerate(input_fields, 1):
    print(f'字段{i}:', field)
    
    # 提取字段名称
    name_pattern = r'name=["\'](.*?)["\']'
    name_match = re.search(name_pattern, field)
    if name_match:
        print(f'  名称:', name_match.group(1))
    
    # 提取字段类型
    type_pattern = r'type=["\'](.*?)["\']'
    type_match = re.search(type_pattern, field)
    if type_match:
        print(f'  类型:', type_match.group(1))
    
    print()
