#Qiegent的LOG系统
import datetime
from enum import Enum
import  config_manager as cm
from rich import print
from rich.text import Text


class Level(Enum):
    normal=0
    inform=1
    warning=2
    error=3


def log_normal(content):
    log(Level.normal,content)
def log_inform(content):
    log(Level.inform,content)
def log_warning(content):
    log(Level.warning,content)
def log_error(content):
    log(Level.error,content)

def log(level:Level,content):


    color=['','[cyan1]','[yellow]','[red]']
    prefix=['[一般]',"[信息]",'[警告]',"[错误]"]
    a=datetime.datetime.now()
    timestamp =a.strftime('%D %H:%M:%S')
    log_text=f'{color[level.value]}{Text(f"[{timestamp}]{prefix[level.value]}{content}")}'
    timestamp =a.strftime('%Y%m%d')
    cm.append_content_string(f"log/{timestamp}.log",log_text+"\n")

    if len(log_text)<=100:
        print(log_text)
    else:
        print(log_text[:100]+f"...等{len(log_text)-100}个字符。")


if __name__=='__main__':
    log(Level.error,"测试")
