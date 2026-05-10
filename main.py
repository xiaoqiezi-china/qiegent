#AI Agent
import os
from pathlib import Path

import agent_manager
import config_manager
import debug
from CLI import *
from agent_manager import Agent
from config_manager import ROOTPATH
def menu_setting_value_change(check_box,index:int):
    print_1(f"此项当前的值{check_box[index]}")
    print_1("您想赋予的新值(输入no-change跳过):")

    a=input_1()
    if not a=='no-change':
        print_1('您确定要修改吗(y/n)')
        b=input_1()
        if b=='y':
            return a
    print_1('此次不做修改。按下回车继续')
    input()
    return check_box[index]

def menu_setting():
    #写的太烂了。先用着。以后再改 todo:rebuild the config manager
    is_show_all_thinking=config_manager.read_set('is_show_all_thinking',False)
    init_setting=config_manager.read_config('init.json')
    while True:
        check_box=[
            #是否展示所有的思考文本
            is_show_all_thinking,
            #key
            init_setting['model']['api_key'],
            #api_url
            init_setting['model']['api_url'],
            #model
            init_setting['model']['name'],
            #extra
            init_setting['agent'][4]
        ]
        os.system('cls')
        print_1('-------设置--------')
        print_checkbox(check_box[0],'[1]是否展示全部思考文本')
        print_element('[2]api_key')
        print_element('[3]api_url')
        print_element('[4]model_name')
        print_element('[5]extra_prompt')
        print_element('[0]退出并保存')
        num=input_1()
        if num.isdigit():
            num=int(num)
            if num not in range(len(check_box)+1):
                pass
            else:
                #主流程
                if num==0:
                    config_manager.write_set('is_show_all_thinking',check_box[0])
                    config_manager.write_config('init.json',init_setting)
                    break

                index:int=num-1
                if isinstance(check_box[index],bool):
                    is_show_all_thinking=not is_show_all_thinking
                else:
                    res=menu_setting_value_change(check_box,index)

                    if index==1:
                        init_setting['model']['api_key']=res
                    elif index==2:
                        init_setting['model']['api_url']=res
                    elif index==3:
                        init_setting['model']['name']=res
                    elif index==4:
                        init_setting['agent'][4]=res


                    pass
def new_session():
    (ROOTPATH / 'session/main.session').unlink()
    from init import init_agent
    cf=config_manager.read_config('init.json')
    cf=init_agent(cf)
    config_manager.write_config('init.json',cf)
    start()
def resend(a:Agent):
    mm:agent_manager.MessageManager=a.get_mm()
    c=mm.get_index_content(mm.get_count()-2)
    mm.remove_index(mm.get_count()-1)
    mm.remove_index(mm.get_count()-1)
    print_1('正在重新发送...')
    a.send(c)


def start():
    check_config_file()
    dic=config_manager.read_config('init.json')
    path=config_manager.ROOTPATH / 'session/main.session'
    if not path.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        prompt=agent_manager.build_prompt(dic['agent'])
        if not agent_manager.build_session(prompt,path):
            debug.log_error('会话构建失败.按下回车程序将退出')
            input()
            exit()
    mm=None
    try:
        mm=agent_manager.MessageManager(path)
    except Exception as e:
        debug.log_error(f"构建上下文管理器时报错{e}")
        print_1(f'这通常是sessions损坏导致的，按下回车后将删除session会话文件并重启流程.')
        input()
        path.unlink()
        print_1('文件已删除。按下回车后继续')
        input()
        start()
    agent=Agent(dic['model']['name'],dic['model']['api_url'],dic['model']['api_key'],mm)


    while True:
        os.system('cls')

        loading_history(mm)


        main(agent)
def check_config_file():
    config=ROOTPATH.joinpath('config','init.json')
    if not (config.is_file() and config.exists()):
        print_1("嘿，你还没有初始化本程序呢?试试看! 按下回车让我们继续！ ")

        if input() == "0":
            exit()
        else:
            import init
            init.init_process()
            print_1('看样子init程序已经结束了。再检查一次..')
            check_config_file()
    else:
        print_1("找到了配置文件。进入主程序...")
def command_handle(uin:str,a:Agent):
    part=uin.split(" ")
    length=len(part)
    command_info=config_manager.get_any_json('res/command.json')
    #获取命令的标识部分
    tag=''
    if length==0:
        tag=part
    else:
        tag=part[0]
    #判断command.json是否提供了命令列表
    if not 'support_command_list' in command_info:
        debug.log_error('command.json文件有误.命令系统下线.')
        input()
        return None
    #检查此命令是否被注册
    if tag not in command_info['support_command_list']:
        print_warning('未知的命令.')
        input()
        return None
    #现在开始处理实际功能
    if tag=='resend':
        resend(a)
        return
    if tag=='help':
        if 'help' in command_info:
            print_1(command_info.get('help'))
        else:
            print_warning('此命令的回复资源丢失.')
    if tag=='init':
        print_1("是否重新进行初始化流程？(y/n)")
        a=input_1()
        if a=='y':
            import init
            init.init_process()
        print_1("你需要重启程序才能完成设置")
        start()
    if tag=='setting':
        menu_setting()
    if tag=='new_session':
        new_session()
    print_1("按下回车后继续")
    input()
def user_input_handle(uin:str,a:Agent):
    #uin是用户输入
    if uin=="":
        print_warning('不能输入空格哇.')
        input()
        return None
    if uin[0]=='/':
        #命令语句标识符转由command_handle处理
        command_handle(uin[1:],a)
        return None
    #准备向大模型请求
    res=a.send(uin)
    if not res:
        debug.log_error(f"请求失败")
        return None
    return res
def loading_history(mm:agent_manager.MessageManager):
    count=mm.get_count()
    if count:
        for i in range(count):
            role=mm.get_index_role(i)
            content=mm.get_index_content(i)
            if role == 'user':
                print_1(f'你:{content}')
            elif role=='assistant':
                a=mm.get_reasoning(i)
                if config_manager.read_set('is_show_all_thinking',False):
                    if a :ui_ai_thinking('思考'+a)
                else:
                    if i==mm.get_count()-1:
                        if a :ui_ai_thinking('思考'+a)
                ui_ai_output(f'Assistant:{content}')
def main(a:Agent):
    user_input=ui_input()
    print_1("-- 正在发送中")
    res=user_input_handle(user_input,a)
    if res:
        ui_ai_output(f"Assistant:{res}")





if __name__ =="__main__":
    start()