import json
from pathlib import Path
import sys
import debug
# 判断是否在打包后的 exe 中运行
if getattr(sys, 'frozen', False):
# 打包成 exe 时：取 exe 所在目录
    ROOTPATH = Path(sys.executable).parent
else:
# 正常脚本运行时：取脚本所在目录
    ROOTPATH = Path(__file__).parent
CONFIG=ROOTPATH / 'config'
def read_config(file:str):
    if not (CONFIG / file).parent.exists():
        (CONFIG / file).parent.mkdir(parents=True,exist_ok=True)
    if not (CONFIG / file).exists():
        return {}
    try:
        with open(CONFIG / file,'r',encoding='utf-8') as f:

            try:
                return json.load(f)
            except Exception as e:
                return {}
    except Exception as e:
        debug.log_error(f"读取配置文件{file}出现错误。错误原因{e}")
def write_config(file:str,content:dict):
    if not (CONFIG / file).parent.exists():
        (CONFIG / file).parent.mkdir(parents=True,exist_ok=True)
    try:
        with open(CONFIG / file,'w',encoding='utf-8') as f:
            json.dump(content,f,ensure_ascii=False)# type: ignore
    except Exception as e:
        debug.log_error(f"写入配置文件{file}出现错误。错误原因{e}")

def append_content_string(file:str,content:str):
    if not (CONFIG / file).parent.exists():
        (CONFIG / file).parent.mkdir(parents=True,exist_ok=True)
    try:
        with open(CONFIG / file,'a',encoding='utf-8') as f:
            f.write(content)
    except Exception as e:
        debug.log_error(f"追加文本到文件{file}出现错误。错误原因{e}")
def get_any_json(path:str):
    path=ROOTPATH / path
    if not path.exists():
        debug.log_error(f"文件{path}不存在")
        return None
    try:
        json_object=json.loads(path.read_text(encoding='utf-8'))
        return json_object
    except Exception as e:
        debug.log_error(f"在获取文件{path}时出现错误{e}")
    return None

def read_set(tag:str,normal=""):
    dic=read_config('config.json')
    x=dic.get(tag)
    return x if x is not None else normal
def write_set(tag:str,content):
    dic=read_config('config.json')
    x=dic.get(tag)
    dic[tag]=content
    write_config('config.json',dic)
    return x


