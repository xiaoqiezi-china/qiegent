from rich import print
from rich.text import Text
from rich.padding import Padding
def print_1(text):
    print(f'[red]{Text("[|]")}[/][cyan1]{Text(text)}[/]')
def print_warning(text):
    print(f"[red][⚠️]{Text(text)}[/]")
def print_element(text):
    print(f"[green]{Text('[--]')}[/]{Text(text)}")
def input_1():
    print(f"[yellow]{Text('[-->]')} :",end="")
    return input()
def print_checkbox(is_open:bool,text):
    if is_open:
        print(f"[green]{Text('[On]')}[/]{Text(text)}")
    else:
        print(f"[red]{Text('[Off]')}[/]{Text(text)}")
def ui_input():
    print('[|]————————————————————————————————')
    print('[|]==>',end='')
    return input()
def ui_ai_output(content:str):
    print(f'[green]{Text(content)}')
def ui_ai_thinking(content:str):
    print(f"[italic grey50]{Text(content)}")