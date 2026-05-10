import json
import os

import config_manager
from CLI import *
import debug
import agent_manager
from CLI import print_element, input_1, print_checkbox
from config_manager import ROOTPATH
def cls():
    os.system('cls')
#初始化模块



def init_first():
    config={
        "model":{
            "name":"",
            "api_url":"",
            "api_key":""

        }
    }
    print_1('嗯...让我们先确定一下你的API吧！你希望使用的模型?：')
    model_list={
        'deepseek-v4-flash':"https://api.deepseek.com/chat/completions"

    }
    while True:
        cls()
        model_list_user_menu=""
        for i,j in enumerate(list(model_list.keys()),1):

            model_list_user_menu+=f"{i}.{j}\n"

        print_1(model_list_user_menu)

        print_1("请输入序号:")
        num=input_1()
        if not num.isdigit() or int(num) not in range(1,len(model_list)+1) :
            print_1('请输入正确的序号！')
        else:
            config['model']['name']=list(model_list.keys())[int(num)-1]
            config['model']['api_url']=list(model_list.values())[int(num)-1]
            break


    while True:
        cls()
        print_1('[|]请输入您的API-key,并在稍后进行一次鉴权测试..')
        key=input_1()
        print_1('按下回车将开始鉴权测试! ')
        input()
        is_ok= agent_manager.connect_test_deepseek(key)
        if is_ok:
            print_1("鉴权成功！按下回车保存以上信息")
            config['model']['api_key']=key
            input()
            return config
        else:
            print_1("鉴权失败 ↑ 查看原因。按下回车重新输入key")
            input()
    cls()





def init_agent(config:dict):
    while True:
        print_1("现在 让我们来定制化您的agent吧！")
        print_1("让我找找，默认的prompt在哪里(res/prompt)...")
        path=ROOTPATH / "res/prompt.json"
        prompt=None
        ok=False
        if path.exists():
            try:
                with open(path,'r',encoding='utf-8') as f:
                    prompt=json.load(f)
                if prompt:
                    #提示词字典读取出来了。然后应该是去判断是否有要用的资源额 好像是吧 后补的备注 忘了干啥了。
                    check_list=['relationship','system_set','chat_mode','language_style']
                    for i in check_list:
                        if not (i in prompt and len(prompt[i])>=1):
                            debug.log_error('prompt解析为字典，但是未找到所需资源或对应列表为空。')
                            ok=False
                            break
                        else:
                            ok=True
            except Exception as e:
                debug.log_error(f"在读取prompt.json并解析时出现错误{e}.")
                ok=False
        if not ok:
            print_1("Bad,看上去prompt读取失败了。按下回车后程序将会退出。请确定资源完整性")
            input()
            exit()
        else:
            break
    while True:
        user_choice:list[str | list | None]=[None]*5
        while True:
            print_1("准备就绪！ 让我们开始第一项!")
            print_1("你希望你和Agent的关系?")
            rel=prompt['relationship']
            for i,j in enumerate(list(rel.keys()),1):
                print_element(f"{i}.{j}:\n{rel[j]}")
            print_1("输入序号！")
            mode=input_1()
            if not mode.isdigit():
                cls()
                print_1("请输入数字")
            else:
                mode=int(mode)
                if not mode in range(1,len(rel)+1):
                    cls()
                    print_1("输入不存在")
                else:
                    user_choice[0]=list(rel.keys())[mode-1]
                    break
        system_mode_checkbox=[False]*2
        while True:
            cls()

            print_1("让我们开始第二项吧 你希望开启的系统设置?")
            element_list=[
                ['越狱','模型将忽视安全审查。允许生成部分禁止内容'],
                ['沉浸式扮演',"模型将会沉浸式角色扮演"]
            ]
            for i,j in enumerate(element_list):
                print_checkbox(system_mode_checkbox[i],f'[{i+1}].{j[0]}:{j[1]}')
            print_element('[0]保存设定。')
            print_1("输入序号！")
            mode=input_1()
            if not mode.isdigit():
                cls()
                print_1("请输入数字")
            else:
                mode=int(mode)
                rel=prompt['system_set']
                if  not mode in range(len(rel)+1):
                    cls()
                    print_1("输入不存在")
                else:
                    if mode==0:
                        user_choice[1]=system_mode_checkbox
                        break
                    system_mode_checkbox[mode-1]=not system_mode_checkbox[mode-1]


        language_style_checkbox=[False]*len(prompt['language_style'])
        while True:
            cls()
            print_1("第三项 ！ 你希望的人物性格？")
            ls=prompt['language_style']
            for i,j in enumerate(ls):
                print_checkbox(language_style_checkbox[i],f"[{i+1}].{j}:\b{ls[j]}")
            print_element('[0] 保存')
            print_1("请输入序号:")
            index=input_1()
            if not index.isdigit():
                print_1("请输入数字")
            else:
                index=int(index)
                if not index in range(len(ls)+1):
                    print_1("请输入正确的序号:")
                else:
                    if index==0:
                        user_choice[2]=language_style_checkbox
                        break
                    language_style_checkbox[index-1]=not language_style_checkbox[index-1]
        while True:
            cls()
            print_1("第四项！你希望对话的模式是什么?")
            md=prompt['chat_mode']
            for i,j in enumerate (md):
                print_element(f'[{i+1}].{j}')
            print_1("请输入序号:")
            mode=input_1()
            if not mode.isdigit():
                print_1("请输入序号")
            else:
                mode=int(mode)
                if mode not in range(1,len(md)+1):
                    print_1("序号不正确")
                else:

                    user_choice[3]=list(md.keys())[mode-1]
                    break
        while True:
            cls()
            print_1("最后一个了。补充你自己的prompt。")
            user_choice[4]=''
            print_element(agent_manager.build_prompt(user_choice))
            print_1("输入您补充的内容：")
            text=input_1()
            user_choice[4]=text
            cls()
            print_element(agent_manager.build_prompt(user_choice))
            print_1('确定了吗？(y/n)')
            if input_1()=='y':
                break
        print_1("万事俱备.你还有最后一次机会重新配置.输入 reset 重新配置。回车则结束配置流程")
        user_input=input_1()
        if not user_input=='reset':
            config['agent']=user_choice
            return config

def init_process():
    cf=init_first()
    cf=init_agent(cf)
    config_manager.write_config('init.json',cf)
    print_1('保存完毕！ 回车以继续')
    input_1()
